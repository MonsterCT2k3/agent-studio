"""Resource limits and file-type allowlists for package loading (research R10)."""

from __future__ import annotations

from dataclasses import dataclass

MIB = 1024 * 1024


@dataclass(frozen=True, slots=True)
class Limits:
    """Limits applied to the files a loader reads.

    Injectable so tests can lower them: with schema v1 a package reads at most two files,
    so the package-level limits cannot be reached with the defaults.
    """

    max_file_bytes: int = 1 * MIB
    max_package_bytes: int = 5 * MIB
    max_files: int = 100
    manifest_names: tuple[str, ...] = ("agent.yaml", "agent.yml", "agent.json")
    manifest_suffixes: tuple[str, ...] = (".yaml", ".yml", ".json")
    prompt_suffixes: tuple[str, ...] = (".md", ".txt")


DEFAULT_LIMITS = Limits()
