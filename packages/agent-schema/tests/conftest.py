"""Shared pytest fixtures for agentstudio-schema."""

from __future__ import annotations

import subprocess
import sys
from collections.abc import Callable, Mapping
from pathlib import Path

import pytest

TESTS_DIR = Path(__file__).parent
FIXTURES_DIR = TESTS_DIR / "fixtures" / "packages"
GOLDEN_DIR = TESTS_DIR / "golden"
PACKAGE_DIR = TESTS_DIR.parent
REPO_ROOT = PACKAGE_DIR.parent.parent
EXAMPLE_DIR = REPO_ROOT / "examples" / "agents" / "customer-support"

MINIMAL_MANIFEST = """\
apiVersion: agentstudio/v1
kind: Agent
metadata:
  slug: test-agent
  name: Test Agent
spec:
  model:
    provider: mock
    name: mock-model
  instructions:
    text: You are a test agent.
"""


@pytest.fixture
def fixtures_dir() -> Path:
    return FIXTURES_DIR


PackageBuilder = Callable[[Mapping[str, str | bytes]], Path]


@pytest.fixture
def make_package(tmp_path: Path) -> PackageBuilder:
    """Create a package directory under ``tmp_path/pkg`` from ``{relative_path: content}``."""

    def _make(files: Mapping[str, str | bytes]) -> Path:
        root = tmp_path / "pkg"
        root.mkdir(exist_ok=True)
        for rel, content in files.items():
            target = root / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            if isinstance(content, bytes):
                target.write_bytes(content)
            else:
                target.write_text(content, encoding="utf-8")
        return root

    return _make


def run_cli(*args: str, cwd: Path | None = None) -> tuple[int, str, str]:
    """Run the CLI in a subprocess and return (exit_code, stdout, stderr)."""
    proc = subprocess.run(
        [sys.executable, "-m", "agentstudio_schema.cli", *args],
        capture_output=True,
        text=True,
        cwd=cwd or REPO_ROOT,
        check=False,
    )
    return proc.returncode, proc.stdout, proc.stderr
