"""Token-usage comparison utilities for TokStruct."""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Callable

from tokstruct.types import StatsResult, TokenCounter


def rough_token_count(text: str) -> int:
    """
    Approximate token count using a rough character heuristic.

    This is intentionally simple and dependency-free.
    """
    return max(1, len(text) // 4)


def char_token_count(text: str) -> int:
    """Count characters as token units."""
    return len(text)


def wordpiece_token_count(text: str) -> int:
    """
    Lightweight regex tokenization approximation.

    Splits into words, numbers, and punctuation groups.
    """
    if not text:
        return 0
    parts = re.findall(r"[A-Za-z_]+|\d+|[^\sA-Za-z_\d]", text)
    return len(parts)


@dataclass(frozen=True)
class _CallableTokenCounter:
    count_fn: Callable[[str], int]

    def count(self, text: str) -> int:
        return int(self.count_fn(text))


def get_token_counter(name: str) -> TokenCounter:
    """
    Resolve a token counter by name.

    Supported names:
    - ``rough``: char/4 heuristic.
    - ``char``: one token per character.
    - ``wordpiece``: regex-based approximation.
    - ``tiktoken`` or ``tiktoken:<encoding>``: optional real tokenizer backend.
    """
    normalized = name.strip().lower()
    if normalized == "rough":
        return _CallableTokenCounter(rough_token_count)
    if normalized == "char":
        return _CallableTokenCounter(char_token_count)
    if normalized == "wordpiece":
        return _CallableTokenCounter(wordpiece_token_count)
    if normalized == "tiktoken" or normalized.startswith("tiktoken:"):
        encoding_name = "cl100k_base"
        if ":" in normalized:
            _, encoding_name = normalized.split(":", 1)
            if not encoding_name:
                raise ValueError("Tokenizer name 'tiktoken:' must include an encoding.")
        return _build_tiktoken_counter(encoding_name)

    raise ValueError(
        f"Unknown tokenizer {name!r}. Supported: rough, char, wordpiece, "
        "tiktoken, tiktoken:<encoding>."
    )


def available_tokenizers() -> tuple[str, ...]:
    """Return supported tokenizer name patterns."""
    return ("rough", "char", "wordpiece", "tiktoken", "tiktoken:<encoding>")


def compare_token_usage(
    raw_json: str, tokstruct_text: str, counter: TokenCounter | None = None
) -> StatsResult:
    """
    Compare token usage between raw JSON and TokStruct text.
    """
    token_counter = counter or _CallableTokenCounter(rough_token_count)
    raw_tokens = int(token_counter.count(raw_json))
    tokstruct_tokens = int(token_counter.count(tokstruct_text))
    return StatsResult(raw_tokens=raw_tokens, tokstruct_tokens=tokstruct_tokens)


def compare_with_tokenizers(
    raw_json: str, tokstruct_text: str, tokenizers: list[str]
) -> dict[str, StatsResult]:
    """
    Compare token usage across multiple tokenizer backends.

    Returns:
        Mapping from tokenizer name to ``StatsResult``.
    """
    results: dict[str, StatsResult] = {}
    for name in tokenizers:
        counter = get_token_counter(name)
        results[name] = compare_token_usage(raw_json, tokstruct_text, counter=counter)
    return results


def _build_tiktoken_counter(encoding_name: str) -> TokenCounter:
    try:
        import tiktoken
    except ImportError as exc:
        raise RuntimeError(
            "Tokenizer backend 'tiktoken' is unavailable. Install it with: pip install tiktoken"
        ) from exc

    try:
        encoding = tiktoken.get_encoding(encoding_name)
    except Exception as exc:  # pragma: no cover - defensive external-lib handling
        raise ValueError(f"Unknown tiktoken encoding: {encoding_name!r}.") from exc

    return _CallableTokenCounter(lambda text: len(encoding.encode(text)))
