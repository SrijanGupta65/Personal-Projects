# tests/test_sorter.py
"""Unit tests for :mod:`charf.sorter`."""

import pytest

from charf.sorter import sort_frequencies


def test_sort_frequencies_basic_order() -> None:
    """Simple case: one item should return unchanged order."""
    freq_map = {"a": 1}
    result = sort_frequencies(freq_map)
    assert result == [("a", 1)]


def test_sort_frequencies_descending_counts() -> None:
    """Verify that items are sorted by count in descending order."""
    freq_map = {"b": 5, "a": 2, "c": 3}
    result = sort_frequencies(freq_map)
    assert result == [("b", 5), ("c", 3), ("a", 2)]


def test_sort_frequencies_character_tiebreak() -> None:
    """When counts tie, characters are sorted ascending."""
    freq_map = {"b": 4, "a": 4, "c": 4}
    result = sort_frequencies(freq_map)
    # Alphabetical order of single ASCII characters
    assert result == [("a", 4), ("b", 4), ("c", 4)]


def test_sort_frequencies_empty_input() -> None:
    """An empty frequency map yields an empty list."""
    result = sort_frequencies({})
    assert result == []


def test_sort_frequencies_unicode_characters() -> None:
    """Unicode characters are handled correctly and sorted by their
    code point after the count comparison."""
    freq_map = {"𝔞": 3, "b": 3, "a": 2}
    result = sort_frequencies(freq_map)
    # Count tie between 𝔞 and b; character order in Unicode
    assert result == [("𝔞", 3), ("b", 3), ("a", 2)]


def test_sort_frequencies_returns_list_of_tuples() -> None:
    """The public API returns a list of ``(character, count)`` tuples."""
    freq_map = {"x": 1, "y": 2}
    result = sort_frequencies(freq_map)
    assert isinstance(result, list)
    assert all(isinstance(item, tuple) and len(item) == 2 for item in result)


def test_sort_frequencies_does_not_modify_input() -> None:
    """Sorting should not alter the original frequency dictionary."""
    freq_map = {"a": 1, "b": 2}
    original = freq_map.copy()
    sort_frequencies(freq_map)
    assert freq_map == original


def test_sort_frequencies_with_non_ascii_tie_break() -> None:
    """Non‑ASCII characters should also be sorted by Unicode code point."""
    freq_map = {"ß": 1, "a": 1, "Α": 1}  # ß, a, Greek Alpha
    result = sort_frequencies(freq_map)
    # Code points: 0x03B1 (Alpha), 0x00DF (ß), 0x61 (a)
    # In ascending order: Α, ß, a
    assert result == [("Α", 1), ("ß", 1), ("a", 1)]

<![CDATA[
Note: The tests rely on ``charf.sorter.sort_frequencies`` being available and adhere to the contract described in the system design. They use only the standard library and pytest for assertions.
