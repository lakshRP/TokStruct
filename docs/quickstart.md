# Quickstart

## Install

```bash
pip install -e .[dev]
```

## Encode JSON -> TokStruct

```bash
python -m tokstruct encode examples/sample.json -o examples/sample.tks
```

## Decode TokStruct -> JSON

```bash
python -m tokstruct decode examples/sample.tks -o examples/sample.decoded.json
```

## Compare Token Usage

```bash
python -m tokstruct stats examples/sample.json --tokenizers rough char wordpiece
```

## Run Tests

```bash
PYTHONPATH=src python -m pytest -q
```
