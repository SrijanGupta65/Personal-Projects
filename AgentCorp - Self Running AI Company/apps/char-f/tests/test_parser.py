# tests/test_parser.py
"""Unit tests for :mod:`charf.parser`."""

import argparse
import sys

import pytest

from charf.parser import parse_args


def test_file_argument_parsed_properly() -> None:
    """The positional ``file`` argument is captured correctly."""
    args = parse_args(["sample.txt"])
    assert isinstance(args, argparse.Namespace)
    assert args.file == "sample.txt"
    assert args.verbose is False


def test_verbose_flag_short_and_long() -> None:
    """The ``-v``/``--verbose`` flag works in both forms."""
    # short flag
    args_short = parse_args(["sample.txt", "-v"])
    assert args_short.verbose is True
    assert args_short.file == "sample.txt"

    # long flag
    args_long = parse_args(["sample.txt", "--verbose"])
    assert args_long.verbose is True
    assert args_long.file == "sample.txt"


def test_missing_file_raises_system_exit() -> None:
    """Calling ``parse_args`` without a required positional argument
    exits with status code 2 (the default of ``ArgumentParser``)."""
    with pytest.raises(SystemExit) as excinfo:
        parse_args([])
    # ``ArgumentParser`` uses ``exit(2)`` for argument parsing errors
    assert excinfo.value.code == 2


def test_parse_args_accepts_any_iterable_sequence() -> None:
    """The function accepts a tuple or other iterable just like a list."""
    # tuple
    args_tuple = parse_args(("sample.txt", "-v"))
    assert args_tuple.file == "sample.txt"
    assert args_tuple.verbose is True

    # generator
    args_generator = parse_args((s for s in ("sample.txt", "--verbose")))
    assert args_generator.file == "sample.txt"
    assert args_generator.verbose is True


def test_parse_args_produces_expected_namespace() -> None:
    """The returned namespace contains only the defined attributes."""
    args = parse_args(["sample.txt", "-v"])
    # No unexpected attributes
    assert set(vars(args).keys()) == {"file", "verbose"}
