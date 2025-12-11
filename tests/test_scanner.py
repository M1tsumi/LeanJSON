import pytest

from leanjson.scanner import FastScanner, Token, ScanError


def collect_types_values(text: str):
    scanner = FastScanner(text)
    return [(t.type, t.value) for t in scanner]


def test_basic_tokens_object():
    types_values = collect_types_values('{"a": 1, "b": true, "c": null}')
    assert types_values[-1][0] == "EOF"
    assert ("{", "{") in types_values
    assert ("}", "}") in types_values


def test_string_escapes_and_unicode():
    scanner = FastScanner('"line\\n"')
    tok = scanner.next_token()
    assert tok.type == "STRING"
    assert tok.value == "line\n"

    scanner = FastScanner('"unicode \\u263A"')
    tok = scanner.next_token()
    # Expect the JSON \u escape to be decoded to a single Unicode codepoint
    assert tok.value == "unicode \u263a"


def test_invalid_string_raises():
    scanner = FastScanner('"unterminated')
    with pytest.raises(ScanError):
        scanner.next_token()


def test_number_parsing():
    cases = [
        ("0", 0),
        ("-1", -1),
        ("10", 10),
        ("3.14", 3.14),
        ("1e3", 1000.0),
    ]
    for text, expected in cases:
        scanner = FastScanner(text)
        tok = scanner.next_token()
        assert tok.type == "NUMBER"
        assert tok.value == expected
