"""Public JSON-compatible API for LeanJSON.

This module mirrors the standard :mod:`json` interface where practical
while delegating core work to the optimized scanner/parser/writer.
"""

from __future__ import annotations

from typing import Any, IO, Iterable, Iterator

from .parser import JSONDecodeError, parse as _parse, iter_array as _iter_array
from .writer import dumps as _dumps_impl


def loads(
    s: str,
    *,
    cls: None | type = None,
    object_hook=None,
    parse_float=None,
    parse_int=None,
    parse_constant=None,
    object_pairs_hook=None,
    strict: bool = True,
    **kwargs,
) -> Any:
    """Deserialize *s* (a :class:`str` instance containing JSON data).

    For now, most advanced hooks (``object_hook``, ``parse_float``, etc.)
    are accepted for API compatibility but ignored.
    """

    if not isinstance(s, str):
        raise TypeError(
            "the JSON object must be str, bytes or bytearray, not " + type(s).__name__
        )

    return _parse(
        s,
        object_hook=object_hook,
        object_pairs_hook=object_pairs_hook,
        parse_int=parse_int,
        parse_float=parse_float,
        parse_constant=parse_constant,
        strict=strict,
    )


def load(
    fp: IO[str],
    *,
    cls: None | type = None,
    object_hook=None,
    parse_float=None,
    parse_int=None,
    parse_constant=None,
    object_pairs_hook=None,
    **kwargs,
) -> Any:
    """Deserialize JSON content from a text file-like object."""

    return loads(
        fp.read(),
        cls=cls,
        object_hook=object_hook,
        parse_float=parse_float,
        parse_int=parse_int,
        parse_constant=parse_constant,
        object_pairs_hook=object_pairs_hook,
        strict=strict,
        **kwargs,
    )


def iterloads(
    s: str,
    *,
    ndjson: bool = False,
    cls: None | type = None,
    object_hook=None,
    parse_float=None,
    parse_int=None,
    parse_constant=None,
    object_pairs_hook=None,
    strict: bool = True,
    **kwargs,
) -> Iterator[Any]:
    if not isinstance(s, str):
        raise TypeError(
            "the JSON object must be str, bytes or bytearray, not " + type(s).__name__
        )

    if ndjson:
        for line in s.splitlines():
            if not line.strip():
                continue
            yield loads(
                line,
                cls=cls,
                object_hook=object_hook,
                parse_float=parse_float,
                parse_int=parse_int,
                parse_constant=parse_constant,
                object_pairs_hook=object_pairs_hook,
                strict=strict,
                **kwargs,
            )
        return

    stripped = s.lstrip()
    if stripped.startswith("["):
        yield from _iter_array(
            s,
            object_hook=object_hook,
            object_pairs_hook=object_pairs_hook,
            parse_int=parse_int,
            parse_float=parse_float,
            parse_constant=parse_constant,
            strict=strict,
        )
    else:
        yield _parse(
            s,
            object_hook=object_hook,
            object_pairs_hook=object_pairs_hook,
            parse_int=parse_int,
            parse_float=parse_float,
            parse_constant=parse_constant,
            strict=strict,
        )


def iterload(
    fp: IO[str],
    *,
    ndjson: bool = False,
    cls: None | type = None,
    object_hook=None,
    parse_float=None,
    parse_int=None,
    parse_constant=None,
    object_pairs_hook=None,
    **kwargs,
) -> Iterator[Any]:
    if ndjson:
        for line in fp:
            if not line.strip():
                continue
            yield loads(
                line,
                cls=cls,
                object_hook=object_hook,
                parse_float=parse_float,
                parse_int=parse_int,
                parse_constant=parse_constant,
                object_pairs_hook=object_pairs_hook,
                **kwargs,
            )
    else:
        text = fp.read()
        yield from iterloads(
            text,
            ndjson=False,
            cls=cls,
            object_hook=object_hook,
            parse_float=parse_float,
            parse_int=parse_int,
            parse_constant=parse_constant,
            object_pairs_hook=object_pairs_hook,
            strict=strict,
            **kwargs,
        )


