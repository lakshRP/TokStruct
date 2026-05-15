# Format Specification (DIST)

TokStruct uses a dictionary-indexed structural tape (DIST) representation.

## Document Structure

Each encoded document is:

```text
@{key_dictionary}value_payload
```

Example:

```text
@{active,id,name,user}<#0=t;#3=<#1=42;#2='Ada'>>
```

## Components

1. Header dictionary:
   - `@{...}` contains unique object keys.
   - position defines key reference index.
2. Object values:
   - `<#idx=value;#idx=value>`
3. Array values:
   - `[value;value;value]`
4. Scalars:
   - string: `'text'` with escapes
   - number: JSON-compatible numeric literal
   - boolean: `t` / `f`
   - null: `n`

## Escaping

Strings support:

- `\\`
- `\'`
- `\n`
- `\r`
- `\t`
- `\uXXXX` (4 hex digits)

Control characters below `0x20` are escaped.

## Determinism Rules

1. Key dictionary order is deterministic by selected schema strategy.
2. Object members in payload are sorted by dictionary index.
3. Same input value + same schema strategy -> identical output.

## Correctness and Reversibility

Decoding is lossless for JSON-compatible values:

- objects
- arrays
- strings
- finite numbers
- booleans
- null

Decoder rejects malformed input (invalid escapes, out-of-range key refs, duplicate keys, malformed numbers, trailing tokens).
