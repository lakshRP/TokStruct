"""TokStruct decoder implementation for DIST compact grammar."""

from __future__ import annotations

import math
import re
from dataclasses import dataclass

from tokstruct.types import JSONValue

_NUMBER_PATTERN = re.compile(r"-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?")
_IDENT_START = re.compile(r"[A-Za-z_]")
_IDENT_CHAR = re.compile(r"[A-Za-z0-9_-]")
_HEX_PATTERN = re.compile(r"[0-9a-fA-F]{4}")


@dataclass(frozen=True)
class _Token:
    kind: str
    value: str
    position: int


class DecodeError(ValueError):
    """Raised when TokStruct input fails strict grammar validation."""


class _Tokenizer:
    """Convert TokStruct text into lexical tokens."""

    def __init__(self, text: str) -> None:
        self.text = text
        self.length = len(text)
        self.index = 0

    def tokenize(self) -> list[_Token]:
        tokens: list[_Token] = []
        while self.index < self.length:
            char = self.text[self.index]

            if char.isspace():
                self.index += 1
                continue

            if self.text.startswith("@{", self.index):
                tokens.append(_Token("HEADER_START", "@{", self.index))
                self.index += 2
                continue

            if char == "}":
                tokens.append(_Token("RBRACE", char, self.index))
                self.index += 1
                continue
            if char == "<":
                tokens.append(_Token("LANGLE", char, self.index))
                self.index += 1
                continue
            if char == ">":
                tokens.append(_Token("RANGLE", char, self.index))
                self.index += 1
                continue
            if char == "[":
                tokens.append(_Token("LBRACKET", char, self.index))
                self.index += 1
                continue
            if char == "]":
                tokens.append(_Token("RBRACKET", char, self.index))
                self.index += 1
                continue
            if char == ",":
                tokens.append(_Token("COMMA", char, self.index))
                self.index += 1
                continue
            if char == ";":
                tokens.append(_Token("SEMI", char, self.index))
                self.index += 1
                continue
            if char == "=":
                tokens.append(_Token("EQUAL", char, self.index))
                self.index += 1
                continue
            if char == "#":
                tokens.append(_Token("HASH", char, self.index))
                self.index += 1
                continue
            if char == "'":
                tokens.append(self._read_string())
                continue
            if _IDENT_START.fullmatch(char):
                tokens.append(self._read_ident())
                continue
            if char == "-" or char.isdigit():
                tokens.append(self._read_number())
                continue

            raise DecodeError(f"Unexpected character {char!r} at position {self.index}.")

        tokens.append(_Token("EOF", "", self.length))
        return tokens

    def _read_ident(self) -> _Token:
        start = self.index
        self.index += 1
        while self.index < self.length and _IDENT_CHAR.fullmatch(self.text[self.index]):
            self.index += 1
        return _Token("IDENT", self.text[start : self.index], start)

    def _read_number(self) -> _Token:
        start = self.index
        match = _NUMBER_PATTERN.match(self.text, self.index)
        if match is None:
            raise DecodeError(f"Malformed number at position {start}.")

        lexeme = match.group(0)
        self.index = match.end()
        return _Token("NUMBER", lexeme, start)

    def _read_string(self) -> _Token:
        start = self.index
        self.index += 1  # opening quote
        chars: list[str] = []

        while self.index < self.length:
            char = self.text[self.index]

            if char == "'":
                self.index += 1
                return _Token("STRING", "".join(chars), start)

            if char == "\\":
                if self.index + 1 >= self.length:
                    raise DecodeError(f"Incomplete escape at position {self.index}.")
                escape_char = self.text[self.index + 1]
                if escape_char == "\\":
                    chars.append("\\")
                    self.index += 2
                    continue
                if escape_char == "'":
                    chars.append("'")
                    self.index += 2
                    continue
                if escape_char == "n":
                    chars.append("\n")
                    self.index += 2
                    continue
                if escape_char == "r":
                    chars.append("\r")
                    self.index += 2
                    continue
                if escape_char == "t":
                    chars.append("\t")
                    self.index += 2
                    continue
                if escape_char == "u":
                    hex_start = self.index + 2
                    hex_end = hex_start + 4
                    if hex_end > self.length:
                        raise DecodeError(f"Incomplete unicode escape at position {self.index}.")
                    hex_value = self.text[hex_start:hex_end]
                    if not _HEX_PATTERN.fullmatch(hex_value):
                        raise DecodeError(
                            f"Invalid unicode escape \\u{hex_value!s} at position {self.index}."
                        )
                    chars.append(chr(int(hex_value, 16)))
                    self.index = hex_end
                    continue
                raise DecodeError(f"Invalid escape sequence \\{escape_char} at position {self.index}.")

            if ord(char) < 0x20:
                raise DecodeError(
                    f"Unescaped control character in string at position {self.index}."
                )

            chars.append(char)
            self.index += 1

        raise DecodeError(f"Unterminated string starting at position {start}.")


