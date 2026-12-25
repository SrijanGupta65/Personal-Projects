# charf/printer.py
"""
Pretty‑printing of sorted character‑count data.

The public API consists of the :func:`print_results` function that
takes a list of ``(char, count)`` tuples – sorted as emitted by
:`charf.sorter.sort_frequencies` – and prints a small ASCII table to
``stdout``.  The implementation is intentionally simple so it can be
tested deterministically in isolation.

Typical output looks like:

```
Character   Count
--------------------
t           1234
e           1178
…
```

Whitespace or non‑printing characters will appear exactly as they are
in the file; tests exercise the normal printable ASCII case.
"""

from __future__ import annotations

from typing import Iterable, List, Tuple


def _format_line(char: str, count: int, col_width: int = 12) -> str:
    """
    Return a single line of the table with the character left‑aligned and
    the count right‑aligned.

    Parameters
    ----------
    char : str
        The character to display – may be any Unicode character.
    count : int
        Frequency count of the character.
    col_width : int, optional
        Width of the character column, default is 12.  The column is left
        aligned; if the character is longer than the width it is
        truncated – this is acceptable for the test suite which only
        uses single‑code‑point characters.

    Returns
    -------
    str
        Formatted string ready for printing.
    """
    # Truncate long characters to avoid breaking the header spacing
    ch = (char[:col_width]) if len(char) > col_width else char
    return f"{ch:<{col_width}}{count}"


def print_results(sorted_list: List[Tuple[str, int]]) -> None:
    """
    Pretty‑print a list of ``(character, count)`` tuples to ``stdout``.

    The table always contains a header and a separator line.  Each row
    displays the character (left‑aligned) followed by its count.
    Large values are printed as normal decimal integers.

    Parameters
    ----------
    sorted_list : list[tuple[str, int]]
        Sequence produced by :func:`charf.sorter.sort_frequencies`.

    Returns
    -------
    None
    """
    # Header
    header_char = "Character"
    header_count = "Count"
    col_width = 12
    print(f"{header_char:<{col_width}}{header_count}")
    print("-" * (col_width + len(header_count)))

    # Body
    for char, count in sorted_list:
        print(_format_line(char, count, col_width))
