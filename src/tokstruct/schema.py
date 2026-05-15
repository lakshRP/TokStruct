"""Schema and key-dictionary construction for TokStruct DIST encoding."""

from __future__ import annotations

from collections import Counter

from tokstruct.grammar import SCHEMA_STRATEGIES
from tokstruct.types import JSONValue, SchemaInfo


def collect_keys(value: JSONValue) -> list[str]:
    """
    Collect unique object keys from a JSON-like value tree.

    Keys are returned in first-seen traversal order.
    """
    seen: set[str] = set()
    ordered_keys: list[str] = []

    def _visit(node: JSONValue) -> None:
        if isinstance(node, dict):
            for key, child in node.items():
                if not isinstance(key, str):
                    raise TypeError(f"Object keys must be strings, got {type(key).__name__}.")
                if key not in seen:
                    seen.add(key)
                    ordered_keys.append(key)
                _visit(child)
        elif isinstance(node, list):
            for child in node:
                _visit(child)

    _visit(value)
    return ordered_keys


def count_key_frequencies(value: JSONValue) -> dict[str, int]:
    """
    Count object-key frequency across a JSON-like value tree.

    Returns:
        Mapping from key to number of times it appears in objects.
    """
    counts: Counter[str] = Counter()

    def _count(node: JSONValue) -> None:
        if isinstance(node, dict):
            for key, child in node.items():
                if not isinstance(key, str):
                    raise TypeError(f"Object keys must be strings, got {type(key).__name__}.")
                counts[key] += 1
                _count(child)
        elif isinstance(node, list):
            for child in node:
                _count(child)

    _count(value)
    return dict(counts)


def repeated_keys(value: JSONValue) -> dict[str, int]:
    """Return only keys that occur more than once."""
    return {key: count for key, count in count_key_frequencies(value).items() if count > 1}


def build_key_dictionary(value: JSONValue, strategy: str = "frequency") -> SchemaInfo:
    """
    Build key dictionary metadata for encoder usage.

    Supported strategies:
    - ``insertion``: first-seen traversal order.
    - ``frequency``: descending key frequency, ties broken lexicographically.
    """
    if strategy not in SCHEMA_STRATEGIES:
        allowed = ", ".join(SCHEMA_STRATEGIES)
        raise ValueError(f"Unknown schema strategy: {strategy!r}. Expected one of: {allowed}.")

    if strategy == "insertion":
        return SchemaInfo(keys=collect_keys(value), strategy="insertion")

    counts = count_key_frequencies(value)
    ordered = sorted(counts.keys(), key=lambda key: (-counts[key], key))
    return SchemaInfo(keys=ordered, strategy="frequency")
