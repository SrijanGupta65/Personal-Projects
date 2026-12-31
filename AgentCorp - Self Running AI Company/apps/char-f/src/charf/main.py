#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""
Main entry point for the **charf** command‑line utility.

The module simply stitches together the plumbing components that live in
the :mod:`charf` package.  It is intentionally lightweight so that the
CLI can be invoked with ``python -m charf`` from a repository checkout
or with an installed package.

The typical workflow is:

1. Parse command‑line arguments.
2. Validate the path.
3. Read the file (size guard + UTF‑8 decode with ``replace``).
4. Count character frequencies.
5. Sort the frequency map.
6. Pretty‑print the table.

The function :func:`main` is written to be unit‑tested in isolation
and as a console script entry point.

The implementation deliberately uses only the standard library and
the public functions that are defined in the surrounding modules.
"""

from __future__ import annotations

import pathlib
import sys
import traceback

from charf.parser import parse_args
from charf.file_reader import read_file
from charf.frequency_counter import compute_frequency
from charf.sorter import sort_frequencies
from charf.printer import print_results
from charf.utils import MAX_FILE_SIZE, validate_file_path


def _log(msg: str) -> None:
    """
    Small helper to write diagnostics to stderr.
    The function exists so that tests can patch it if required.
    """
    print(msg, file=sys.stderr)


def main(argv: list[str] | None = None) -> None:
    """
    Orchestrates the whole pipeline.

    Parameters
    ----------
    argv:
        Optional list of command‑line arguments.  If ``None`` (the default)
        ``sys.argv[1:]`` is used, making the function usable both
        as a script and as a library entry point.

    The function exits with ``sys.exit(1)`` in case of any error so that
    the normal Python exit status conventions are obeyed.
    """
    try:
        args = parse_args(argv)

        # Resolve the path to an absolute ``Path`` object.
        file_path = pathlib.Path(args.file).resolve()

        # Full validation at once: existence, regular file, size.
        validate_file_path(file_path, MAX_FILE_SIZE)

        if args.verbose:
            _log(f"[DEBUG] Reading file: {file_path} (size: {file_path.stat().st_size} bytes)")

        text = read_file(file_path)

        if args.verbose:
            _log(f"[DEBUG] Counting {len(text)} characters")
        freq_map = compute_frequency(text)

        if args.verbose:
            _log(f"[DEBUG] Sorting {len(freq_map)} unique characters")
        sorted_list = sort_frequencies(freq_map)

        if args.verbose:
            _log(f"[DEBUG] Printing table")
        print_results(sorted_list)

    except Exception as exc:  # pragma: no cover - error reporting is trivial
        if hasattr(exc, "__traceback__") and sys.gettrace() is not None:
            # Interactive debugging or tests may want the full stack trace
            traceback.print_exc()
        else:
            _log(f"Error: {exc}")
        sys.exit(1)


if __name__ == "__main__":  # pragma: no cover
    main()
