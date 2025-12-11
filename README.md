# LeanJSON

LeanJSON is a fast, no-frills JSON parser and serializer written entirely in Python. I built it as a drop-in replacement for the standard `json` module because I wanted something snappier without pulling in compiled extensions or external packages.

What you get:

- **Noticeably faster parsing and serialization** on typical workloads
- **No dependencies** — just pure Python
- **Clean, readable code** that's easy to hack on

## Installation

```bash
pip install leanjson
```

If you're working on the library itself, clone the repo and install in editable mode:

```bash
pip install -e .
```

## Quick Start

```python
from leanjson import loads, dumps

obj = loads('{"foo": 1, "bar": [1, 2, 3]}')
text = dumps(obj)
```

The API matches what you already know from the standard library:

- `loads` / `dumps`
- `load` / `dump`
- `JSONDecodeError`

So swapping out `import json` for `import leanjson` should just work.

### Custom Hooks

Need to transform values during parsing? LeanJSON supports the same hooks as the stdlib.

```python
from leanjson import loads

def multiply_ints(s: str) -> int:
    return int(s) * 10

def halve_floats(s: str) -> float:
    return float(s) * 0.5

def tag_constants(s: str) -> str:
    return f"const:{s}"

data = loads("123", parse_int=multiply_ints)          # 1230
pi = loads("3.0", parse_float=halve_floats)           # 1.5
nan_tagged = loads("NaN", parse_constant=tag_constants)  # "const:NaN"

def mark_objects(obj: dict) -> dict:
    obj["__processed"] = True
    return obj

result = loads('{"a": 1}', object_hook=mark_objects)
# {"a": 1, "__processed": True}
```

### Relaxed Parsing

Real-world JSON files sometimes have trailing commas. If you're dealing with messy data, flip on permissive mode:

```python
loads('{"a": 1,}', strict=False)   # {"a": 1}
loads('[1, 2,]', strict=False)     # [1, 2]
```

### Streaming Large Arrays

Got a massive JSON array? Don't load the whole thing into memory. Use `iterloads` or `iterload` to process items one at a time.

```python
from leanjson import iterloads, iterload

text = "[1, 2, 3, 4]"

for value in iterloads(text):
    print(value)

with open("data.json", "r", encoding="utf-8") as f:
    for item in iterload(f):
        do_something(item)
```

This also handles single values gracefully:

```python
list(iterloads("123"))  # [123]
```

### NDJSON Support

Newline-delimited JSON is everywhere in logging and data pipelines. LeanJSON handles it natively.

```python
from leanjson import iterloads, iterdump

# Reading
with open("events.ndjson", "r", encoding="utf-8") as f:
    for event in iterloads(f.read(), ndjson=True):
        process_event(event)

# Writing
records = [{"id": i} for i in range(5)]
with open("out.ndjson", "w", encoding="utf-8") as f:
    iterdump(records, f, ndjson=True)
```

Each record lands on its own line, ready for tools like `jq` or any log processor.

### Command Line

Once installed, you can use LeanJSON directly from your terminal:

```bash
# Pretty-print a JSON file
python -m leanjson data.json

# Handle NDJSON input
python -m leanjson --ndjson events.ndjson

# Run benchmarks against the stdlib
leanjson-bench -n 20000 -m both
```

## Why This Exists

I had a few goals in mind:

- Get roughly 2x the speed of the built-in `json` module for the kinds of data I work with
- Keep it dependency-free so it runs anywhere Python does
- Make sure it works on Python 3.9+ and resource-constrained machines like a Raspberry Pi

Check out `plan.md` if you want to see the architecture notes and where things are headed.

## Links

- **Source**: <https://github.com/M1tsumi/LeanJSON>
- **Bug reports**: <https://github.com/M1tsumi/LeanJSON/issues>

## Changelog

See [`CHANGELOG.md`](CHANGELOG.md) for the full history of changes.
