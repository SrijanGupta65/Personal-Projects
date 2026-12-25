# charf/file_reader.py
"""File reading utilities for *charf*.

The :func:`read_file` function reads an entire file into memory,
verifying the file size does not exceed :data:`charf.utils.MAX_FILE_SIZE` and
decoding it as UTF‑8 with the *replace* error handler.

The function is intentionally lightweight so that it can be unit‑tested
in isolation: all parameters and return values are public.
"""

from __future__ import annotations

from pathlib import Path

from charf.utils import MAX_FILE_SIZE


__all__ = ["read_file"]


def read_file(file_path: Path) -> str:
    """
    Load *file_path* into a Unicode string.

    Parameters
    ----------
    file_path : pathlib.Path
        Path to the file to read.  It is expected to be a regular file
        that has already been validated by :func:`charf.utils.validate_file_path`.

    Returns
    -------
    str
        The file contents decoded as UTF‑8.  Any invalid byte sequence is
        replaced with the Unicode replacement character ``�``.

    Raises
    ------
    ValueError
        If the file size exceeds :data:`charf.utils.MAX_FILE_SIZE`.
    OSError
        If the file can not be opened or read.
    """
    # Quick size check – ``Path.stat`` is efficient even for large files
    size = file_path.stat().st_size
    if size > MAX_FILE_SIZE:
        msg = f"File size {size} bytes exceeds limit {MAX_FILE_SIZE} bytes."
        raise ValueError(msg)

    with file_path.open("rb") as fh:
        raw = fh.read()

    # Decode using UTF‑8 with replacement to avoid crashes on bad bytes
    return raw.decode("utf-8", errors="replace")
