"""Fast JSON tokenizer (FastScanner).

This module converts a JSON text into a stream of typed tokens with
minimal allocations. It is intentionally small and dependency-free.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Iterator, Optional


_WHITESPACE = " \t\r\n"
_DIGITS = "0123456789"
_HEX_DIGITS = "0123456789abcdefABCDEF"


@dataclass(frozen=True)
class Token:
    type: str
    value: Any
    pos: int  # 0-based index in the original document
    raw: Optional[str] = None


class ScanError(Exception):
    """Low-level scanning error.

    The higher-level parser converts these into JSONDecodeError.
    """


class FastScanner:
    """Single-pass JSON tokenizer.

    Usage:
        scanner = FastScanner(text)
        for token in scanner:
            ...
    """

    def __init__(self, text: str) -> None:
        self._text = text
        self._len = len(text)
        self._i = 0

    def __iter__(self) -> Iterator[Token]:  # pragma: no cover - trivial wrapper
        while True:
            tok = self.next_token()
            yield tok
            if tok.type == "EOF":
                break

    def next_token(self) -> Token:
        self._skip_whitespace()
        i = self._i
        if i >= self._len:
            return Token("EOF", None, i)

        ch = self._text[i]

        # Structural characters
        if ch in "{}[]:,":
            self._i += 1
            return Token(ch, ch, i)

        if ch == '"':
            return self._scan_string()

        # JSON constants used with parse_constant: NaN, Infinity, -Infinity
        if self._text.startswith("NaN", i):
            self._i += 3
            return Token("CONST", "NaN", i, raw="NaN")
        if self._text.startswith("Infinity", i):
            self._i += 8
            return Token("CONST", "Infinity", i, raw="Infinity")
        if self._text.startswith("-Infinity", i):
            self._i += 9
            return Token("CONST", "-Infinity", i, raw="-Infinity")

        if ch == "-" or ch in _DIGITS:
            return self._scan_number()

        # Literals: true / false / null
        if self._text.startswith("true", i):
            self._i += 4
            return Token("BOOL", True, i)
        if self._text.startswith("false", i):
            self._i += 5
            return Token("BOOL", False, i)
        if self._text.startswith("null", i):
            self._i += 4
            return Token("NULL", None, i)

        raise ScanError(f"Unexpected character {ch!r} at position {i}")

    # Internal helpers -------------------------------------------------

    def _skip_whitespace(self) -> None:
        text = self._text
        n = self._len
        i = self._i
        while i < n and text[i] in _WHITESPACE:
            i += 1
        self._i = i

    def _scan_string(self) -> Token:
        text = self._text
        n = self._len
        i = self._i
        assert text[i] == '"'
        i += 1
        start_pos = self._i
        chunks: list[str] = []
        chunk_start = i

        while i < n:
            ch = text[i]
            if ch == '"':
                # End of string
                if chunk_start != i:
                    chunks.append(text[chunk_start:i])
                self._i = i + 1
                return Token("STRING", "".join(chunks), start_pos)
            if ch == "\\":
                # Flush any literal segment before the escape
                if chunk_start != i:
                    chunks.append(text[chunk_start:i])
                if i + 1 >= n:
                    raise ScanError("Unterminated escape sequence in string")
                esc = text[i + 1]
                i += 2
                if esc == '"':
                    chunks.append('"')
                elif esc == "\\":
                    chunks.append("\\")
                elif esc == "/":
                    chunks.append("/")
                elif esc == "b":
                    chunks.append("\b")
                elif esc == "f":
                    chunks.append("\f")
                elif esc == "n":
                    chunks.append("\n")
                elif esc == "r":
                    chunks.append("\r")
                elif esc == "t":
                    chunks.append("\t")
                elif esc == "u":
                    if i + 4 > n:
                        raise ScanError("Incomplete Unicode escape in string")
                    hex_digits = text[i : i + 4]
                    if not all(c in _HEX_DIGITS for c in hex_digits):
                        raise ScanError("Invalid Unicode escape in string")
                    codepoint = int(hex_digits, 16)
                    chunks.append(chr(codepoint))
                    i += 4
                else:
                    raise ScanError(f"Invalid escape character {esc!r} in string")
                chunk_start = i
                continue
            if ord(ch) < 0x20:
                raise ScanError("Control character in string literal")
            i += 1

        raise ScanError("Unterminated string literal")

    def _scan_number(self) -> Token:
        text = self._text
        n = self._len
        i = self._i
        start = i

        # Optional sign
        if text[i] == "-":
            i += 1
            if i >= n or text[i] not in _DIGITS:
                raise ScanError("Invalid number literal")

        # Integer part
        if text[i] == "0":
            i += 1
            if i < n and text[i] in _DIGITS:
                raise ScanError("Invalid number with leading zeros")
        else:
            while i < n and text[i] in _DIGITS:
                i += 1

        # Fraction
        if i < n and text[i] == ".":
            i += 1
            if i >= n or text[i] not in _DIGITS:
                raise ScanError("Invalid fractional part in number")
            while i < n and text[i] in _DIGITS:
                i += 1

        # Exponent
        if i < n and text[i] in "eE":
            i += 1
            if i < n and text[i] in "+-":
                i += 1
            if i >= n or text[i] not in _DIGITS:
                raise ScanError("Invalid exponent in number")
            while i < n and text[i] in _DIGITS:
                i += 1

        self._i = i
        raw = text[start:i]
        value: Any
        if any(c in raw for c in ".eE"):
            value = float(raw)
        else:
            value = int(raw)
        return Token("NUMBER", value, start, raw=raw)
