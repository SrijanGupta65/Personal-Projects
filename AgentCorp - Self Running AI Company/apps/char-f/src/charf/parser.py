# charf/parser.py
"""
Command‑line argument parsing for :mod:`charf`.

The :func:`parse_args` function is a thin wrapper around :class:`argparse.ArgumentParser`
that parses the arguments expected by the CLI:

```
usage: charf [-h] [-v] file
```

* ``file`` – path to the text file to analyze.  This is a required positional
  argument.

* ``-v`` / ``--verbose`` – optional flag that enables diagnostic output
  in :mod:`charf.main`.  The flag is not used directly by the core
  logic; it simply populates the ``verbose`` attribute of the
  namespace returned by :func:`parse_args`.  The :mod:`charf.main` module
  optionally checks this flag to reduce the amount of debugging output.

The function accepts an optional ``argv`` list; if ``None`` the arguments
are taken from :data:`sys.argv[1:]`.  Returning a
``argparse.Namespace`` keeps the API simple and familiar for callers
and for unit tests.

"""

from __future__ import annotations

import argparse
import sys
from typing import Iterable, List


def _create_parser() -> argparse.ArgumentParser:
    """Create and configure the argument parser."""
    parser = argparse.ArgumentParser(
        prog="charf",
        description="Report the frequency of each character in a text file.",
        add_help=True,
    )
    parser.add_argument(
        "file",
        metavar="file",
        type=str,
        help="Path to the text file to analyze",
    )
    parser.add_argument(
        "-v",
        "--verbose",
        action="store_true",
        help="Enable verbose mode (print diagnostic messages)",
    )
    return parser


def parse_args(argv: List[str] | None = None) -> argparse.Namespace:
    """
    Parse command‑line arguments for the ``charf`` tool.

    Parameters
    ----------
    argv
        Optional list of argument strings (excluding the program name).
        If ``None`` (the default), :data:`sys.argv[1:]` is used.

    Returns
    -------
    argparse.Namespace
        Namespace containing at least the ``file`` and ``verbose`` attributes.

    Raises
    ------
    SystemExit
        If parsing fails (e.g., missing required positional argument).
    """
    if argv is None:
        argv = sys.argv[1:]

    # Ensure argv is a list of strings; argparse accepts any iterable
    if isinstance(argv, Iterable) and not isinstance(argv, (list, tuple)):
        argv = list(argv)
    else:
        argv = list(argv)

    parser = _create_parser()
    return parser.parse_args(argv)
