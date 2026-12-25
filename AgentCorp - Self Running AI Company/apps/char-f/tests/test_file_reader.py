# tests/test_file_reader.py
"""Unit tests for :mod:`charf.file_reader` and validation helpers."""

import io
import pathlib
import sys

import pytest

from charf.file_reader import read_file
from charf.utils import (
    MAX_FILE_SIZE,
    ValidationError,
    validate_file_path,
)


def test_read_small_file(sample_file: pathlib.Path, sample_text: str) -> None:
    """`read_file` reads the entire small file and returns the text."""
    text = read_file(sample_file)
    assert isinstance(text, str)
    assert text == sample_text


def test_read_file_with_invalid_utf8(tmp_path: pathlib.Path) -> None:
    """
    `read_file` decodes with UTF‑8 and replaces invalid byte sequences
    with the Unicode replacement character.
    """
    bad_bytes = b"Hello\xffWorld"  # \xFF is invalid in UTF‑8
    bad_file = tmp_path / "bad.txt"
    bad_file.write_bytes(bad_bytes)

    text = read_file(bad_file)
    # The replacement character is U+FFFD
    assert "Hello�World" == text


def test_read_file_exceeds_size_limit(large_file: pathlib.Path) -> None:
    """`read_file` raises ``ValueError`` when the file is larger than 10 MiB."""
    with pytest.raises(ValueError) as excinfo:
        read_file(large_file)
    assert "exceeds limit" in str(excinfo.value).lower()


def test_validate_file_path_success(sample_file: pathlib.Path) -> None:
    """A regular file within the size limit passes validation."""
    # Validation should complete without error.
    validate_file_path(sample_file, MAX_FILE_SIZE)


def test_validate_file_path_nonexistent(tmp_path: pathlib.Path) -> None:
    """Attempting to validate a non‑existent path raises ``FileNotFoundError``."""
    non_existent = tmp_path / "does_not_exist.txt"
    with pytest.raises(FileNotFoundError):
        validate_file_path(non_existent, MAX_FILE_SIZE)


def test_validate_file_path_not_a_file(
    not_a_file: pathlib.Path,
) -> None:
    """Directories are not accepted as valid file paths."""
    with pytest.raises(ValidationError) as excinfo:
        validate_file_path(not_a_file, MAX_FILE_SIZE)
    assert "regular file" in str(excinfo.value).lower()


def test_validate_file_path_symlink_to_regular_file(
    symlink_to_file: pathlib.Path,
    sample_file: pathlib.Path,
) -> None:
    """A symlink pointing to a regular file passes validation."""
    # Resolve to ensure the reference is correct.
    resolve_path = symlink_to_file.resolve(strict=True)
    assert resolve_path == sample_file
    validate_file_path(symlink_to_file, MAX_FILE_SIZE)


def test_validate_file_path_exceeds_max_size(sample_file: pathlib.Path) -> None:
    """When a custom ``max_size`` is smaller than the file size, validation fails."""
    sample_file_size = sample_file.stat().st_size
    # Choose a smaller limit for the test (file is at least 1 byte)
    assert sample_file_size > 0
    with pytest.raises(ValidationError) as excinfo:
        validate_file_path(sample_file, max_size=sample_file_size - 1)
    assert "exceeds limit" in str(excinfo.value).lower()


def test_validate_file_path_integration(tmp_path: pathlib.Path) -> None:
    """
    High‑level integration test that mimics the main application flow:
    - create a regular file
    - validate it
    - read it
    - ensure the content matches the original bytes
    """
    content = b"Integration test content\n"
    test_file = tmp_path / "integration.txt"
    test_file.write_bytes(content)

    # Validation should pass
    validate_file_path(test_file, MAX_FILE_SIZE)

    # File reading should work and decode to UTF-8
    text = read_file(test_file)
    assert text == content.decode("utf-8", errors="replace")
