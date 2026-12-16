"""Strict, safe YAML loading (research R2).

On top of ``yaml.SafeLoader`` this loader:

* rejects duplicate mapping keys (PyYAML silently keeps the last value),
* rejects anchors and aliases (removes alias-expansion attacks entirely),
* keeps SafeLoader's refusal of non-standard tags such as ``!!python/...``,
* records the position of every mapping key and sequence item for error reporting.
"""

from __future__ import annotations

from typing import Any

import yaml

from agentstudio_schema.issues import ErrorCode

#: Field path (keys and list indices) -> 1-based (line, column).
Positions = dict[tuple[str | int, ...], tuple[int, int]]


class YamlLoadError(Exception):
    def __init__(
        self,
        code: ErrorCode,
        message: str,
        path: tuple[str | int, ...] = (),
        mark: yaml.Mark | None = None,
    ) -> None:
        super().__init__(message)
        self.code = code
        self.message = message
        self.path = path
        self.line = mark.line + 1 if mark is not None else None
        self.column = mark.column + 1 if mark is not None else None


class _StrictLoader(yaml.SafeLoader):
    def compose_node(self, parent: yaml.Node | None, index: Any) -> yaml.Node | None:
        event = self.peek_event()  # type: ignore[no-untyped-call]
        if isinstance(event, yaml.AliasEvent) or getattr(event, "anchor", None):
            raise YamlLoadError(
                ErrorCode.YAML_ALIAS_NOT_ALLOWED,
                "YAML anchors and aliases are not supported",
                mark=event.start_mark,
            )
        return super().compose_node(parent, index)


def _index(node: yaml.Node, path: tuple[str | int, ...], positions: Positions) -> None:
    """Record positions and reject duplicate keys, walking the composed node tree."""
    if isinstance(node, yaml.MappingNode):
        seen: set[str] = set()
        for key_node, value_node in node.value:
            if not isinstance(key_node, yaml.ScalarNode):
                continue
            key = str(key_node.value)
            child = (*path, key)
            if key in seen:
                raise YamlLoadError(
                    ErrorCode.DUPLICATE_KEY,
                    f"Duplicate key '{key}'",
                    path=child,
                    mark=key_node.start_mark,
                )
            seen.add(key)
            positions[child] = (key_node.start_mark.line + 1, key_node.start_mark.column + 1)
            _index(value_node, child, positions)
    elif isinstance(node, yaml.SequenceNode):
        for i, item in enumerate(node.value):
            child = (*path, i)
            positions[child] = (item.start_mark.line + 1, item.start_mark.column + 1)
            _index(item, child, positions)


def load_yaml(text: str) -> tuple[Any, Positions]:
    """Parse one YAML document safely. Returns ``(data, positions)``.

    Raises :class:`YamlLoadError` with a stable error code on any problem.
    """
    loader = _StrictLoader(text)
    try:
        node = loader.get_single_node()
        if node is None:
            return None, {}
        positions: Positions = {(): (1, 1)}
        _index(node, (), positions)
        data = loader.construct_document(node)
    except YamlLoadError:
        raise
    except yaml.constructor.ConstructorError as exc:
        problem = exc.problem or ""
        if "constructor for the tag" in problem:
            raise YamlLoadError(
                ErrorCode.YAML_TAG_NOT_ALLOWED,
                f"YAML tag not allowed: {problem}",
                mark=exc.problem_mark,
            ) from None
        raise YamlLoadError(
            ErrorCode.PARSE_ERROR, f"Invalid YAML: {problem}", mark=exc.problem_mark
        ) from None
    except yaml.MarkedYAMLError as exc:
        raise YamlLoadError(
            ErrorCode.PARSE_ERROR,
            f"Invalid YAML: {exc.problem or exc.context or 'syntax error'}",
            mark=exc.problem_mark,
        ) from None
    except yaml.YAMLError as exc:
        raise YamlLoadError(ErrorCode.PARSE_ERROR, f"Invalid YAML: {exc}") from None
    finally:
        loader.dispose()
    return data, positions
