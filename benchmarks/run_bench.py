"""Compatibility wrapper for the new benchmark CLI.

This module now simply delegates to :mod:`leanjson.benchmarks` so
there is a single implementation of the benchmark logic.

Run with::

    python -m benchmarks.run_bench
"""

from __future__ import annotations

from leanjson.benchmarks import main


if __name__ == "__main__":  # pragma: no cover - manual benchmark
    main()