def dumps(
    obj: Any,
    *,
    skipkeys: bool = False,
    ensure_ascii: bool = True,
    check_circular: bool = True,
    allow_nan: bool = True,
    cls: None | type = None,
    indent: int | None = None,
    separators: tuple[str, str] | None = None,
    default=None,
    sort_keys: bool = False,
    **kwargs,
) -> str:
    """Serialize *obj* to a JSON-formatted :class:`str`.

    Many advanced options are accepted but not yet implemented; they are
    kept for API compatibility and may be supported in future versions.
    """

    if skipkeys:
        raise NotImplementedError("skipkeys=True is not yet supported in LeanJSON")
    if not allow_nan:
        # The core writer currently uses Python's float formatting, which
        # matches the standard json module's default (allow_nan=True).
        raise NotImplementedError("allow_nan=False is not yet supported in LeanJSON")
    if default is not None:
        raise NotImplementedError("default=... is not yet supported in LeanJSON")

    return _dumps_impl(
        obj,
        ensure_ascii=ensure_ascii,
        sort_keys=sort_keys,
        separators=separators,
        indent=indent,
    )


def dump(
    obj: Any,
    fp: IO[str],
    *,
    skipkeys: bool = False,
    ensure_ascii: bool = True,
    check_circular: bool = True,
    allow_nan: bool = True,
    cls: None | type = None,
    indent: int | None = None,
    separators: tuple[str, str] | None = None,
    default=None,
    sort_keys: bool = False,
    **kwargs,
) -> None:
    """Serialize *obj* as JSON to a text file-like object *fp*."""

    s = dumps(
        obj,
        skipkeys=skipkeys,
        ensure_ascii=ensure_ascii,
        check_circular=check_circular,
        allow_nan=allow_nan,
        cls=cls,
        indent=indent,
        separators=separators,
        default=default,
        sort_keys=sort_keys,
        **kwargs,
    )
    fp.write(s)


def iterdumps(
    obj: Any,
    *,
    ndjson: bool = False,
    skipkeys: bool = False,
    ensure_ascii: bool = True,
    check_circular: bool = True,
    allow_nan: bool = True,
    cls: None | type = None,
    indent: int | None = None,
    separators: tuple[str, str] | None = None,
    default=None,
    sort_keys: bool = False,
    **kwargs,
) -> Iterator[str]:
    if ndjson:
        for item in obj:  # type: ignore[assignment]
            yield dumps(
                item,
                skipkeys=skipkeys,
                ensure_ascii=ensure_ascii,
                check_circular=check_circular,
                allow_nan=allow_nan,
                cls=cls,
                indent=indent,
                separators=separators,
                default=default,
                sort_keys=sort_keys,
                **kwargs,
            ) + "\n"
    else:
        yield dumps(
            obj,
            skipkeys=skipkeys,
            ensure_ascii=ensure_ascii,
            check_circular=check_circular,
            allow_nan=allow_nan,
            cls=cls,
            indent=indent,
            separators=separators,
            default=default,
            sort_keys=sort_keys,
            **kwargs,
        )


def iterdump(
    obj: Any,
    fp: IO[str],
    *,
    ndjson: bool = False,
    skipkeys: bool = False,
    ensure_ascii: bool = True,
    check_circular: bool = True,
    allow_nan: bool = True,
    cls: None | type = None,
    indent: int | None = None,
    separators: tuple[str, str] | None = None,
    default=None,
    sort_keys: bool = False,
    **kwargs,
) -> None:
    for chunk in iterdumps(
        obj,
        ndjson=ndjson,
        skipkeys=skipkeys,
        ensure_ascii=ensure_ascii,
        check_circular=check_circular,
        allow_nan=allow_nan,
        cls=cls,
        indent=indent,
        separators=separators,
        default=default,
        sort_keys=sort_keys,
        **kwargs,
    ):
        fp.write(chunk)


__all__ = [
    "loads",
    "load",
    "iterloads",
    "iterload",
    "dumps",
    "dump",
    "iterdumps",
    "iterdump",
    "JSONDecodeError",
]
