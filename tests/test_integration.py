from tokstruct.decoder import decode_to_json_value
from tokstruct.encoder import TokStructEncoder
from tokstruct.schema import repeated_keys


def test_schema_compression_reversible_roundtrip() -> None:
    payload = {
        "items": [
            {"id": 1, "name": "A", "meta": {"id": "x", "name": "Alpha"}},
            {"id": 2, "name": "B", "meta": {"id": "y", "name": "Beta"}},
        ],
        "summary": {"id": 2, "name": "B"},
    }

    frequency_result = TokStructEncoder(schema_strategy="frequency").encode(payload)
    insertion_result = TokStructEncoder(schema_strategy="insertion").encode(payload)
    assert decode_to_json_value(frequency_result.encoded) == payload
    assert decode_to_json_value(insertion_result.encoded) == payload
    assert frequency_result.encoded.startswith("@{")
    assert "#0=" in frequency_result.encoded
    assert repeated_keys(payload) == {"id": 5, "name": 5, "meta": 2}
    assert frequency_result.key_dictionary[:3] == ["id", "name", "meta"]
