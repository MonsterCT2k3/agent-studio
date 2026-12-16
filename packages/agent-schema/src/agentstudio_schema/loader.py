"""Safe Agent Package loading: manifest discovery, confined file reads, parsing.

Security rules (research R9, R10; Constitution IV):

* only files inside the package root are read; absolute paths, ``..`` segments and symlinks
  resolving outside the root are rejected before any read,
* per-file size, total bytes and file count are bounded by :class:`Limits`,
* only allowlisted file types are read, strictly as UTF-8,
* nothing from a package is ever executed or imported.
"""

from __future__ import annotations

import json
import os
from dataclasses import dataclass, field
from pathlib import Path, PurePosixPath
from typing import Any, Literal

from agentstudio_schema.issues import ErrorCode, ValidationIssue
from agentstudio_schema.limits import DEFAULT_LIMITS, Limits
from agentstudio_schema.yaml_loader import Positions, YamlLoadError, load_yaml


class LoadError(Exception):
    """A loading problem, carrying the issue to report."""

    def __init__(self, issue: ValidationIssue) -> None:
        super().__init__(issue.message)
        self.issue = issue


def _fail(
    code: ErrorCode,
    message: str,
    file: str | None = None,
    path: str = "",
    line: int | None = None,
    column: int | None = None,
) -> LoadError:
    return LoadError(ValidationIssue(code, message, file, path, line, column))


@dataclass
class ReadBudget:
    """Tracks files and bytes read for one package against :class:`Limits`."""

    limits: Limits = field(default_factory=Limits)
    files: int = 0
    bytes: int = 0

    def charge(self, size: int, rel: str, field_path: str) -> None:
        if size > self.limits.max_file_bytes:
            raise _fail(
                ErrorCode.FILE_TOO_LARGE,
                f"File exceeds {self.limits.max_file_bytes} bytes ({size} bytes)",
                rel,
                field_path,
            )
        if self.files + 1 > self.limits.max_files:
            raise _fail(
                ErrorCode.TOO_MANY_FILES,
                f"Package reads more than {self.limits.max_files} files",
                rel,
                field_path,
            )
        if self.bytes + size > self.limits.max_package_bytes:
            raise _fail(
                ErrorCode.PACKAGE_TOO_LARGE,
                f"Package exceeds {self.limits.max_package_bytes} bytes in total",
                rel,
                field_path,
            )
        self.files += 1
        self.bytes += size


@dataclass(frozen=True)
class LoadedManifest:
    root: Path  # resolved package root
    manifest_rel: str
    format: Literal["yaml", "json"]
    data: Any
    positions: Positions
    budget: ReadBudget


def _decode(raw: bytes, rel: str, field_path: str) -> str:
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        raise _fail(ErrorCode.ENCODING_ERROR, "File is not valid UTF-8", rel, field_path) from None
    return text.replace("\r\n", "\n").replace("\r", "\n")


def _read_confined(real: Path, rel: str, field_path: str, budget: ReadBudget) -> str:
    size = real.stat().st_size
    budget.charge(size, rel, field_path)
    with real.open("rb") as fh:
        # Read at most one byte past the limit, guarding against files growing after stat().
        raw = fh.read(budget.limits.max_file_bytes + 1)
    if len(raw) > budget.limits.max_file_bytes:
        raise _fail(ErrorCode.FILE_TOO_LARGE, "File exceeds size limit", rel, field_path)
    return _decode(raw, rel, field_path)


def _locate_manifest(path: Path, limits: Limits) -> tuple[Path, Path]:
    """Return ``(root, manifest_path)`` for a package directory or a manifest file."""
    if not os.path.lexists(path):
        raise _fail(ErrorCode.PACKAGE_NOT_FOUND, f"Path does not exist: {path}")
    if path.is_dir():
        found = [path / n for n in limits.manifest_names if os.path.lexists(path / n)]
        if not found:
            names = ", ".join(limits.manifest_names)
            raise _fail(
                ErrorCode.MANIFEST_NOT_FOUND, f"No manifest found (expected one of {names})"
            )
        if len(found) > 1:
            names = ", ".join(p.name for p in found)
            raise _fail(ErrorCode.MANIFEST_AMBIGUOUS, f"More than one manifest found: {names}")
        return path, found[0]
    return path.parent, path


