"""TokStruct encoder implementation for DIST compact grammar."""

from __future__ import annotations

import math
import re

from tokstruct.grammar import (
    ARRAY_CLOSE,
    ARRAY_OPEN,
    FALSE_LITERAL,
    HEADER_PREFIX,
    HEADER_SUFFIX,
    KEY_REF_PREFIX,
    KEY_VALUE_SEPARATOR,
    NULL_LITERAL,
    OBJECT_CLOSE,
    OBJECT_OPEN,
    PAIR_SEPARATOR,
    STRING_QUOTE,
    TRUE_LITERAL,
)
from tokstruct.schema import build_key_dictionary
from tokstruct.types import EncodingResult, JSONValue

_BARE_KEY_PATTERN = re.compile(r"[A-Za-z_][A-Za-z0-9_-]*\Z")


class TokStructEncoder:
    """Encode JSON-like Python values into a TokStruct DIST string."""

    def __init__(self, schema_strategy: str = "frequency") -> None:
        self.schema_strategy = schema_strategy

    def encode(self, value: JSONValue) -> EncodingResult:
        """
        Encode a JSON-like value into TokStruct.

        The output always includes a key dictionary header (`@{...}`), followed
        by an encoded value payload.
        """
        schema = build_key_dictionary(value, strategy=self.schema_strategy)
        key_to_index = {key: idx for idx, key in enumerate(schema.keys)}
        header = _encode_header(schema.keys)
        payload = self._encode_value(value, key_to_index)
        encoded = f"{header}{payload}"
        return EncodingResult(encoded=encoded, key_dictionary=schema.keys.copy())

    def _encode_value(self, value: JSONValue, key_to_index: dict[str, int]) -> str:
        if value is None:
            return NULL_LITERAL
        if isinstance(value, bool):
            return TRUE_LITERAL if value else FALSE_LITERAL
        if isinstance(value, str):
            return _encode_string(value)
        if isinstance(value, int):
            return str(value)
        if isinstance(value, float):
            if not math.isfinite(value):
                raise ValueError("JSON numbers must be finite.")
            return str(value)
        if isinstance(value, list):
            return self._encode_array(value, key_to_index)
        if isinstance(value, dict):
            return self._encode_object(value, key_to_index)
        raise TypeError(f"Unsupported JSON value type: {type(value).__name__}.")

    def _encode_object(
        self, obj: dict[str, JSONValue], key_to_index: dict[str, int]
    ) -> str:
        if not obj:
            return f"{OBJECT_OPEN}{OBJECT_CLOSE}"

        sorted_members: list[tuple[int, str, JSONValue]] = []
        for key, child in obj.items():
            if not isinstance(key, str):
                raise TypeError(f"Object keys must be strings, got {type(key).__name__}.")
            if key not in key_to_index:
                raise KeyError(f"Key {key!r} missing from dictionary header.")
            sorted_members.append((key_to_index[key], key, child))

        sorted_members.sort(key=lambda item: item[0])

        encoded_members = [
            f"{KEY_REF_PREFIX}{idx}{KEY_VALUE_SEPARATOR}{self._encode_value(child, key_to_index)}"
            for idx, _, child in sorted_members
        ]
        return f"{OBJECT_OPEN}{PAIR_SEPARATOR.join(encoded_members)}{OBJECT_CLOSE}"

    def _encode_array(self, items: list[JSONValue], key_to_index: dict[str, int]) -> str:
        if not items:
            return f"{ARRAY_OPEN}{ARRAY_CLOSE}"
        encoded_items = [self._encode_value(item, key_to_index) for item in items]
        return f"{ARRAY_OPEN}{PAIR_SEPARATOR.join(encoded_items)}{ARRAY_CLOSE}"


def encode_json(value: JSONValue, schema_strategy: str = "frequency") -> str:
    """Convenience API returning only the encoded TokStruct string."""
    return TokStructEncoder(schema_strategy=schema_strategy).encode(value).encoded


def _encode_header(keys: list[str]) -> str:
    entries = [_encode_key_entry(key) for key in keys]
    return f"{HEADER_PREFIX}{','.join(entries)}{HEADER_SUFFIX}"


def _encode_key_entry(key: str) -> str:
    if _BARE_KEY_PATTERN.fullmatch(key):
        return key
    return _encode_string(key)


def _encode_string(value: str) -> str:
    escaped: list[str] = []
    for char in value:
        if char == "\\":
            escaped.append("\\\\")
        elif char == STRING_QUOTE:
            escaped.append(f"\\{STRING_QUOTE}")
        elif char == "\n":
            escaped.append("\\n")
        elif char == "\r":
            escaped.append("\\r")
        elif char == "\t":
            escaped.append("\\t")
        elif ord(char) < 0x20:
            escaped.append(f"\\u{ord(char):04x}")
        else:
            escaped.append(char)
    return f"{STRING_QUOTE}{''.join(escaped)}{STRING_QUOTE}"
