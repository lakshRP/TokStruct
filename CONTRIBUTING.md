# Contributing to TokStruct

## Development Setup

1. Fork and clone the repository.
2. Create and activate a virtual environment.
3. Install dependencies:

```bash
pip install -e .[dev]
```

## Running Tests

```bash
PYTHONPATH=src python -m pytest -q
```

## Pull Request Guidelines

1. Add or update tests for behavior changes.
2. Keep changes focused and documented.
3. Update `README.md` and docs when public behavior changes.
4. Update `CHANGELOG.md` for user-visible changes.
5. Ensure CI passes before requesting review.

## Commit Style

Use clear, imperative commit messages. Example:

- `Add schema strategy flag to CLI stats command`
- `Fix unicode escape validation in decoder tokenizer`

## Reporting Bugs

Open a GitHub issue and include:

- steps to reproduce
- expected behavior
- actual behavior
- Python version and OS details
