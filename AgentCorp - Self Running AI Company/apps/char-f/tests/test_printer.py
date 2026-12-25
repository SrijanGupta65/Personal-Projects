# tests/test_printer.py
"""Unit tests for :mod:`charf.printer`."""

import io
import contextlib

import pytest

from charf.printer import print_results


def _capture_stdout(func, *args, **kwargs):
    """Utility that runs *func* and returns the printed stdout as a string."""
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        func(*args, **kwargs)
    return buf.getvalue()


def test_print_results_header_and_separator():
    """
    When the sorted list is empty, :func:`print_results` still prints the
    header and the separator line of the correct length.
    """
    output = _capture_stdout(print_results, sorted_list=[])
    lines = output.splitlines()

    # There should be exactly two lines: header + separator
    assert len(lines) == 2

    header_line, sep_line = lines
    # Header: "Character   Count"
    assert header_line == "Character   Count"

    # Separator: 12 + 5 dashes = 17 dashes
    assert sep_line == "-" * 17


def test_print_results_prints_sorted_data():
    """
    Verify that the table lines are correctly formatted for a typical
    sorted list, including correct alignment of character and count.
    """
    # Input data: two characters with counts 42 and 1
    sorted_list = [("x", 42), ("y", 1)]
    output = _capture_stdout(print_results, sorted_list=sorted_list)
    lines = output.splitlines()

    # Header + separator + two data lines
    assert len(lines) == 4
    assert lines[0] == "Character   Count"
    assert lines[1] == "-" * 17

    # Construct expected data lines manually
    expected_lines = [
        f"{'x':<12}42",
        f"{'y':<12}1",
    ]

    # Compare the data lines with the captured ones
    assert lines[2:] == expected_lines


def test_print_results_handles_whitespace_characters():
    """
    Whitespace and tab characters should be included verbatim in the
    table; they occupy the correct column width.
    """
    sorted_list = [(" ", 3), ("\t", 1)]
    output = _capture_stdout(print_results, sorted_list=sorted_list)
    lines = output.splitlines()

    # After the header and separator there should be two data rows
    assert len(lines) == 4
    # The first row should have a single space character left‑aligned
    # in a 12‑character column
    assert lines[2] == f"{' ':<12}3"
    # The second row should have a tab character left‑aligned
    assert lines[3] == f"{'\t':<12}1"


def test_print_results_returns_none():
    """
    The public API is a side‑effecting function; it should return ``None``.
    """
    result = print_results(sorted_list=[("a", 1)])
    assert result is None


def test_print_results_extends_long_output():
    """
    Ensure that long characters are *truncated* to the column width,
    keeping the output formatting stable.
    """
    long_char = "abcdefghijklmno"  # 15 characters > 12
    sorted_list = [(long_char, 5)]
    output = _capture_stdout(print_results, sorted_list=sorted_list)
    lines = output.splitlines()

    # The first data line should contain only the first 12 characters
    assert lines[2] == f"{long_char[:12]:<12}5"
