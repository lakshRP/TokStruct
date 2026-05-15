import json
import shutil
import uuid
from pathlib import Path

import pytest

from tokstruct.benchmarking import (
    BenchmarkMetricRow,
    benchmark_files,
    benchmark_payload,
    summarize_by_tokenizer,
)
from tokstruct.encoder import TokStructEncoder
from tokstruct.schema import repeated_keys


def test_benchmark_payload_computes_expected_metrics() -> None:
    payload = {
        "user": {"id": 1, "name": "Ada"},
        "active": True,
        "roles": ["admin", "writer"],
    }
    raw_json = json.dumps(payload, separators=(",", ":"))
    encoded_result = TokStructEncoder(schema_strategy="frequency").encode(payload)

    rows = benchmark_payload(
        raw_json,
        ["char", "rough"],
        example="unit.json",
        schema_strategy="frequency",
    )

    assert len(rows) == 2

    row_by_tokenizer = {row.tokenizer: row for row in rows}
    char_row = row_by_tokenizer["char"]
    rough_row = row_by_tokenizer["rough"]

    expected_raw_chars = len(raw_json)
    expected_encoded_chars = len(encoded_result.encoded)
    expected_char_savings = expected_raw_chars - expected_encoded_chars
    expected_repeated = len(repeated_keys(payload))

    assert char_row.example == "unit.json"
    assert char_row.raw_chars == expected_raw_chars
    assert char_row.encoded_chars == expected_encoded_chars
    assert char_row.char_savings == expected_char_savings
    assert char_row.raw_tokens == expected_raw_chars
    assert char_row.encoded_tokens == expected_encoded_chars
    assert char_row.token_savings == expected_char_savings
    assert char_row.token_savings_pct == pytest.approx(
        (expected_char_savings / expected_raw_chars) * 100.0
    )
    assert char_row.compression_ratio == pytest.approx(expected_encoded_chars / expected_raw_chars)
    assert char_row.schema_keys == len(encoded_result.key_dictionary)
    assert char_row.repeated_keys == expected_repeated

    expected_rough_raw = max(1, expected_raw_chars // 4)
    expected_rough_encoded = max(1, expected_encoded_chars // 4)
    assert rough_row.raw_tokens == expected_rough_raw
    assert rough_row.encoded_tokens == expected_rough_encoded
    assert rough_row.token_savings == expected_rough_raw - expected_rough_encoded


def test_summarize_by_tokenizer_aggregates_metrics() -> None:
    rows = [
        BenchmarkMetricRow(
            example="a.json",
            tokenizer="rough",
            schema_strategy="frequency",
            raw_chars=100,
            encoded_chars=70,
            char_savings=30,
            char_savings_pct=30.0,
            raw_tokens=25,
            encoded_tokens=15,
            token_savings=10,
            token_savings_pct=40.0,
            compression_ratio=0.6,
            schema_keys=4,
            repeated_keys=2,
        ),
        BenchmarkMetricRow(
            example="b.json",
            tokenizer="rough",
            schema_strategy="frequency",
            raw_chars=80,
            encoded_chars=68,
            char_savings=12,
            char_savings_pct=15.0,
            raw_tokens=20,
            encoded_tokens=16,
            token_savings=4,
            token_savings_pct=20.0,
            compression_ratio=0.8,
            schema_keys=3,
            repeated_keys=1,
        ),
    ]

    summary = summarize_by_tokenizer(rows)
    assert len(summary) == 1
    rough = summary[0]
    assert rough.tokenizer == "rough"
    assert rough.samples == 2
    assert rough.mean_token_savings == pytest.approx(7.0)
    assert rough.mean_token_savings_pct == pytest.approx(30.0)
    assert rough.median_token_savings_pct == pytest.approx(30.0)
    assert rough.min_token_savings_pct == pytest.approx(20.0)
    assert rough.max_token_savings_pct == pytest.approx(40.0)
    assert rough.mean_compression_ratio == pytest.approx(0.7)
    assert rough.mean_char_savings == pytest.approx(21.0)
    assert rough.mean_char_savings_pct == pytest.approx(22.5)


def test_benchmark_files_uses_path_name_as_example() -> None:
    workdir = Path("tests") / f"_tmp_bench_{uuid.uuid4().hex}"
    workdir.mkdir(parents=True, exist_ok=False)
    try:
        sample = workdir / "sample.json"
        sample.write_text('{"a":1,"b":2}', encoding="utf-8")

        rows = benchmark_files([sample], ["char"], schema_strategy="insertion")
        assert len(rows) == 1
        assert rows[0].example == "sample.json"
        assert rows[0].schema_strategy == "insertion"
    finally:
        shutil.rmtree(workdir, ignore_errors=True)
