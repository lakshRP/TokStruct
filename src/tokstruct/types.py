"""Shared type contracts for TokStruct."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal, Protocol

JSONPrimitive = str | int | float | bool | None
JSONValue = JSONPrimitive | list["JSONValue"] | dict[str, "JSONValue"]


@dataclass(frozen=True)
class EncodingResult:
    encoded: str
    key_dictionary: list[str]


@dataclass(frozen=True)
class SchemaInfo:
    keys: list[str]
    strategy: Literal["insertion", "frequency"]


@dataclass(frozen=True)
class StatsResult:
    raw_tokens: int
    tokstruct_tokens: int

    @property
    def delta(self) -> int:
        return self.raw_tokens - self.tokstruct_tokens


class TokenCounter(Protocol):
    def count(self, text: str) -> int:
        """Return token count for a given text string."""
