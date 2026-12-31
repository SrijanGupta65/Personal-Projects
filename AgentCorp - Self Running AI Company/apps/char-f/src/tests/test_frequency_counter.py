# tests/test_frequency_counter.py
"""Unit tests for :mod:`charf.frequency_counter`."""

import pytest

from charf.frequency_counter import compute_frequency


def test_compute_frequency_basic() -> None:
    """Basic counting of ASCII characters."""
    input_text = "aabbc"
    expected = {"a": 2, "b": 2, "c": 1}
    result = compute_frequency(input_text)
    assert result == expected
    assert isinstance(result, dict)


def test_compute_frequency_unicode() -> None:
    """Counts should respect Unicode code points unchanged."""
    # 𝔞 (mathematical Fraktur small a) is a single Unicode code point
    input_text = "𝔞𝔞𝔞 b"
    expected = {"𝔞": 3, " ": 1, "b": 1}
    result = compute_frequency(input_text)
    assert result == expected


def test_compute_frequency_empty() -> None:
    """Counting an empty string yields an empty dictionary."""
    result = compute_frequency("")
    assert result == {}


def test_compute_frequency_whitespace_and_newline() -> None:
    """Whitespace and newline characters are counted separately."""
    # two newlines, three spaces, one tab
    input_text = "\n \t  \n"
    expected = {"\n": 2, " ": 3, "\t": 1}
    result = compute_frequency(input_text)
    assert result == expected


def test_compute_frequency_returns_dict_type() -> None:
    """The public API returns a plain ``dict`` object."""
    result = compute_frequency("abc")
    assert isinstance(result, dict)


def test_compute_frequency_no_mutation_of_input() -> None:
    """
    The function should not modify the input string; it only reads from it.
    """
    original = "aaabbb"
    compute_frequency(original)
    # The original string should remain unchanged
    assert original == "aaabbb"


def test_compute_frequency_order_is_irrelevant() -> None:
    """
    The order of keys in the returned dictionary is not guaranteed,
    but all expected keys and values must be present.
    """
    input_text = "xxxyyyzzz"
    result = compute_frequency(input_text)
    assert set(result.items()) == {("x", 3), ("y", 3), ("z", 3)}
