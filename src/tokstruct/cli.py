"""Command-line interface for TokStruct."""

from __future__ import annotations

import argparse
import json
from collections.abc import Sequence
from pathlib import Path

from tokstruct.decoder import DecodeError, decode_to_json_value
from tokstruct.encoder import TokStructEncoder
from tokstruct.schema import build_key_dictionary, repeated_keys
from tokstruct.stats import compare_with_tokenizers


def _handle_encode(args: argparse.Namespace) -> int:
    source = Path(args.input)
    value = _read_json_file(source)
    result = TokStructEncoder(schema_strategy=args.schema_strategy).encode(value)
    output_path = Path(args.output) if args.output else source.with_suffix(".tks")
    output_path.write_text(result.encoded, encoding="utf-8")

    if args.stdout:
        print(result.encoded)
    else:
        print(f"Encoded -> {output_path}")
    return 0


def _handle_decode(args: argparse.Namespace) -> int:
    source = Path(args.input)
    text = source.read_text(encoding="utf-8")
    decoded = decode_to_json_value(text)
    rendered = json.dumps(decoded, ensure_ascii=False, indent=2)
    output_path = Path(args.output) if args.output else source.with_suffix(".decoded.json")
    output_path.write_text(f"{rendered}\n", encoding="utf-8")

    if args.stdout:
        print(rendered)
    else:
        print(f"Decoded -> {output_path}")
    return 0


def _handle_stats(args: argparse.Namespace) -> int:
    source = Path(args.input)
    raw_json = source.read_text(encoding="utf-8")
    value = json.loads(raw_json)
    encoded = TokStructEncoder(schema_strategy=args.schema_strategy).encode(value).encoded
    tokenizer_names = list(dict.fromkeys(args.tokenizers))
    stats_map = compare_with_tokenizers(raw_json, encoded, tokenizer_names)
    repeated = repeated_keys(value)

    print("Tokenizer Stats")
    print("name\traw\tencoded\tsavings\tsavings_pct")
    for name in tokenizer_names:
        result = stats_map[name]
        savings = result.raw_tokens - result.tokstruct_tokens
        pct = 0.0 if result.raw_tokens == 0 else (savings / result.raw_tokens) * 100.0
        print(
            f"{name}\t{result.raw_tokens}\t{result.tokstruct_tokens}\t"
            f"{savings}\t{pct:.2f}%"
        )

    schema = build_key_dictionary(value, strategy=args.schema_strategy)
    print()
    print(f"schema_strategy={schema.strategy}")
    print(f"schema_keys={len(schema.keys)}")
    print(f"repeated_keys={len(repeated)}")
    if repeated:
        preview = ", ".join(f"{key}:{count}" for key, count in sorted(repeated.items())[:10])
        print(f"repeated_key_counts={preview}")
    return 0


def _handle_schema(args: argparse.Namespace) -> int:
    source = Path(args.input)
    value = _read_json_file(source)
    schema = build_key_dictionary(value, strategy=args.strategy)
    reps = repeated_keys(value)
    print(f"strategy={schema.strategy}")
    print(f"keys={len(schema.keys)}")
    for idx, key in enumerate(schema.keys):
        print(f"#{idx}\t{key}")
    print(f"repeated_keys={len(reps)}")
    return 0


def _read_json_file(path: Path) -> object:
    return json.loads(path.read_text(encoding="utf-8"))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="tokstruct",
        description="Encode/decode JSON using the TokStruct compact grammar.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    encode = subparsers.add_parser("encode", help="Encode JSON file into TokStruct.")
    encode.add_argument("input", help="Path to input JSON file.")
    encode.add_argument(
        "-o",
        "--output",
        help="Output .tks path (default: input filename with .tks extension).",
    )
    encode.add_argument(
        "--schema-strategy",
        choices=("insertion", "frequency"),
        default="frequency",
        help="Schema key ordering strategy.",
    )
    encode.add_argument(
        "--stdout",
        action="store_true",
        help="Print encoded text to stdout in addition to writing output file.",
    )
    encode.set_defaults(handler=_handle_encode)

    decode = subparsers.add_parser("decode", help="Decode TokStruct file into JSON.")
    decode.add_argument("input", help="Path to input .tks file.")
    decode.add_argument(
        "-o",
        "--output",
        help="Output JSON path (default: input filename with .decoded.json extension).",
    )
    decode.add_argument(
        "--stdout",
        action="store_true",
        help="Print decoded JSON to stdout in addition to writing output file.",
    )
    decode.set_defaults(handler=_handle_decode)

    stats = subparsers.add_parser(
        "stats", help="Compare token usage between JSON and TokStruct."
    )
    stats.add_argument("input", help="Path to input JSON file.")
    stats.add_argument(
        "--tokenizers",
        nargs="+",
        default=["rough"],
        help="Tokenizer backends to compare (e.g. rough char wordpiece tiktoken:cl100k_base).",
    )
    stats.add_argument(
        "--schema-strategy",
        choices=("insertion", "frequency"),
        default="frequency",
        help="Schema key ordering strategy used for encoding before stats.",
    )
    stats.set_defaults(handler=_handle_stats)

    schema = subparsers.add_parser(
        "schema", help="Inspect or export key-dictionary compression plan."
    )
    schema.add_argument("input", help="Path to input JSON file.")
    schema.add_argument(
        "--strategy",
        choices=("insertion", "frequency"),
        default="frequency",
        help="Schema dictionary ordering strategy.",
    )
    schema.set_defaults(handler=_handle_schema)

    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    handler = getattr(args, "handler", None)
    if handler is None:
        parser.print_help()
        return 1

    try:
        return int(handler(args))
    except FileNotFoundError as exc:
        parser.exit(status=2, message=f"file error: {exc}\n")
    except json.JSONDecodeError as exc:
        parser.exit(status=2, message=f"json error: {exc}\n")
    except DecodeError as exc:
        parser.exit(status=2, message=f"decode error: {exc}\n")
    except ValueError as exc:
        parser.exit(status=2, message=f"value error: {exc}\n")
    except RuntimeError as exc:
        parser.exit(status=2, message=f"runtime error: {exc}\n")
