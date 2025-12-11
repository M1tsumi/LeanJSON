"""Benchmark helpers and CLI for LeanJSON.

This module powers the ``leanjson-bench`` console script and can also
be invoked directly via ``python -m leanjson.benchmarks``.
"""

from __future__ import annotations

import argparse
import json
import timeit
from typing import Any, Dict

from . import dumps as lean_dumps
from . import loads as lean_loads


def _make_sample_obj() -> Dict[str, Any]:
    return {
        "id": 123,
        "name": "Nonprofit Data Sample",
        "values": list(range(100)),
        "nested": {"a": True, "b": None, "c": ["x", "y", "z"]},
    }


def _bench(label: str, func, number: int) -> float:
    timer = timeit.Timer(func)
    secs = min(timer.repeat(repeat=3, number=number))
    return secs / number


def run_benchmarks(iterations: int = 10000, mode: str = "both") -> Dict[str, float]:
    sample_obj = _make_sample_obj()
    sample_json = json.dumps(sample_obj)

    results: Dict[str, float] = {}

    if mode in ("loads", "both"):
        results["json.loads"] = _bench(
            "json.loads",
            lambda: json.loads(sample_json),
            iterations,
        )
        results["leanjson.loads"] = _bench(
            "leanjson.loads",
            lambda: lean_loads(sample_json),
            iterations,
        )

    if mode in ("dumps", "both"):
        results["json.dumps"] = _bench(
            "json.dumps",
            lambda: json.dumps(sample_obj),
            iterations,
        )
        results["leanjson.dumps"] = _bench(
            "leanjson.dumps",
            lambda: lean_dumps(sample_obj),
            iterations,
        )

    return results


def _print_human(results: Dict[str, float]) -> None:
    if not results:
        print("No benchmarks were run.")
        return

    print("Benchmark results (ms/op):")
    width = max(len(k) for k in results) + 2
    for name, secs in results.items():
        print(f"{name.ljust(width)} {secs * 1000:.4f}")

    if "json.loads" in results and "leanjson.loads" in results:
        speedup = results["json.loads"] / results["leanjson.loads"]
        print(f"\nloads speedup vs stdlib: {speedup:.2f}x")
    if "json.dumps" in results and "leanjson.dumps" in results:
        speedup = results["json.dumps"] / results["leanjson.dumps"]
        print(f"dumps speedup vs stdlib: {speedup:.2f}x")


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Benchmark LeanJSON vs stdlib json")
    parser.add_argument(
        "-n",
        "--iterations",
        type=int,
        default=10000,
        help="Number of iterations per benchmark (default: 10000)",
    )
    parser.add_argument(
        "-m",
        "--mode",
        choices=["loads", "dumps", "both"],
        default="both",
        help="Which operations to benchmark (default: both)",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        dest="json_output",
        help="Output results as JSON for machine consumption",
    )

    args = parser.parse_args(argv)

    results = run_benchmarks(iterations=args.iterations, mode=args.mode)

    if args.json_output:
        print(json.dumps({k: v * 1000 for k, v in results.items()}, indent=2))
    else:
        _print_human(results)


if __name__ == "__main__":  # pragma: no cover - manual benchmark
    main()
