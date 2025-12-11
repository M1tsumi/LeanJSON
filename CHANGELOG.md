# Changelog

All notable changes to this project will be documented in this file.

The format is inspired by [Keep a Changelog](https://keepachangelog.com/en/1.1.0/)
and the project aims to follow [Semantic Versioning](https://semver.org/) as it
matures.

## [Unreleased]

- TBD

## [0.1.0] - 2025-12-10

### Added

- Initial pure-Python JSON tokenizer (`FastScanner`), parser (`LeanParser`), and
  writer (`LeanWriter`).
- `json`-compatible API: `load`, `loads`, `dump`, `dumps`.
- Hook support: `object_hook`, `object_pairs_hook`, `parse_int`, `parse_float`,
  `parse_constant`.
- Strict and permissive parsing modes (trailing comma support when
  `strict=False`).
- Streaming APIs:
  - `iterloads` / `iterload` for arrays, single values, and NDJSON.
  - `iterdumps` / `iterdump` for normal JSON and NDJSON output.
- Benchmark tooling:
  - `leanjson.benchmarks` module.
  - `leanjson-bench` console script.
- `python -m leanjson` CLI for pretty-printing JSON/NDJSON.
- Test suite and documentation examples in `README.md`.

[Unreleased]: https://github.com/M1tsumi/LeanJSON/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/M1tsumi/LeanJSON/releases/tag/v0.1.0
