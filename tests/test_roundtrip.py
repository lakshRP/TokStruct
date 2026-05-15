import pytest

from tokstruct.decoder import DecodeError, decode_to_json_value
from tokstruct.encoder import encode_json


def _roundtrip(value: object) -> object:
    encoded = encode_json(value)  # type: ignore[arg-type]
    return decode_to_json_value(encoded)


def test_roundtrip_nested_object() -> None:
    payload = {
        "user": {"id": 42, "name": "Ada", "meta": {"role": "admin", "active": True}},
        "scores": [10, 12, None],
        "tags": ["alpha", "beta"],
    }
    assert _roundtrip(payload) == payload


def test_roundtrip_deep_nesting() -> None:
    value: object = {"leaf": "done"}
    for depth in range(60):
        value = {f"k{depth}": [value, depth, None, True, False]}
    assert _roundtrip(value) == value


def test_roundtrip_escaping_edge_cases() -> None:
    payload = {
        "message": "Hello\nWorld\t'quoted'\\path\r",
        "control": "\u0001\u0002",
        "unicode": "lambda-\u03bb snowman-\u2603",
        "items": ["", "a\nb", "tab\tend", "quote'", "slash\\"],
    }
    assert _roundtrip(payload) == payload


def test_roundtrip_arrays_objects_mixed() -> None:
    payload = [
        {"a": [1, {"b": [None, True, False, {"c": "x"}]}]},
        [],
        {"z": {}},
        [1, 2, {"nested": [3.5, "ok"]}],
    ]
    assert _roundtrip(payload) == payload


def test_decoder_rejects_invalid_inputs() -> None:
    invalid_samples = [
        "@{a}<#0='x'",  # missing object close
        "@{a}<#1='x'>",  # key ref out of range
        "@{a,a}<#0=1>",  # duplicate header key
        "@{a}<#0='\\q'>",  # invalid escape
        "@{}true",  # invalid literal form
    ]
    for sample in invalid_samples:
        with pytest.raises(DecodeError):
            decode_to_json_value(sample)
