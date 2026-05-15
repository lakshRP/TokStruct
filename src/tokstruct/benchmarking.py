"""Benchmark metric utilities for TokStruct token and size comparisons."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from statistics import mean, median
from typing import Iterable

from tokstruct.encoder import TokStructEncoder
from tokstruct.schema import repeated_keys
from tokstruct.stats import compare_with_tokenizers


@dataclass(frozen=True)
class BenchmarkMetricRow:
    """Per-example and per-tokenizer benchmark metrics."""

    example: str
    tokenizer: str
    schema_strategy: str
    raw_chars: int
    encoded_chars: int
    char_savings: int
    char_savings_pct: float
    raw_tokens: int
    encoded_tokens: int
    token_savings: int
    token_savings_pct: float
    compression_ratio: float
    schema_keys: int
    repeated_keys: int


@dataclass(frozen=True)
class TokenizerSummaryRow:
    """Aggregate summary metrics grouped by tokenizer backend."""

    tokenizer: str
    samples: int
    mean_token_savings: float
    mean_token_savings_pct: float
    median_token_savings_pct: float
    min_token_savings_pct: float
    max_token_savings_pct: float
    mean_compression_ratio: float
    mean_char_savings: float
    mean_char_savings_pct: float


def benchmark_payload(
    raw_json: str,
    tokenizers: Iterable[str],
    *,
    example: str,
    schema_strategy: str = "frequency",
) -> list[BenchmarkMetricRow]:
    """
    Compute benchmark metrics for a JSON payload across tokenizer backends.

    Args:
        raw_json: Original JSON text.
        tokenizers: Tokenizer backend names.
        example: Human-readable example identifier.
        schema_strategy: TokStruct schema strategy used for encoding.
    """
    value = json.loads(raw_json)
    result = TokStructEncoder(schema_strategy=schema_strategy).encode(value)
    encoded_text = result.encoded

    raw_chars = len(raw_json)
    encoded_chars = len(encoded_text)
    char_savings = raw_chars - encoded_chars
    char_savings_pct = _pct(char_savings, raw_chars)

    repeated_count = len(repeated_keys(value))
    schema_key_count = len(result.key_dictionary)

    tokenizer_names = list(dict.fromkeys(tokenizers))
    stats_map = compare_with_tokenizers(raw_json, encoded_text, tokenizer_names)

    rows: list[BenchmarkMetricRow] = []
    for tokenizer in tokenizer_names:
        stats = stats_map[tokenizer]
        token_savings = stats.raw_tokens - stats.tokstruct_tokens
        rows.append(
            BenchmarkMetricRow(
                example=example,
                tokenizer=tokenizer,
                schema_strategy=schema_strategy,
                raw_chars=raw_chars,
                encoded_chars=encoded_chars,
                char_savings=char_savings,
                char_savings_pct=char_savings_pct,
                raw_tokens=stats.raw_tokens,
                encoded_tokens=stats.tokstruct_tokens,
                token_savings=token_savings,
                token_savings_pct=_pct(token_savings, stats.raw_tokens),
                compression_ratio=_ratio(stats.tokstruct_tokens, stats.raw_tokens),
                schema_keys=schema_key_count,
                repeated_keys=repeated_count,
            )
        )
    return rows


def benchmark_files(
    files: Iterable[Path],
    tokenizers: Iterable[str],
    *,
    schema_strategy: str = "frequency",
) -> list[BenchmarkMetricRow]:
    """Compute benchmark rows for multiple JSON files."""
    rows: list[BenchmarkMetricRow] = []
    for path in files:
        raw_json = path.read_text(encoding="utf-8")
        rows.extend(
            benchmark_payload(
                raw_json,
                tokenizers,
                example=path.name,
                schema_strategy=schema_strategy,
            )
        )
    return rows


def summarize_by_tokenizer(rows: Iterable[BenchmarkMetricRow]) -> list[TokenizerSummaryRow]:
    """Aggregate benchmark metrics per tokenizer backend."""
    grouped: dict[str, list[BenchmarkMetricRow]] = {}
    for row in rows:
        grouped.setdefault(row.tokenizer, []).append(row)

    summary_rows: list[TokenizerSummaryRow] = []
    for tokenizer, group in grouped.items():
        token_savings = [float(item.token_savings) for item in group]
        token_savings_pct = [item.token_savings_pct for item in group]
        compression_ratio = [item.compression_ratio for item in group]
        char_savings = [float(item.char_savings) for item in group]
        char_savings_pct = [item.char_savings_pct for item in group]

        summary_rows.append(
            TokenizerSummaryRow(
                tokenizer=tokenizer,
                samples=len(group),
                mean_token_savings=mean(token_savings),
                mean_token_savings_pct=mean(token_savings_pct),
                median_token_savings_pct=median(token_savings_pct),
                min_token_savings_pct=min(token_savings_pct),
                max_token_savings_pct=max(token_savings_pct),
                mean_compression_ratio=mean(compression_ratio),
                mean_char_savings=mean(char_savings),
                mean_char_savings_pct=mean(char_savings_pct),
            )
        )

    return summary_rows


def _pct(delta: int, base: int) -> float:
    if base == 0:
        return 0.0
    return (float(delta) / float(base)) * 100.0


def _ratio(part: int, whole: int) -> float:
    if whole == 0:
        return 0.0
    return float(part) / float(whole)
