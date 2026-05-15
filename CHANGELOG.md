# Changelog

All notable changes to this project are documented in this file.

The format is based on Keep a Changelog, and this project follows Semantic Versioning.

## [0.1.0] - 2026-04-10

### Added

- DIST grammar design and formal EBNF.
- Deterministic schema-aware encoder with key dictionary header.
- Strict tokenizer + recursive-descent decoder.
- CLI commands for `encode`, `decode`, `stats`, and `schema`.
- Token statistics module with `rough`, `char`, `wordpiece`, and optional `tiktoken` backends.
- Integration, round-trip, and CLI tests.
- Example JSON and TokStruct artifacts with final demo documentation.
