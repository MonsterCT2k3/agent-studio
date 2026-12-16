"""The schema package stays framework- and provider-independent (Constitution VIII, IV)."""

from __future__ import annotations

import ast
import sys
from pathlib import Path

from conftest import PACKAGE_DIR

SRC = PACKAGE_DIR / "src" / "agentstudio_schema"
ALLOWED_THIRD_PARTY = {"pydantic", "pydantic_core", "yaml"}
FORBIDDEN_CALLS = {"eval", "exec", "compile", "__import__"}
FORBIDDEN_MODULES = {"importlib", "pickle", "marshal", "subprocess"}


def _modules() -> list[Path]:
    return sorted(SRC.rglob("*.py"))


def _imports(tree: ast.AST) -> set[str]:
    found: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            found.update(alias.name.split(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
            found.add(node.module.split(".")[0])
    return found


def test_only_allowed_imports() -> None:
    allowed = ALLOWED_THIRD_PARTY | {"agentstudio_schema"} | set(sys.stdlib_module_names)
    for module in _modules():
        tree = ast.parse(module.read_text(encoding="utf-8"))
        imports = _imports(tree)
        assert imports <= allowed, (module.name, imports - allowed)
        assert not imports & FORBIDDEN_MODULES, (module.name, imports & FORBIDDEN_MODULES)


def test_no_dynamic_code_execution() -> None:
    for module in _modules():
        tree = ast.parse(module.read_text(encoding="utf-8"))
        calls = {
            node.func.id
            for node in ast.walk(tree)
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
        }
        assert not calls & FORBIDDEN_CALLS, (module.name, calls & FORBIDDEN_CALLS)
