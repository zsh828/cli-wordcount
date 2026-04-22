"""Tests for wc_tool module."""

import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

import pytest
from wc_tool import count_file


@pytest.fixture
def sample_file(tmp_path: Path) -> Path:
    """Create a small temp file with known content."""
    p = tmp_path / "sample.txt"
    p.write_text("hello world\nfoo bar baz\nabc\n")
    return p


@pytest.fixture
def empty_file(tmp_path: Path) -> Path:
    p = tmp_path / "empty.txt"
    p.write_text("")
    return p


class TestCountFile:
    def test_basic_counts(self, sample_file: Path):
        result = count_file(sample_file)
        assert result == {"lines": 3, "words": 6, "chars": 28}

    def test_empty_file(self, empty_file: Path):
        result = count_file(empty_file)
        assert result == {"lines": 0, "words": 0, "chars": 0}

    def test_no_newline_at_end(self, tmp_path: Path):
        p = tmp_path / "nonewline.txt"
        p.write_text("just one line")
        result = count_file(p)
        assert result == {"lines": 1, "words": 3, "chars": 13}

    def test_multiple_spaces_between_words(self, tmp_path: Path):
        p = tmp_path / "spaces.txt"
        p.write_text("a   b\nc d e \n\n")
        result = count_file(p)
        assert result["lines"] == 3
        assert result["words"] == 5

    def test_unicode_content(self, tmp_path: Path):
        p = tmp_path / "unicode.txt"
        p.write_text("hi hi\ncafe resume\n")
        result = count_file(p)
        assert result["lines"] == 2
        assert result["words"] == 4


class TestCLI:
    @pytest.fixture
    def script_path(self):
        return PROJECT_ROOT / "wc_tool.py"

    def _run(self, *args: str) -> subprocess.CompletedProcess:
        return subprocess.run(args, capture_output=True, text=True)

    def test_default_all_three(self, script_path: Path, sample_file: Path):
        res = self._run(sys.executable, str(script_path), "--file", str(sample_file))
        assert res.returncode == 0
        parts = res.stdout.strip().split("\t")
        assert len(parts) == 4
        assert parts[0] == "3"
        assert parts[1] == "6"
        assert parts[2] == "28"

    def test_lines_only(self, script_path: Path, sample_file: Path):
        res = self._run(sys.executable, str(script_path), "--file", str(sample_file), "--lines")
        assert res.returncode == 0
        assert "Lines: 3" in res.stdout

    def test_words_only(self, script_path: Path, sample_file: Path):
        res = self._run(sys.executable, str(script_path), "--file", str(sample_file), "--words")
        assert res.returncode == 0
        assert "Words: 6" in res.stdout

    def test_chars_only(self, script_path: Path, sample_file: Path):
        res = self._run(sys.executable, str(script_path), "--file", str(sample_file), "--chars")
        assert res.returncode == 0
        assert "Chars: 28" in res.stdout

    def test_missing_file_error(self, script_path: Path):
        res = self._run(sys.executable, str(script_path), "--file", "/tmp/no_such_file_xyz.txt")
        assert res.returncode == 1
        assert "does not exist" in res.stderr.lower()

    def test_directory_not_allowed(self, script_path: Path, tmp_path: Path):
        res = self._run(sys.executable, str(script_path), "--file", str(tmp_path))
        assert res.returncode == 1
        assert "not a regular file" in res.stderr.lower()
