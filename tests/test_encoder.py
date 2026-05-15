import math

import pytest

from tokstruct.encoder import TokStructEncoder, encode_json


def test_encode_nested_objects() -> None:
    payload = {
        "user": {"id": 42, "name": "Ada"},
        "scores": [10, 12, None],
        "active": True,
    }
    expected = "@{active,id,name,scores,user}<#0=t;#3=[10;12;n];#4=<#1=42;#2='Ada'>>"
    assert encode_json(payload) == expected


def test_encode_array_mixed_types() -> None:
    payload = [1, "x", False, None, {"k": []}, [True, 2.5]]
    expected = "@{k}[1;'x';f;n;<#0=[]>;[t;2.5]]"
    assert encode_json(payload) == expected


def test_encode_edge_cases_empty_and_null_boolean() -> None:
    assert encode_json({}) == "@{}<>"
    assert encode_json([]) == "@{}[]"
    assert encode_json(None) == "@{}n"
    assert encode_json({"a": True, "b": False, "c": None}) == "@{a,b,c}<#0=t;#1=f;#2=n>"


def test_encode_mixed_scalar_types() -> None:
    payload = {"z": [0, -1, 1.25, "ok", True, False, None, {}]}
    expected = "@{z}<#0=[0;-1;1.25;'ok';t;f;n;<>]>"
    assert encode_json(payload) == expected


def test_string_escaping() -> None:
    payload = {"text": "line1\nline2\t'quote'\\slash\r"}
    expected = "@{text}<#0='line1\\nline2\\t\\'quote\\'\\\\slash\\r'>"
    assert encode_json(payload) == expected


def test_deterministic_output_independent_of_object_order() -> None:
    first = {"b": 1, "a": {"x": 2, "y": 3}}
    second = {"a": {"y": 3, "x": 2}, "b": 1}
    assert encode_json(first) == encode_json(second)


def test_non_finite_numbers_raise_error() -> None:
    encoder = TokStructEncoder()
    with pytest.raises(ValueError):
        encoder.encode({"value": math.inf})

