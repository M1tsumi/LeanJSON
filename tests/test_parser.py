import json

import pytest

from leanjson.api import loads, JSONDecodeError


def test_parse_primitives():
    assert loads("null") is None
    assert loads("true") is True
    assert loads("false") is False
    assert loads("123") == 123
    assert loads("3.14") == 3.14
    assert loads('"hello"') == "hello"


def test_parse_array_and_object():
    text = '{"a": 1, "b": [1, 2, 3], "c": {"d": "x"}}'
    result = loads(text)
    assert result == {"a": 1, "b": [1, 2, 3], "c": {"d": "x"}}


def test_invalid_json_raises_decode_error():
    with pytest.raises(JSONDecodeError):
        loads('{"a": 1,,}')


def test_compat_with_stdlib_for_simple_cases():
    payloads = [
        "{}",
        "[]",
        '{"a": 1, "b": 2}',
        '[1, 2, 3, 4]',
        '{"nested": {"x": [1, 2, 3]} }',
    ]
    for text in payloads:
        assert loads(text) == json.loads(text)


def test_parse_int_and_float_hooks():
    def my_int(s: str) -> int:
        return int(s) * 10

    def my_float(s: str) -> float:
        return float(s) * 0.5

    assert loads("123", parse_int=my_int) == 1230
    assert loads("3.0", parse_float=my_float) == 1.5


def test_object_hook_and_pairs_hook_precedence():
    def obj_hook(d):
        d["__hook"] = True
        return d

    def pairs_hook(pairs):
        return {"pairs": pairs}

    text = '{"a": 1, "b": 2}'

    result_pairs = loads(text, object_pairs_hook=pairs_hook, object_hook=obj_hook)
    assert result_pairs == {"pairs": [("a", 1), ("b", 2)]}

    result_obj = loads(text, object_hook=obj_hook)
    assert result_obj == {"a": 1, "b": 2, "__hook": True}


def test_parse_constant_and_trailing_commas_strict_vs_permissive():
    import math

    # parse_constant hooks
    def const_hook(s: str):
        return f"const:{s}"

    assert math.isnan(loads("NaN"))
    assert loads("Infinity") == float("inf")
    assert loads("-Infinity") == float("-inf")
    assert loads("NaN", parse_constant=const_hook) == "const:NaN"

    # Trailing commas should fail in strict mode
    with pytest.raises(JSONDecodeError):
        loads("{\"a\": 1,}")
    with pytest.raises(JSONDecodeError):
        loads("[1, 2,]")

    # And be accepted when strict=False
    assert loads("{\"a\": 1,}", strict=False) == {"a": 1}
    assert loads("[1, 2,]", strict=False) == [1, 2]
