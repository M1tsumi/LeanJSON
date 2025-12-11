import json

from leanjson.api import dumps, loads


def roundtrip(obj):
    text = dumps(obj, sort_keys=True)
    return loads(text)


def test_basic_roundtrip():
    obj = {"a": 1, "b": [1, 2, 3], "c": {"x": True, "y": None}}
    assert roundtrip(obj) == obj


def test_string_escaping():
    obj = {"text": "line1\nline2\t\"quote\""}
    text = dumps(obj)
    assert json.loads(text) == obj


def test_indent_option():
    obj = {"a": [1, 2]}
    text = dumps(obj, indent=2, sort_keys=True)
    # Should be parseable and contain newlines/indentation
    assert "\n" in text
    assert json.loads(text) == obj
