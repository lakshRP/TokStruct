# CLI Reference

Entry point:

```bash
python -m tokstruct <command> ...
```

## `encode`

Encode JSON file into TokStruct.

```bash
python -m tokstruct encode <input.json> [-o output.tks] [--schema-strategy insertion|frequency] [--stdout]
```

Options:

- `-o, --output`: output file path (default: input with `.tks` extension).
- `--schema-strategy`: dictionary key ordering strategy.
- `--stdout`: print encoded text to stdout.

## `decode`

Decode TokStruct file into pretty-printed JSON.

```bash
python -m tokstruct decode <input.tks> [-o output.json] [--stdout]
```

Options:

- `-o, --output`: output file path (default: input with `.decoded.json` extension).
- `--stdout`: print decoded JSON to stdout.

## `stats`

Compute raw-vs-encoded token comparisons.

```bash
python -m tokstruct stats <input.json> [--tokenizers ...] [--schema-strategy insertion|frequency]
```

Options:

- `--tokenizers`: one or more backends:
  - `rough`
  - `char`
  - `wordpiece`
  - `tiktoken`
  - `tiktoken:<encoding>`
- `--schema-strategy`: encoding strategy used before token comparison.

## `schema`

Inspect dictionary mapping and repeated keys.

```bash
python -m tokstruct schema <input.json> [--strategy insertion|frequency]
```
