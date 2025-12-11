"""LeanJSON public API.

This module exposes a `json`-compatible interface built on top of the
internal LeanJSON scanner, parser, and writer.
"""

from .api import (
    dump,
    dumps,
    iterdump,
    iterdumps,
    iterload,
    iterloads,
    load,
    loads,
    JSONDecodeError,
)

__all__ = [
    "dump",
    "dumps",
    "iterdump",
    "iterdumps",
    "iterload",
    "iterloads",
    "load",
    "loads",
    "JSONDecodeError",
]

__version__ = "0.1.0"
