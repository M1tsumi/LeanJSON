"""LeanJSON writer (Python objects -> JSON text).

This module focuses on predictable, low-allocation output using a
chunked string builder pattern.
"""

from __future__ import annotations

from typing import Any, Iterable, Sequence


def dumps(
    obj: Any,
    *,
    ensure_ascii: bool = True,
    sort_keys: bool = False,
    separators: tuple[str, str] | None = None,
    indent: int | None = None,
) -> str:
    """Serialize *obj* to a JSON-formatted :class:`str`.

    Only a subset of the standard ``json.dumps`` options are supported
    (enough for most uses). Unsupported options should be handled by the
    higher-level API wrapper.
    """

    if separators is None:
        # Match stdlib json behavior:
        # - When indent is None (compact), use ", " and ": "
        # - When indent is set (pretty), use "," and ": " and rely on
        #   newlines/indentation for readability.
        item_sep, key_sep = (", ", ": ") if indent is None else (",", ": ")
    else:
        item_sep, key_sep = separators

    builder: list[str] = []
    _serialize(obj, builder, ensure_ascii, sort_keys, item_sep, key_sep, indent, 0)
    return "".join(builder)


def _serialize(
    obj: Any,
    out: list[str],
    ensure_ascii: bool,
    sort_keys: bool,
    item_sep: str,
    key_sep: str,
    indent: int | None,
    level: int,
) -> None:
    if obj is None:
        out.append("null")
    elif obj is True:
        out.append("true")
    elif obj is False:
        out.append("false")
    elif isinstance(obj, (int, float)):
        out.append(_format_number(obj))
    elif isinstance(obj, str):
        out.append(_encode_string(obj, ensure_ascii))
    elif isinstance(obj, (list, tuple)):
        _serialize_array(obj, out, ensure_ascii, sort_keys, item_sep, key_sep, indent, level)
    elif isinstance(obj, dict):
        _serialize_object(obj, out, ensure_ascii, sort_keys, item_sep, key_sep, indent, level)
    else:
        raise TypeError(f"Object of type {type(obj).__name__} is not JSON serializable")


def _indent_newline(out: list[str], indent: int | None, level: int) -> None:
    if indent is not None:
        out.append("\n")
        out.append(" " * (indent * level))


def _serialize_array(
    seq: Sequence[Any],
    out: list[str],
    ensure_ascii: bool,
    sort_keys: bool,
    item_sep: str,
    key_sep: str,
    indent: int | None,
    level: int,
) -> None:
    out.append("[")
    if not seq:
        out.append("]")
        return

    first = True
    next_level = level + 1
    for item in seq:
        if first:
            first = False
        else:
            out.append(item_sep)
        _indent_newline(out, indent, next_level)
        _serialize(item, out, ensure_ascii, sort_keys, item_sep, key_sep, indent, next_level)

    _indent_newline(out, indent, level)
    out.append("]")


def _serialize_object(
    obj: dict[str, Any],
    out: list[str],
    ensure_ascii: bool,
    sort_keys: bool,
    item_sep: str,
    key_sep: str,
    indent: int | None,
    level: int,
) -> None:
    out.append("{")
    if not obj:
        out.append("}")
        return

    items = obj.items()
    if sort_keys:
        items = sorted(items, key=lambda kv: kv[0])

    first = True
    next_level = level + 1
    for key, value in items:
        if not isinstance(key, str):
            raise TypeError("keys must be str, not %s" % (type(key).__name__,))
        if first:
            first = False
        else:
            out.append(item_sep)
        _indent_newline(out, indent, next_level)
        out.append(_encode_string(key, ensure_ascii))
        out.append(key_sep)
        _serialize(value, out, ensure_ascii, sort_keys, item_sep, key_sep, indent, next_level)

    _indent_newline(out, indent, level)
    out.append("}")


def _format_number(n: int | float) -> str:
    # Rely on Python's built-in repr for JSON-compatible numbers.
    # The built-in json module does essentially the same.
    return repr(n)


def _encode_string(s: str, ensure_ascii: bool) -> str:
    # Fast path: no characters needing escaping
    needs_simple_escape = "\"\\\b\f\n\r\t"
    if not any((ord(c) < 32 or c in '"\\') for c in s) and (not ensure_ascii or s.isascii()):
        return '"' + s + '"'

    out = ['"']
    for ch in s:
        code = ord(ch)
        if ch == '"':
            out.append("\\\"")
        elif ch == "\\":
            out.append("\\\\")
        elif ch == "\b":
            out.append("\\b")
        elif ch == "\f":
            out.append("\\f")
        elif ch == "\n":
            out.append("\\n")
        elif ch == "\r":
            out.append("\\r")
        elif ch == "\t":
            out.append("\\t")
        elif code < 32 or (ensure_ascii and code > 0x7F):
            out.append("\\u%04x" % code)
        else:
            out.append(ch)
    out.append('"')
    return "".join(out)


__all__ = ["dumps"]
