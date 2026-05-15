# Python API

## High-Level Functions

### `tokstruct.encoder.encode_json`

```python
from tokstruct.encoder import encode_json

text = encode_json({"a": 1, "b": [True, None]})
```

Args:

- `value`: JSON-like Python value.
- `schema_strategy`: `"frequency"` (default) or `"insertion"`.

Returns:

- TokStruct string.

### `tokstruct.decoder.decode_to_json_value`

```python
from tokstruct.decoder import decode_to_json_value

value = decode_to_json_value("@{a}<#0=1>")
```

Returns:

- Decoded JSON-like Python value.

Raises:

- `DecodeError` for invalid TokStruct input.

## Class APIs

### `TokStructEncoder`

```python
from tokstruct.encoder import TokStructEncoder

encoder = TokStructEncoder(schema_strategy="frequency")
result = encoder.encode({"a": 1})
print(result.encoded)
print(result.key_dictionary)
```

### `TokStructDecoder`

```python
from tokstruct.decoder import TokStructDecoder

decoder = TokStructDecoder()
value = decoder.decode("@{a}<#0=1>")
```

## Stats API

```python
from tokstruct.stats import compare_with_tokenizers

results = compare_with_tokenizers(raw_json, encoded_text, ["rough", "char"])
```

Each result includes:

- `raw_tokens`
- `tokstruct_tokens`
- `delta` (savings)
