# TokStruct Phase 1: Architecture and Grammar Design

## Objective
Design a compact structural language that can encode JSON into a token-efficient format while preserving full structure and allowing lossless decoding.

## Common Example JSON
```json
{
  "user": {"id": 42, "name": "Ada"},
  "scores": [10, 12, null],
  "active": true
}
```

## Candidate Compact Grammars

### Candidate A: Mini-JSON Compact (MJC)
**Shape**
- Objects: `{k:v,k2:v2}`
- Arrays: `[v1,v2]`
- Strings: `'text'`
- Booleans/null: `t`, `f`, `n`

**Example**
```text
{user:{id:42,name:'Ada'},scores:[10,12,n],active:t}
```

**Tradeoffs**
- Token efficiency: medium (better than JSON due to removed quotes around safe keys and short literals).
- Readability: high.
- Parsing complexity: low.
- Limitation: repeated keys across documents are not compressed.

### Candidate B: Typed Prefix Tree (TPT)
**Shape**
- Object: `o(...)`
- Array: `a(...)`
- String: `s'...'`
- Number: `i42` or `f3.14`
- Bool/null: `b1`, `b0`, `n`

**Example**
```text
o(user:o(id:i42,name:s'Ada'),scores:a(i10,i12,n),active:b1)
```

**Tradeoffs**
- Token efficiency: medium-low (extra type prefixes can increase tokens).
- Readability: medium.
- Parsing complexity: medium.
- Benefit: explicit scalar typing and strict decoding.

### Candidate C: Dictionary-Indexed Structural Tape (DIST)
**Shape**
- Global key dictionary header: `@{k0,k1,k2,...}`
- Object: `<#idx=value;#idx=value>`
- Array: `[value;value;value]`
- Strings: `'text'`
- Bool/null: `t`, `f`, `n`

**Example**
```text
@{user,id,name,scores,active}<#0=<#1=42;#2='Ada'>;#3=[10;12;n];#4=t>
```

**Tradeoffs**
- Token efficiency: high (key reuse via index references, short delimiters, minimal literals).
- Readability: medium-low.
- Parsing complexity: medium (two-pass parse: dictionary then payload).
- Benefit: strongest compression potential for repeated object keys and nested structures.

## Chosen Grammar
**Chosen design:** Candidate C (Dictionary-Indexed Structural Tape, DIST).

**Why this is best for LLM tokenization efficiency**
- Repeated keys become short `#<index>` references.
- Structural characters (`@`, `{}`, `<>`, `[]`, `;`, `=`) are compact and highly repetitive.
- Scalar literals are concise (`t`, `f`, `n`) and strings use one quoting style.
- Works well with schema compression by reordering dictionary entries by frequency.

## Formal Grammar (EBNF)
```ebnf
document     = key_dictionary value ;
key_dictionary = "@{" key_entry { "," key_entry } "}" ;
key_entry    = bare_key | string ;

value        = object | array | string | number | "t" | "f" | "n" ;
object       = "<" [ member { ";" member } ] ">" ;
member       = key_ref "=" value ;
key_ref      = "#" uint ;
array        = "[" [ value { ";" value } ] "]" ;

bare_key     = key_start { key_char } ;
key_start    = "A".."Z" | "a".."z" | "_" ;
key_char     = key_start | "0".."9" | "-" ;

string       = "'" { str_char | escape } "'" ;
escape       = "\\" ("\\" | "'" | "n" | "r" | "t" | "u" hex hex hex hex) ;

number       = ["-"] int [frac] [exp] ;
int          = "0" | nonzero_digit {digit} ;
frac         = "." digit {digit} ;
exp          = ("e" | "E") ["+" | "-"] digit {digit} ;

uint         = digit {digit} ;
nonzero_digit = "1".."9" ;
digit        = "0".."9" ;
hex          = digit | "a".."f" | "A".."F" ;
```

## System Architecture

### 1. Encoder (`tokstruct/encoder.py`)
- Input: Python value (parsed JSON tree).
- Steps:
  1. Validate supported JSON types.
  2. Extract key inventory (object keys) and build dictionary.
  3. Encode recursively into DIST payload.
- Output: TokStruct string.

### 2. Decoder (`tokstruct/decoder.py`)
- Input: TokStruct string.
- Steps:
  1. Parse dictionary header.
  2. Parse payload with recursive descent parser.
  3. Rehydrate JSON-compatible Python values.
- Output: Python value and optional JSON string.

### 3. Tokenizer Stats Module (`tokstruct/stats.py`)
- Compare approximate token usage between:
  - raw JSON
  - TokStruct encoding
- Support pluggable backends:
  - built-in heuristic counter
  - optional `tiktoken` integration

### 4. Schema Compression Module (`tokstruct/schema.py`)
- Build and optimize key dictionary.
- Strategies:
  - insertion-order dictionary
  - frequency-based dictionary ordering
- Provide metadata for encoder and stats.

### 5. CLI Interface (`tokstruct/cli.py`)
Commands (Phase 1 skeleton only):
- `tokstruct encode <input.json>`
- `tokstruct decode <input.tks>`
- `tokstruct stats <input.json>`
- `tokstruct schema <input.json>`

## Initial Repo Structure
```text
TokStruct/
  agent_log.txt
  pyproject.toml
  README.md
  docs/
    phase1_design.md
    tokstruct.ebnf
  src/
    tokstruct/
      __init__.py
      __main__.py
      cli.py
      types.py
      grammar.py
      schema.py
      encoder.py
      decoder.py
      stats.py
  tests/
    test_phase1_scaffold.py
  examples/
    sample.json
    sample.tks
```