class _Parser:
    """Recursive-descent parser over TokStruct tokens."""

    def __init__(self, tokens: list[_Token]) -> None:
        self.tokens = tokens
        self.index = 0

    def parse_document(self) -> JSONValue:
        keys = self._parse_header()
        value = self._parse_value(keys)
        self._expect("EOF")
        return value

    def _current(self) -> _Token:
        return self.tokens[self.index]

    def _advance(self) -> _Token:
        token = self.tokens[self.index]
        self.index += 1
        return token

    def _match(self, kind: str) -> bool:
        if self._current().kind == kind:
            self.index += 1
            return True
        return False

    def _expect(self, kind: str) -> _Token:
        token = self._current()
        if token.kind != kind:
            raise DecodeError(
                f"Expected token {kind}, got {token.kind} at position {token.position}."
            )
        self.index += 1
        return token

    def _parse_header(self) -> list[str]:
        self._expect("HEADER_START")
        keys: list[str] = []
        seen: set[str] = set()

        if self._match("RBRACE"):
            return keys

        while True:
            token = self._current()
            if token.kind not in {"IDENT", "STRING"}:
                raise DecodeError(
                    f"Expected key entry, got {token.kind} at position {token.position}."
                )
            key = token.value
            self._advance()
            if key in seen:
                raise DecodeError(f"Duplicate header key {key!r} at position {token.position}.")
            seen.add(key)
            keys.append(key)

            if self._match("COMMA"):
                continue

            self._expect("RBRACE")
            return keys

    def _parse_value(self, keys: list[str]) -> JSONValue:
        token = self._current()
        if token.kind == "LANGLE":
            return self._parse_object(keys)
        if token.kind == "LBRACKET":
            return self._parse_array(keys)
        if token.kind == "STRING":
            self._advance()
            return token.value
        if token.kind == "NUMBER":
            self._advance()
            return _decode_number(token.value)
        if token.kind == "IDENT":
            self._advance()
            if token.value == "t":
                return True
            if token.value == "f":
                return False
            if token.value == "n":
                return None
            raise DecodeError(
                f"Invalid literal {token.value!r} at position {token.position}."
            )

        raise DecodeError(f"Unexpected token {token.kind} at position {token.position}.")

    def _parse_object(self, keys: list[str]) -> dict[str, JSONValue]:
        self._expect("LANGLE")
        obj: dict[str, JSONValue] = {}

        if self._match("RANGLE"):
            return obj

        while True:
            self._expect("HASH")
            idx_token = self._expect("NUMBER")
            if not idx_token.value.isdigit():
                raise DecodeError(
                    f"Object key reference must be unsigned integer at position {idx_token.position}."
                )

            key_index = int(idx_token.value)
            if key_index >= len(keys):
                raise DecodeError(
                    f"Key reference #{key_index} out of range at position {idx_token.position}."
                )
            key = keys[key_index]
            if key in obj:
                raise DecodeError(
                    f"Duplicate object key reference for {key!r} at position {idx_token.position}."
                )

            self._expect("EQUAL")
            obj[key] = self._parse_value(keys)

            if self._match("SEMI"):
                continue

            self._expect("RANGLE")
            return obj

    def _parse_array(self, keys: list[str]) -> list[JSONValue]:
        self._expect("LBRACKET")
        items: list[JSONValue] = []

        if self._match("RBRACKET"):
            return items

        while True:
            items.append(self._parse_value(keys))
            if self._match("SEMI"):
                continue

            self._expect("RBRACKET")
            return items


def _decode_number(lexeme: str) -> int | float:
    if "." in lexeme or "e" in lexeme or "E" in lexeme:
        number = float(lexeme)
        if not math.isfinite(number):
            raise DecodeError(f"Decoded non-finite float {lexeme!r}.")
        return number
    return int(lexeme)


class TokStructDecoder:
    """Decode TokStruct DIST strings into JSON-like Python values."""

    def decode(self, text: str) -> JSONValue:
        tokens = _Tokenizer(text).tokenize()
        return _Parser(tokens).parse_document()


def decode_to_json_value(text: str) -> JSONValue:
    """Convenience API returning a JSON-like Python value."""
    return TokStructDecoder().decode(text)
