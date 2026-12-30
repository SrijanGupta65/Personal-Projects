# charf/frequency_counter.py
"""Utilities for counting the frequency of each Unicode character in a string.

This module contains the :func:`compute_frequency` function that, given a
text buffer, returns a mapping of each character to the number of times it
occurs in that string.  It relies solely on the standard library and is
designed to be fully unit‑testable.

Functions
---------
compute_frequency(text: str) -> Dict[str, int]
    Build a ``dict`` mapping each character to its occurrence count.
"""

from __future__ import annotations

from collections import Counter
from typing import Dict

__all__ = ["compute_frequency"]


def compute_frequency(text: str) -> Dict[str, int]:
    """
    Count the occurrences of each Unicode character in *text*.

    Parameters
    ----------
    text : str
        The input string whose characters should be counted.

    Returns
    -------
    Dict[str, int]
        A dictionary where keys are characters (``str``) and values are
        positive integers indicating how many times the character appears
        in *text*.

    Notes
    -----
    - The function is fully deterministic: the order of keys is not
      guaranteed (Python dictionaries preserve insertion order, but the
      order is determined by the order in which ``Counter`` iterates over
      the input string).
    - ``Counter`` is used under the hood for efficiency; however, we
      return a plain ``dict`` to keep the public API simple.
    """
    # Using Counter gives us an efficient histogram of the characters.
    counter: Counter[str] = Counter(text)
    # Convert to a regular dict before returning.
    return dict(counter)
