# charf/utils.py
"""
Utility helpers shared across the :mod:`charf` package.

These helpers enforce a small set of safety constraints that
the core logic depends on:

```
MAX_FILE_SIZE   – maximum file size in bytes (10 MiB by default)
validate_file_path – perform basic sanity checks on a path
```

The functions are intentionally lightweight and free of external
dependencies to keep the tool fully self‑contained.
"""

from __future__ import annotations

from pathlib import Path
from typing import Iterable

# 10 MiB size limit – see the design doc for the reasoning
MAX_FILE_SIZE: int = 10 * 1024 * 1024


class ValidationError(RuntimeError):
    """Base exception for validation failures in :mod:`charf.utils`. """


def validate_file_path(file_path: Path, max_size: int | None = None) -> None:
    """
    Perform basic validation on a file path before it is processed.

    Parameters
    ----------
    file_path : pathlib.Path
        Path to the file to be analysed.
    max_size : int, optional
        Maximum allowed file size in bytes.  If ``None`` the module
        default ``MAX_FILE_SIZE`` is used.

    Raises
    ------
    FileNotFoundError
        If the path does not exist.
    ValidationError
        If the path is not a regular file, resolves to a directory,
        or the size exceeds the allowed limit.
    OSError
        If the file system cannot be inspected (e.g. permission error).
    """
    if max_size is None:
        max_size = MAX_FILE_SIZE

    # Resolve the path to catch symlinks (and raise on too many)
    try:
        # ``strict=True`` enforces that the target exists.
        resolved = file_path.resolve(strict=True)
    except FileNotFoundError as exc:
        raise FileNotFoundError(f"File not found: {file_path}") from exc
    except OSError as exc:
        raise OSError(f"Unable to resolve path '{file_path}': {exc}") from exc

    # ``Path.is_file`` is true for regular files and symlinks to regular
    # files; if a symlink pointed to a non‑file, ``resolve`` would have
    # failed earlier.
    if not resolved.is_file():
        raise ValidationError(f"Path is not a regular file: {file_path}")

    # Check the file size early to avoid reading large files
    try:
        size = resolved.stat().st_size
    except OSError as exc:
        raise OSError(f"Cannot stat file '{file_path}': {exc}") from exc

    if size > max_size:
        raise ValidationError(
            f"File size {size} bytes exceeds limit of {max_size} bytes."
        )

    # No exception means the path is valid
    return None
