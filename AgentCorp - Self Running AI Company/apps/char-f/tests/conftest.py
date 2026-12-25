# tests/conftest.py
"""
Pytest fixtures shared across the CharF test suite.
"""

import pathlib
import pytest
from charf.utils import MAX_FILE_SIZE

# --------------------------------------------------------------------------- #
# File/content fixtures
# --------------------------------------------------------------------------- #
@pytest.fixture
def sample_text() -> str:
    """A short string used by tests that need predictable text."""
    return "Hello, world!\n" "This is a test file.\n"


@pytest.fixture
def sample_file(tmp_path: pathlib.Path, sample_text: str) -> pathlib.Path:
    """Writes `sample_text` to a temporary file and returns its Path."""
    file_path = tmp_path / "sample.txt"
    file_path.write_text(sample_text, encoding="utf-8")
    return file_path


@pytest.fixture
def large_file(tmp_path: pathlib.Path) -> pathlib.Path:
    """
    Creates a temporary file that is just over the allowed 10 MiB limit.
    Tests that verify the file‑size guard can import this fixture.
    """
    size_bytes = MAX_FILE_SIZE + 1
    file_path = tmp_path / "large.txt"
    file_path.write_bytes(b"A" * size_bytes)
    return file_path


# --------------------------------------------------------------------------- #
# Path validation fixtures
# --------------------------------------------------------------------------- #
@pytest.fixture
def not_a_file(tmp_path: pathlib.Path) -> pathlib.Path:
    """Temporary directory to test path‐validation errors."""
    dir_path = tmp_path / "not_a_file"
    dir_path.mkdir()
    return dir_path


@pytest.fixture
def symlink_to_file(tmp_path: pathlib.Path, sample_file: pathlib.Path) -> pathlib.Path:
    """
    Creates a symbolic link that points to `sample_file`.  The link
    should be accepted as a regular file because it resolves to one.
    """
    link_path = tmp_path / "link_to_sample.txt"
    link_path.symlink_to(sample_file)
    return link_path
