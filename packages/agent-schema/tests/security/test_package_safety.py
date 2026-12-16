"""Security tests: packages cannot read outside themselves or execute code (T020, SC-003)."""

from __future__ import annotations

import json
import os
from pathlib import Path

import pytest
from conftest import FIXTURES_DIR, REPO_ROOT, PackageBuilder, run_cli

from agentstudio_schema import Limits, validate_package
from agentstudio_schema.issues import ErrorCode, ValidationResult

SENTINEL = "AGENTSTUDIO-SENTINEL-OUTSIDE-PACKAGE"
MARKER = "agentstudio-pwned-marker"

HEAD = """\
apiVersion: agentstudio/v1
kind: Agent
metadata:
  slug: hostile
  name: Hostile Agent
spec:
  model:
    provider: mock
    name: mock-model
"""


def _manifest(source: str) -> str:
    return HEAD + f"  instructions:\n    source: {source}\n"


def _assert_no_leak(result: ValidationResult, *outputs: str) -> None:
    dumped = json.dumps([i.to_dict() for i in result.issues])
    assert SENTINEL not in dumped
    for out in outputs:
        assert SENTINEL not in out
    assert result.definition is None


def _codes(result: ValidationResult) -> list[ErrorCode]:
    return [i.code for i in result.issues]


@pytest.fixture
def outside_secret(tmp_path: Path) -> Path:
    secret = tmp_path / "outside" / "secret.md"
    secret.parent.mkdir()
    secret.write_text(SENTINEL + "\n", encoding="utf-8")
    return secret


@pytest.mark.parametrize(
    ("case", "code"),
    [
        ("path-traversal", ErrorCode.UNSAFE_PATH),
        ("absolute-path", ErrorCode.UNSAFE_PATH),
        ("file-type-not-allowed", ErrorCode.FILE_TYPE_NOT_ALLOWED),
        ("yaml-alias", ErrorCode.YAML_ALIAS_NOT_ALLOWED),
        ("yaml-python-tag", ErrorCode.YAML_TAG_NOT_ALLOWED),
        ("billion-laughs", ErrorCode.YAML_ALIAS_NOT_ALLOWED),
    ],
)
def test_static_hostile_fixtures(case: str, code: ErrorCode, tmp_path: Path) -> None:
    result = validate_package(FIXTURES_DIR / case)
    exit_code, out, err = run_cli("validate", str(FIXTURES_DIR / case), cwd=tmp_path)
    assert _codes(result) == [code]
    assert exit_code == 1
    _assert_no_leak(result, out, err)
    assert not (tmp_path / MARKER).exists()
    assert not (REPO_ROOT / MARKER).exists()


def test_python_tag_never_executes(make_package: PackageBuilder, tmp_path: Path) -> None:
    marker = tmp_path / MARKER
    root = make_package(
        {
            "agent.yaml": HEAD
            + f'  instructions:\n    text: !!python/object/apply:os.system ["touch {marker}"]\n'
        }
    )
    result = validate_package(root)
    assert _codes(result) == [ErrorCode.YAML_TAG_NOT_ALLOWED]
    assert not marker.exists()


def test_symlinked_reference_escaping_root(
    make_package: PackageBuilder, outside_secret: Path
) -> None:
    root = make_package({"agent.yaml": _manifest("prompts/system.md")})
    (root / "prompts").mkdir()
    os.symlink(outside_secret, root / "prompts" / "system.md")
    result = validate_package(root)
    exit_code, out, err = run_cli("validate", str(root))
    assert _codes(result) == [ErrorCode.UNSAFE_PATH]
    assert exit_code == 1
    _assert_no_leak(result, out, err)


def test_symlinked_directory_escaping_root(
    make_package: PackageBuilder, outside_secret: Path
) -> None:
    root = make_package({"agent.yaml": _manifest("prompts/secret.md")})
    os.symlink(outside_secret.parent, root / "prompts")
    result = validate_package(root)
    assert _codes(result) == [ErrorCode.UNSAFE_PATH]
    _assert_no_leak(result)


def test_symlinked_manifest_escaping_root(tmp_path: Path, outside_secret: Path) -> None:
    outside_manifest = outside_secret.parent / "agent.yaml"
    outside_manifest.write_text(_manifest("secret.md"), encoding="utf-8")
    root = tmp_path / "pkg"
    root.mkdir()
    os.symlink(outside_manifest, root / "agent.yaml")
    result = validate_package(root)
    assert _codes(result) == [ErrorCode.UNSAFE_PATH]
    _assert_no_leak(result)


def test_symlink_inside_root_is_allowed(make_package: PackageBuilder) -> None:
    root = make_package(
        {"agent.yaml": _manifest("prompts/link.md"), "prompts/real.md": "Inside the package.\n"}
    )
    os.symlink(root / "prompts" / "real.md", root / "prompts" / "link.md")
    assert validate_package(root).valid


@pytest.mark.parametrize(
    "source",
    ["'..\\\\SENTINEL.md'", "'C:/Windows/win.ini'", "prompts/../../outside/secret.md"],
)
def test_unsafe_reference_forms(make_package: PackageBuilder, source: str) -> None:
    root = make_package({"agent.yaml": _manifest(source)})
    result = validate_package(root)
    assert _codes(result) == [ErrorCode.UNSAFE_PATH]
    _assert_no_leak(result)


def test_file_too_large(make_package: PackageBuilder) -> None:
    root = make_package(
        {"agent.yaml": _manifest("prompts/system.md"), "prompts/system.md": "x" * (1024 * 1024 + 1)}
    )
    assert _codes(validate_package(root)) == [ErrorCode.FILE_TOO_LARGE]


def test_manifest_too_large(make_package: PackageBuilder) -> None:
    root = make_package({"agent.yaml": HEAD + "# " + "x" * (1024 * 1024) + "\n"})
    assert _codes(validate_package(root)) == [ErrorCode.FILE_TOO_LARGE]


def test_package_too_large_with_lowered_limit(make_package: PackageBuilder) -> None:
    root = make_package(
        {"agent.yaml": _manifest("prompts/system.md"), "prompts/system.md": "y" * 500}
    )
    result = validate_package(root, Limits(max_package_bytes=600))
    assert _codes(result) == [ErrorCode.PACKAGE_TOO_LARGE]


def test_too_many_files_with_lowered_limit(make_package: PackageBuilder) -> None:
    root = make_package(
        {"agent.yaml": _manifest("prompts/system.md"), "prompts/system.md": "Hello.\n"}
    )
    result = validate_package(root, Limits(max_files=1))
    assert _codes(result) == [ErrorCode.TOO_MANY_FILES]


def test_messages_never_echo_file_contents(make_package: PackageBuilder) -> None:
    root = make_package(
        {"agent.yaml": _manifest("prompts/system.txt.py"), "prompts/system.txt.py": SENTINEL}
    )
    result = validate_package(root)
    assert _codes(result) == [ErrorCode.FILE_TYPE_NOT_ALLOWED]
    _assert_no_leak(result)
