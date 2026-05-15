import argparse

from tokstruct.cli import build_parser


def test_cli_has_expected_subcommands() -> None:
    parser = build_parser()
    subparser_action = next(
        action for action in parser._actions if isinstance(action, argparse._SubParsersAction)
    )
    names = set(subparser_action.choices.keys())
    assert {"encode", "decode", "stats", "schema"} <= names