def load_manifest(path: Path, limits: Limits = DEFAULT_LIMITS) -> LoadedManifest:
    """Locate, read and parse a package manifest. Raises :class:`LoadError`."""
    root, manifest = _locate_manifest(path, limits)
    root_real = root.resolve()
    rel = manifest.name
    real = manifest.resolve()
    if not real.is_relative_to(root_real):
        raise _fail(ErrorCode.UNSAFE_PATH, "Manifest resolves outside the package root", rel)
    if not real.is_file():
        raise _fail(ErrorCode.NOT_A_FILE, "Manifest is not a regular file", rel)
    suffix = manifest.suffix.lower()
    if suffix not in limits.manifest_suffixes:
        allowed = ", ".join(limits.manifest_suffixes)
        raise _fail(ErrorCode.FILE_TYPE_NOT_ALLOWED, f"Manifest must be one of: {allowed}", rel)

    budget = ReadBudget(limits)
    text = _read_confined(real, rel, "", budget)
    if suffix == ".json":
        data = _parse_json(text, rel)
        return LoadedManifest(root_real, rel, "json", data, {}, budget)
    try:
        data, positions = load_yaml(text)
    except YamlLoadError as exc:
        raise _fail(
            exc.code, exc.message, rel, format_path(exc.path), exc.line, exc.column
        ) from None
    return LoadedManifest(root_real, rel, "yaml", data, positions, budget)


class _DuplicateKeyError(ValueError):
    def __init__(self, key: str) -> None:
        super().__init__(key)
        self.key = key


def _no_duplicates(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise _DuplicateKeyError(key)
        result[key] = value
    return result


def _reject_constant(name: str) -> Any:
    raise ValueError(f"Non-standard JSON constant: {name}")


def _parse_json(text: str, rel: str) -> Any:
    try:
        return json.loads(text, object_pairs_hook=_no_duplicates, parse_constant=_reject_constant)
    except _DuplicateKeyError as exc:
        raise _fail(ErrorCode.DUPLICATE_KEY, f"Duplicate key '{exc.key}'", rel) from None
    except json.JSONDecodeError as exc:
        raise _fail(
            ErrorCode.PARSE_ERROR, f"Invalid JSON: {exc.msg}", rel, "", exc.lineno, exc.colno
        ) from None
    except ValueError as exc:
        raise _fail(ErrorCode.PARSE_ERROR, f"Invalid JSON: {exc}", rel) from None


def read_reference(
    root: Path,
    ref: str,
    field_path: str,
    allowed_suffixes: tuple[str, ...],
    budget: ReadBudget,
) -> str:
    """Read a file referenced from the manifest, confined to the package root.

    ``root`` must already be resolved. Raises :class:`LoadError`.
    """
    pure = PurePosixPath(ref)
    if (
        "\\" in ref
        or "\x00" in ref
        or pure.is_absolute()
        or ".." in pure.parts
        or (len(ref) > 1 and ref[1] == ":")
    ):
        raise _fail(
            ErrorCode.UNSAFE_PATH,
            "Reference must be a relative path inside the package without '..'",
            None,
            field_path,
        )
    target = root.joinpath(*pure.parts)
    real = target.resolve(strict=False)
    if not real.is_relative_to(root):
        raise _fail(
            ErrorCode.UNSAFE_PATH, "Reference resolves outside the package root", ref, field_path
        )
    if not real.exists():
        raise _fail(ErrorCode.FILE_NOT_FOUND, f"Referenced file not found: {ref}", ref, field_path)
    if not real.is_file():
        raise _fail(
            ErrorCode.NOT_A_FILE, f"Reference is not a regular file: {ref}", ref, field_path
        )
    if real.suffix.lower() not in allowed_suffixes or pure.suffix.lower() not in allowed_suffixes:
        allowed = ", ".join(allowed_suffixes)
        raise _fail(
            ErrorCode.FILE_TYPE_NOT_ALLOWED,
            f"Referenced file type not allowed (allowed: {allowed})",
            ref,
            field_path,
        )
    return _read_confined(real, ref, field_path, budget)


def format_path(loc: tuple[str | int, ...]) -> str:
    """Format a field location as ``a.b[2].c``."""
    out = ""
    for part in loc:
        if isinstance(part, int):
            out += f"[{part}]"
        else:
            out += f".{part}" if out else part
    return out
