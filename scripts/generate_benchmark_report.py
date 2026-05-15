"""Generate multi-metric tokenizer benchmark reports and Matplotlib charts."""

from __future__ import annotations

import argparse
import csv
import math
import sys
from dataclasses import asdict, fields
from glob import glob
from pathlib import Path
from typing import Iterable

# Ensure local package imports work when this script is run from repo root.
REPO_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = REPO_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from tokstruct.benchmarking import (
    BenchmarkMetricRow,
    TokenizerSummaryRow,
    benchmark_files,
    summarize_by_tokenizer,
)


def main() -> int:
    parser = _build_parser()
    args = parser.parse_args()

    paths = _resolve_input_paths(args.inputs)
    if not paths:
        raise SystemExit("No JSON inputs found. Provide files, directories, or glob patterns.")

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    rows = benchmark_files(
        paths,
        args.tokenizers,
        schema_strategy=args.schema_strategy,
    )
    if not rows:
        raise SystemExit("No benchmark rows were generated.")

    summary = summarize_by_tokenizer(rows)

    per_file_path = out_dir / "per_file_metrics.csv"
    summary_path = out_dir / "tokenizer_summary.csv"
    _write_csv(per_file_path, rows, BenchmarkMetricRow)
    _write_csv(summary_path, summary, TokenizerSummaryRow)

    _plot_mean_token_savings(summary, out_dir / "mean_token_savings_pct.svg")
    _plot_compression_ratio(summary, out_dir / "mean_compression_ratio.svg")
    _plot_token_savings_heatmap(rows, out_dir / "token_savings_heatmap.svg")

    print(f"inputs={len(paths)}")
    print(f"rows={len(rows)}")
    print(f"schema_strategy={args.schema_strategy}")
    print(f"tokenizers={','.join(args.tokenizers)}")
    print(f"per_file_metrics={per_file_path}")
    print(f"tokenizer_summary={summary_path}")
    print(f"chart_mean_token_savings={out_dir / 'mean_token_savings_pct.svg'}")
    print(f"chart_compression_ratio={out_dir / 'mean_compression_ratio.svg'}")
    print(f"chart_heatmap={out_dir / 'token_savings_heatmap.svg'}")
    return 0


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Generate TokStruct benchmark metrics and tokenizer comparison charts."
    )
    parser.add_argument(
        "inputs",
        nargs="*",
        default=["examples/*.json"],
        help="JSON files, directories, or glob patterns (default: examples/*.json).",
    )
    parser.add_argument(
        "--tokenizers",
        nargs="+",
        default=["rough", "char", "wordpiece"],
        help="Tokenizer backends to compare.",
    )
    parser.add_argument(
        "--schema-strategy",
        choices=("insertion", "frequency"),
        default="frequency",
        help="Schema strategy used for encoding during benchmarking.",
    )
    parser.add_argument(
        "--out-dir",
        default="docs/assets/benchmarks",
        help="Output directory for CSV files and charts.",
    )
    return parser


def _resolve_input_paths(inputs: list[str]) -> list[Path]:
    resolved: list[Path] = []
    seen: set[Path] = set()

    for item in inputs:
        paths = _expand_input_item(item)
        for path in paths:
            if path.suffix.lower() != ".json":
                continue
            canonical = path.resolve()
            if canonical in seen:
                continue
            seen.add(canonical)
            resolved.append(path)

    return sorted(resolved)


def _expand_input_item(item: str) -> list[Path]:
    has_glob = any(ch in item for ch in "*?[]")
    if has_glob:
        return [Path(p) for p in sorted(glob(item, recursive=True))]

    path = Path(item)
    if path.is_dir():
        return sorted(path.rglob("*.json"))
    if path.is_file():
        return [path]
    return []


def _write_csv(path: Path, rows: list[object], row_type: type[object]) -> None:
    names = [f.name for f in fields(row_type)]
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=names)
        writer.writeheader()
        for row in rows:
            writer.writerow(asdict(row))


