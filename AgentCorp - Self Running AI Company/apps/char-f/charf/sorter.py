# charf/sorter.py
"""
Utilities for sorting the frequency map produced by :func:`charf.frequency_counter.compute_frequency`.

The :func:`sort_frequencies` function orders the items first by descending count
and then by ascending character value.  It returns a list of ``(char, count)``
tuples that can be fed directly into :func:`charf.printer.print_results`.
"""

from __future__ import annotations

from typing import Dict, List, Tuple

__all__ = ["sort_frequencies"]


def sort_frequencies(freq_map: Dict[str, int]) -> List[Tuple[str, int]]:
    """
    Sort a frequency mapping by count descending, then character ascending.

    Parameters
    ----------
    freq_map : dict[str, int]
        Mapping of characters to their occurrence counts.

    Returns
    -------
    list[tuple[str, int]]
        Sorted list of ``(character, count)`` tuples.  Items with the same
        count are ordered by the Unicode code point of the character in
        natural ascending order.

    Notes
    -----
    The function performs no input modification; it simply returns a new
    sorted list.  For an empty input the result is an empty list.
    """
    # Sorting key: (-count, character)
    # Negative count sorts descending; character sorts ascending.
    return sorted(freq_map.items(), key=lambda item: (-item[1], item[0]))
