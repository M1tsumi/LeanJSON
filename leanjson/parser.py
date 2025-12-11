"""LeanJSON parser (JSON text -> Python objects).

This module consumes tokens from :mod:`leanjson.scanner` and produces
Python data structures. Errors are reported via :class:`JSONDecodeError`
with location information compatible with :mod:`json`.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Iterator

from .scanner import FastScanner, ScanError, Token


class JSONDecodeError(ValueError):
    """Exception raised for JSON decoding errors.

    This mirrors ``json.JSONDecodeError`` closely enough for most uses.
    """

    def __init__(self, msg: str, doc: str, pos: int) -> None:
        super().__init__(msg)
        self.msg = msg
        self.doc = doc
        self.pos = pos
        self.lineno, self.colno = _compute_line_col(doc, pos)

    def __str__(self) -> str:  # pragma: no cover - formatting only
        return f"{self.msg}: line {self.lineno} column {self.colno} (char {self.pos})"


def _compute_line_col(doc: str, pos: int) -> tuple[int, int]:
    # Simple line/column computation from absolute index
    if pos < 0:
        pos = 0
    if pos > len(doc):
        pos = len(doc)
    line = doc.count("\n", 0, pos) + 1
    last_nl = doc.rfind("\n", 0, pos)
    if last_nl == -1:
        col = pos + 1
    else:
        col = pos - last_nl
    return line, col


@dataclass
class _ParserState:
    tokens: Iterator[Token]
    current: Token
    doc: str
    object_hook: Any | None = None
    object_pairs_hook: Any | None = None
    parse_int: Any | None = None
    parse_float: Any | None = None
    parse_constant: Any | None = None
    strict: bool = True


def parse(
    text: str,
    *,
    object_hook=None,
    object_pairs_hook=None,
    parse_int=None,
    parse_float=None,
    parse_constant=None,
    strict: bool = True,
) -> Any:
    """Parse a JSON document into Python objects.

    This is the core entry point used by the public ``loads`` API.
    """

    scanner = FastScanner(text)
    tokens = iter(scanner)
    try:
        first = next(tokens)
    except StopIteration:  # pragma: no cover - cannot happen
        raise JSONDecodeError("Unexpected end of data", text, 0)
    state = _ParserState(
        tokens=tokens,
        current=first,
        doc=text,
        object_hook=object_hook,
        object_pairs_hook=object_pairs_hook,
        parse_int=parse_int,
        parse_float=parse_float,
        parse_constant=parse_constant,
        strict=strict,
    )
    value = _parse_value(state)
    _expect(state, "EOF")
    return value


def iter_array(
    text: str,
    *,
    object_hook=None,
    object_pairs_hook=None,
    parse_int=None,
    parse_float=None,
    parse_constant=None,
    strict: bool = True,
):
    scanner = FastScanner(text)
    tokens = iter(scanner)
    try:
        first = next(tokens)
    except StopIteration:  # pragma: no cover - cannot happen
        raise JSONDecodeError("Unexpected end of data", text, 0)

    state = _ParserState(
        tokens=tokens,
        current=first,
        doc=text,
        object_hook=object_hook,
        object_pairs_hook=object_pairs_hook,
        parse_int=parse_int,
        parse_float=parse_float,
        parse_constant=parse_constant,
        strict=strict,
    )

    if state.current.type != "[":
        raise JSONDecodeError("Top-level value is not an array", text, state.current.pos)

    _expect(state, "[")

    if state.current.type == "]":
        _advance(state)
        _expect(state, "EOF")
        return

    while True:
        yield _parse_value(state)
        if state.current.type == "]":
            _advance(state)
            break
        _expect(state, ",")
        if not state.strict and state.current.type == "]":
            _advance(state)
            break

    _expect(state, "EOF")


# Core recursive-descent parser ----------------------------------------


def _advance(state: _ParserState) -> None:
    try:
        state.current = next(state.tokens)
    except StopIteration:  # pragma: no cover - scanner always yields EOF
        state.current = Token("EOF", None, len(state.doc))


def _expect(state: _ParserState, token_type: str) -> Token:
    tok = state.current
    if tok.type != token_type:
        _error(state, f"Expected {token_type} but found {tok.type}")
    _advance(state)
    return tok


def _error(state: _ParserState, msg: str) -> None:
    raise JSONDecodeError(msg, state.doc, state.current.pos)


def _parse_value(state: _ParserState) -> Any:
    tok = state.current
    ttype = tok.type

    if ttype == "STRING":
        _advance(state)
        return tok.value
    if ttype == "NUMBER":
        _advance(state)
        raw = tok.raw if tok.raw is not None else str(tok.value)
        if any(c in raw for c in ".eE"):
            if state.parse_float is not None:
                return state.parse_float(raw)
            return float(raw)
        else:
            if state.parse_int is not None:
                return state.parse_int(raw)
            return int(raw)
    if ttype == "CONST":
        _advance(state)
        raw = tok.raw if tok.raw is not None else str(tok.value)
        if state.parse_constant is not None:
            return state.parse_constant(raw)
        if raw == "NaN":
            return float("nan")
        if raw == "Infinity":
            return float("inf")
        if raw == "-Infinity":
            return float("-inf")
        _error(state, f"Unknown constant {raw!r}")
    if ttype == "BOOL":
        _advance(state)
        return tok.value
    if ttype == "NULL":
        _advance(state)
        return None
    if ttype == "{":
        return _parse_object(state)
    if ttype == "[":
        return _parse_array(state)

    _error(state, f"Unexpected token {ttype}")


def _parse_object(state: _ParserState) -> dict[str, Any]:
    _expect(state, "{")
    pairs: list[tuple[str, Any]] = []

    if state.current.type == "}":
        _advance(state)
        if state.object_pairs_hook is not None:
            return state.object_pairs_hook(pairs)
        obj = dict(pairs)
        if state.object_hook is not None:
            return state.object_hook(obj)
        return obj

    while True:
        if state.current.type != "STRING":
            _error(state, "Object keys must be strings")
        key = state.current.value
        _advance(state)
        _expect(state, ":")
        value = _parse_value(state)
        pairs.append((key, value))

        if state.current.type == "}":
            _advance(state)
            if state.object_pairs_hook is not None:
                return state.object_pairs_hook(pairs)
            obj = dict(pairs)
            if state.object_hook is not None:
                return state.object_hook(obj)
            return obj
        _expect(state, ",")
        if not state.strict and state.current.type == "}":
            _advance(state)
            if state.object_pairs_hook is not None:
                return state.object_pairs_hook(pairs)
            obj = dict(pairs)
            if state.object_hook is not None:
                return state.object_hook(obj)
            return obj


def _parse_array(state: _ParserState) -> list[Any]:
    _expect(state, "[")
    items: list[Any] = []

    if state.current.type == "]":
        _advance(state)
        return items

    while True:
        items.append(_parse_value(state))
        if state.current.type == "]":
            _advance(state)
            return items
        _expect(state, ",")
        if not state.strict and state.current.type == "]":
            _advance(state)
            return items


__all__ = ["parse", "iter_array", "JSONDecodeError"]