def _plot_mean_token_savings(summary: list[TokenizerSummaryRow], out_path: Path) -> None:
    labels = [item.tokenizer for item in summary]
    values = [item.mean_token_savings_pct for item in summary]
    colors = ["#16A34A" if value >= 0 else "#DC2626" for value in values]

    fig, ax = plt.subplots(figsize=(8.4, 4.8), dpi=160)
    bars = ax.bar(labels, values, color=colors, edgecolor="#0F172A", linewidth=0.7)
    ax.axhline(0, color="#334155", linewidth=1.1)
    ax.set_title("Mean Token Savings by Tokenizer")
    ax.set_ylabel("Token Savings (%)")
    ax.set_xlabel("Tokenizer")
    ax.grid(axis="y", linestyle=":", alpha=0.4)

    for bar, value in zip(bars, values):
        y_pos = value + 1.1 if value >= 0 else value - 1.8
        va = "bottom" if value >= 0 else "top"
        ax.text(bar.get_x() + (bar.get_width() / 2), y_pos, f"{value:.2f}%", ha="center", va=va)

    fig.tight_layout()
    fig.savefig(out_path, format="svg")
    plt.close(fig)


def _plot_compression_ratio(summary: list[TokenizerSummaryRow], out_path: Path) -> None:
    labels = [item.tokenizer for item in summary]
    values = [item.mean_compression_ratio for item in summary]
    colors = ["#0EA5E9" if value <= 1.0 else "#F97316" for value in values]

    fig, ax = plt.subplots(figsize=(8.4, 4.8), dpi=160)
    bars = ax.bar(labels, values, color=colors, edgecolor="#0F172A", linewidth=0.7)
    ax.axhline(1.0, color="#334155", linewidth=1.1, linestyle="--")
    ax.set_title("Mean Compression Ratio by Tokenizer")
    ax.set_ylabel("Encoded / Raw Token Ratio")
    ax.set_xlabel("Tokenizer")
    ax.grid(axis="y", linestyle=":", alpha=0.4)

    for bar, value in zip(bars, values):
        ax.text(
            bar.get_x() + (bar.get_width() / 2),
            value + 0.02,
            f"{value:.3f}",
            ha="center",
            va="bottom",
        )

    fig.tight_layout()
    fig.savefig(out_path, format="svg")
    plt.close(fig)


def _plot_token_savings_heatmap(rows: list[BenchmarkMetricRow], out_path: Path) -> None:
    tokenizers = _ordered_unique(row.tokenizer for row in rows)
    examples = _ordered_unique(row.example for row in rows)

    matrix: list[list[float]] = []
    for example in examples:
        row_map = {item.tokenizer: item for item in rows if item.example == example}
        matrix.append([row_map[tokenizer].token_savings_pct for tokenizer in tokenizers])

    finite_values = [
        value
        for row_values in matrix
        for value in row_values
        if not math.isnan(value) and not math.isinf(value)
    ]
    if finite_values:
        abs_bound = max(abs(min(finite_values)), abs(max(finite_values)))
    else:
        abs_bound = 1.0
    v_bound = max(abs_bound, 1.0)

    fig_height = max(4.8, 1.0 + len(examples) * 0.62)
    fig, ax = plt.subplots(figsize=(9.2, fig_height), dpi=160)
    im = ax.imshow(matrix, cmap="RdYlGn", vmin=-v_bound, vmax=v_bound, aspect="auto")

    ax.set_title("Token Savings % by Example and Tokenizer")
    ax.set_xlabel("Tokenizer")
    ax.set_ylabel("Example")
    ax.set_xticks(range(len(tokenizers)))
    ax.set_xticklabels(tokenizers, rotation=0)
    ax.set_yticks(range(len(examples)))
    ax.set_yticklabels(examples)

    for y_idx, row_values in enumerate(matrix):
        for x_idx, value in enumerate(row_values):
            text_color = "black" if abs(value) < (0.55 * v_bound) else "white"
            ax.text(
                x_idx,
                y_idx,
                f"{value:.1f}%",
                ha="center",
                va="center",
                color=text_color,
                fontsize=8,
            )

    cbar = fig.colorbar(im, ax=ax)
    cbar.set_label("Savings % (positive is better)")

    fig.tight_layout()
    fig.savefig(out_path, format="svg")
    plt.close(fig)


def _ordered_unique(items: Iterable[str]) -> list[str]:
    seen: set[str] = set()
    ordered: list[str] = []
    for item in items:
        value = str(item)
        if value in seen:
            continue
        seen.add(value)
        ordered.append(value)
    return ordered


if __name__ == "__main__":
    raise SystemExit(main())
