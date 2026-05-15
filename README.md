<p align="center">
  <img src="docs/assets/tokstruct-logo.svg" alt="TokStruct logo" width="960">
</p>

<p align="center">
  Compact structural JSON encoding for lower token cost with full, lossless decoding.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/python-3.10%2B-3776AB?logo=python&logoColor=white" alt="Python 3.10+">
  <img src="https://img.shields.io/badge/status-alpha-F59E0B" alt="Project status alpha">
  <img src="https://img.shields.io/badge/license-MIT-16A34A" alt="MIT license">
  <img src="https://img.shields.io/badge/format-DIST-0EA5E9" alt="DIST format">
</p>

## Overview

TokStruct converts JSON into a dictionary-indexed structural tape (DIST) that is
optimized for token efficiency while staying fully reversible.

- Lossless encode/decode for JSON-compatible values
- Deterministic output for fixed schema strategy
- Compact repeated-key representation with dictionary indexing
- Strict parser validation for malformed structural payloads
- CLI and Python APIs for encode/decode/schema/stats workflows

## Quick Start

Install local development dependencies:

```bash
pip install -e .[dev]
```

Encode JSON into TokStruct:

```bash
python -m tokstruct encode examples/sample.json -o examples/sample.tks --schema-strategy frequency
```

Decode TokStruct back to JSON:

```bash
python -m tokstruct decode examples/sample.tks -o examples/sample.decoded.json
```

Inspect token stats:

```bash
python -m tokstruct stats examples/sample.json --tokenizers rough char wordpiece
```

## Format Snapshot

DIST syntax primitives:

- Header dictionary: `@{key0,key1,...}`
- Object members: `<#0=value;#1=value>`
- Arrays: `[value;value;value]`
- Scalars:
  - strings: `'text'`
  - booleans: `t`, `f`
  - null: `n`
  - numbers: JSON-compatible literals

Example:

```json
{"user":{"id":42,"name":"Ada"},"active":true}
```

```text
@{active,id,name,user}<#0=t;#3=<#1=42;#2='Ada'>>
```

## Schema Strategy

Keys are stored once in a header dictionary and referenced with short index tokens.

- `frequency`: sort by descending key frequency, then lexical tie-break
- `insertion`: preserve first-seen key order

## CLI Commands

| Command | Description |
|---|---|
| `python -m tokstruct encode <input.json> [-o output.tks] [--schema-strategy insertion\|frequency] [--stdout]` | Encode JSON to TokStruct |
| `python -m tokstruct decode <input.tks> [-o output.json] [--stdout]` | Decode TokStruct to JSON |
| `python -m tokstruct stats <input.json> [--tokenizers ...] [--schema-strategy insertion\|frequency]` | Compare raw vs encoded token counts |
| `python -m tokstruct schema <input.json> [--strategy insertion\|frequency]` | Emit schema dictionary ordering |

Full command details: [docs/cli-reference.md](docs/cli-reference.md).

## Python API

```python
from tokstruct.encoder import encode_json
from tokstruct.decoder import decode_to_json_value

payload = {"a": 1, "b": [True, None]}
encoded = encode_json(payload, schema_strategy="frequency")
decoded = decode_to_json_value(encoded)
assert decoded == payload
```

API docs: [docs/python-api.md](docs/python-api.md).

## Benchmarks

TokStruct includes a multi-metric benchmark workflow with tokenizer comparisons
and Matplotlib charts.

Generate benchmark CSVs and graphs:

```bash
python scripts/generate_benchmark_report.py \
  examples/sample.json \
  examples/nested_profile.json \
  examples/mixed_array.json \
  examples/escaping.json \
  --tokenizers rough char wordpiece
```

Per-file metrics include:

- raw/encoded token counts
- absolute and percent token savings
- compression ratio (`encoded_tokens / raw_tokens`)
- raw/encoded character counts
- absolute and percent character savings
- schema key count and repeated-key count

Tokenizer summary (from `docs/assets/benchmarks/tokenizer_summary.csv`):

| Tokenizer | Samples | Mean token savings | Mean savings % | Mean compression ratio |
|---|---:|---:|---:|---:|
| rough | 4 | 11.50 | 40.17% | 0.598 |
| char | 4 | 46.50 | 40.26% | 0.597 |
| wordpiece | 4 | -6.50 | -14.97% | 1.150 |

<p align="center">
  <img src="docs/assets/benchmarks/mean_token_savings_pct.svg" alt="Mean token savings by tokenizer" width="820">
</p>

<p align="center">
  <img src="docs/assets/benchmarks/mean_compression_ratio.svg" alt="Mean compression ratio by tokenizer" width="820">
</p>

<p align="center">
  <img src="docs/assets/benchmarks/token_savings_heatmap.svg" alt="Token savings heatmap by example and tokenizer" width="820">
</p>

Full artifacts:

- `docs/assets/benchmarks/per_file_metrics.csv`
- `docs/assets/benchmarks/tokenizer_summary.csv`
- `docs/assets/benchmarks/mean_token_savings_pct.svg`
- `docs/assets/benchmarks/mean_compression_ratio.svg`
- `docs/assets/benchmarks/token_savings_heatmap.svg`

Demo walkthrough: [docs/final_demo.md](docs/final_demo.md).

## Documentation

- [Documentation Index](docs/index.md)
- [Quickstart](docs/quickstart.md)
- [Format Spec](docs/format-spec.md)
- [Architecture](docs/architecture.md)
- [Benchmarking Notes](docs/benchmarking.md)
- [Formal EBNF](docs/tokstruct.ebnf)

## Development

Run tests:

```bash
PYTHONPATH=src python -m pytest -q
```

CI workflow: [`.github/workflows/ci.yml`](.github/workflows/ci.yml).

## Contributing

- [Contributing Guide](CONTRIBUTING.md)
- [Code of Conduct](CODE_OF_CONDUCT.md)
- [Security Policy](SECURITY.md)
- [Changelog](CHANGELOG.md)

## License

MIT. See [LICENSE](LICENSE).
