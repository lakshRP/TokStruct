# Benchmarking Notes

TokStruct provides two complementary benchmark workflows:

- quick single-file checks with `python -m tokstruct stats`
- multi-file, multi-metric reports with Matplotlib charts via
  `scripts/generate_benchmark_report.py`

## Tokenizer Backends

- `rough`: `len(text) // 4` approximation.
- `char`: one token per character.
- `wordpiece`: regex-based split approximation.
- `tiktoken` / `tiktoken:<encoding>`: optional real tokenizer backend.

## Metrics Collected

For each `example x tokenizer` pair:

- `raw_tokens`
- `encoded_tokens`
- `token_savings`
- `token_savings_pct`
- `compression_ratio` (`encoded_tokens / raw_tokens`)
- `raw_chars`
- `encoded_chars`
- `char_savings`
- `char_savings_pct`
- `schema_keys`
- `repeated_keys`

## Quick Stats (Single File)

```bash
python -m tokstruct stats examples/sample.json --tokenizers rough char wordpiece
```

## Full Report (Multiple Files + Graphs)

```bash
python scripts/generate_benchmark_report.py \
  examples/sample.json \
  examples/nested_profile.json \
  examples/mixed_array.json \
  examples/escaping.json \
  --tokenizers rough char wordpiece \
  --schema-strategy frequency \
  --out-dir docs/assets/benchmarks
```

Outputs:

- `docs/assets/benchmarks/per_file_metrics.csv`
- `docs/assets/benchmarks/tokenizer_summary.csv`
- `docs/assets/benchmarks/mean_token_savings_pct.svg`
- `docs/assets/benchmarks/mean_compression_ratio.svg`
- `docs/assets/benchmarks/token_savings_heatmap.svg`

## Current Summary Snapshot

From `docs/assets/benchmarks/tokenizer_summary.csv`:

| Tokenizer | Samples | Mean token savings | Mean savings % | Mean compression ratio |
|---|---:|---:|---:|---:|
| rough | 4 | 11.50 | 40.17% | 0.598 |
| char | 4 | 46.50 | 40.26% | 0.597 |
| wordpiece | 4 | -6.50 | -14.97% | 1.150 |

## Charts

![Mean token savings by tokenizer](assets/benchmarks/mean_token_savings_pct.svg)

![Mean compression ratio by tokenizer](assets/benchmarks/mean_compression_ratio.svg)

![Token savings heatmap](assets/benchmarks/token_savings_heatmap.svg)

## Interpreting Results

- `rough` and `char` often show clear structural savings for repeated key-heavy JSON.
- `wordpiece` or model-specific tokenizers may behave differently on punctuation-heavy syntax.
- Use the heatmap to spot payloads where savings degrade for specific tokenizers.
- Compare with `tiktoken:<encoding>` for model-adjacent decisions.

## Reproducibility

For stable comparisons:

- keep identical input formatting
- keep identical schema strategy
- keep identical tokenizer backend and version
