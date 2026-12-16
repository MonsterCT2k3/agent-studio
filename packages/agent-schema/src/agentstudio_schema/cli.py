"""`agentstudio` command-line interface (contracts/cli.md).

Exit codes: 0 success, 1 invalid package, 2 usage or system error.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Sequence
from typing import TextIO

from agentstudio_schema import __version__
from agentstudio_schema.issues import ValidationIssue, ValidationResult
from agentstudio_schema.normalizer import to_canonical_json
from agentstudio_schema.schema_export import schema_json
from agentstudio_schema.validator import validate_package

EXIT_OK = 0
EXIT_INVALID = 1
EXIT_ERROR = 2


def _issue_line(issue: ValidationIssue) -> str:
    location = issue.file or "-"
    if issue.line is not None:
        location += f":{issue.line}"
        if issue.column is not None:
            location += f":{issue.column}"
    return f"{location}  {issue.path or '-'}  {issue.code.value}  {issue.message}"


def _render_text(path: str, result: ValidationResult, stream: TextIO) -> None:
    if result.valid:
        stream.write(f"VALID  {path}\n")
        return
    count = len(result.issues)
    noun = "issue" if count == 1 else "issues"
    stream.write(f"INVALID  {path}  ({count} {noun})\n")
    for issue in result.issues:
        stream.write(_issue_line(issue) + "\n")


def _render_json(path: str, result: ValidationResult, stream: TextIO) -> None:
    doc = {
        "valid": result.valid,
        "path": path,
        "issues": [i.to_dict() for i in result.issues],
    }
    stream.write(json.dumps(doc, indent=2, ensure_ascii=False) + "\n")


def _cmd_validate(args: argparse.Namespace) -> int:
    result = validate_package(args.path)
    if args.format == "json":
        _render_json(args.path, result, sys.stdout)
    else:
        _render_text(args.path, result, sys.stdout)
    return EXIT_OK if result.valid else EXIT_INVALID


def _write_output(text: str, output: str | None) -> None:
    if output is None:
        sys.stdout.write(text)
    else:
        with open(output, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)


def _cmd_normalize(args: argparse.Namespace) -> int:
    result = validate_package(args.path)
    if not result.valid or result.definition is None:
        _render_text(args.path, result, sys.stderr)
        return EXIT_INVALID
    _write_output(to_canonical_json(result.definition), args.output)
    return EXIT_OK


def _cmd_schema(args: argparse.Namespace) -> int:
    _write_output(schema_json(args.form), args.output)
    return EXIT_OK


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="agentstudio", description="Agent Studio Agent Definition tools."
    )
    parser.add_argument("--version", action="version", version=f"agentstudio {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    p_validate = sub.add_parser("validate", help="Validate an Agent Package.")
    p_validate.add_argument("path", help="Package directory or manifest file.")
    p_validate.add_argument("--format", choices=("text", "json"), default="text")
    p_validate.set_defaults(func=_cmd_validate)

    p_normalize = sub.add_parser(
        "normalize", help="Normalize a package into a canonical Agent Definition (JSON)."
    )
    p_normalize.add_argument("path", help="Package directory or manifest file.")
    p_normalize.add_argument("--output", help="Write to this file instead of stdout.")
    p_normalize.set_defaults(func=_cmd_normalize)

    p_schema = sub.add_parser("schema", help="Print the JSON Schema of the Agent Definition.")
    p_schema.add_argument("--form", choices=("definition", "package"), default="definition")
    p_schema.add_argument("--output", help="Write to this file instead of stdout.")
    p_schema.set_defaults(func=_cmd_schema)
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        code: int = args.func(args)
    except OSError as exc:
        sys.stderr.write(f"error: {exc}\n")
        return EXIT_ERROR
    return code


if __name__ == "__main__":
    sys.exit(main())
