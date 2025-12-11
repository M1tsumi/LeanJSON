import io

from leanjson import (
    iterloads,
    iterload,
    iterdumps,
    iterdump,
    loads,
)


def test_iterloads_array():
    data = "[1, 2, 3, 4]"
    items = list(iterloads(data))
    assert items == [1, 2, 3, 4]


def test_iterloads_single_value():
    data = "123"
    items = list(iterloads(data))
    assert items == [123]


def test_iterloads_array_trailing_comma_permissive():
    data = "[1, 2,]"
    # strict=True (default) should fail
    import pytest
    from leanjson import JSONDecodeError

    with pytest.raises(JSONDecodeError):
        list(iterloads(data))

    # strict=False should parse successfully
    items = list(iterloads(data, strict=False))
    assert items == [1, 2]


def test_iterloads_ndjson_string():
    text = "{\"a\": 1}\n{\"a\": 2}\n\n{\"a\": 3}\n"
    items = list(iterloads(text, ndjson=True))
    assert items == [{"a": 1}, {"a": 2}, {"a": 3}]


def test_iterload_file_and_iterdump_roundtrip_ndjson():
    records = [{"i": i} for i in range(5)]

    # Write NDJSON to an in-memory file
    buf = io.StringIO()
    iterdump(records, buf, ndjson=True)
    contents = buf.getvalue()

    # Read back via iterload with ndjson=True
    buf2 = io.StringIO(contents)
    loaded = list(iterload(buf2, ndjson=True))
    assert loaded == records


def test_iterdumps_single_value_and_parse():
    obj = {"x": [1, 2, 3]}
    chunks = list(iterdumps(obj))
    assert len(chunks) == 1
    assert loads(chunks[0]) == obj
