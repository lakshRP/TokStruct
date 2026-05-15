# Architecture

TokStruct is split into focused modules:

## `encoder.py`

- Builds dictionary header from object keys.
- Encodes payload recursively with key references.
- Guarantees deterministic output for a given input + strategy.

## `decoder.py`

- Tokenizes input into structural/scalar tokens.
- Parses with recursive descent.
- Applies strict validation rules for grammar correctness.

## `schema.py`

- Collects keys and frequency stats.
- Builds deterministic dictionary ordering.
- Exposes repeated-key analysis used by CLI reporting.

## `stats.py`

- Compares raw JSON and encoded text token usage.
- Supports multiple tokenizer backends and optional `tiktoken`.

## `cli.py`

- File-based commands for encode/decode/stats/schema.
- Provides robust error messages for invalid JSON or TokStruct input.

## Complexity

For input length `n` and nesting depth `d`:

- Encode: `O(n)` time, `O(n)` space.
- Decode: `O(n)` time, `O(n)` space, `O(d)` recursion stack.
