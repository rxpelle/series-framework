"""Tests for CLI commands."""

from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest
from click.testing import CliRunner

from series_framework.cli import main, compare_baselines
from series_framework.models import Baseline


@pytest.fixture
def runner():
    return CliRunner()


@pytest.fixture
def sample_chapters_dir(tmp_path):
    chapters = tmp_path / "chapters"
    chapters.mkdir()
    (chapters / "chapter_01.md").write_text("# Chapter 1\n\nSarah walked through London in 1348 CE.\n" * 20)
    (chapters / "chapter_02.md").write_text("# Chapter 2\n\nMarcus found the scroll.\n" * 20)
    return chapters


class TestInitCommand:
    def test_creates_files(self, runner, tmp_path):
        result = runner.invoke(main, [
            "init",
            "--book-number", "3",
            "--title", "The First Key",
            "--era", "Bronze Age",
            "--output-dir", str(tmp_path),
        ])
        assert result.exit_code == 0
        assert (tmp_path / "_reference" / "START_HERE.md").exists()

    def test_invalid_book_number(self, runner, tmp_path):
        result = runner.invoke(main, [
            "init",
            "--book-number", "99",
            "--title", "Test",
            "--era", "Test",
            "--output-dir", str(tmp_path),
        ])
        assert result.exit_code != 0

    def test_output_contains_book_info(self, runner, tmp_path):
        result = runner.invoke(main, [
            "init",
            "--book-number", "5",
            "--title", "Augustine Protocol",
            "--era", "Late Roman Empire",
            "--output-dir", str(tmp_path),
        ])
        assert result.exit_code == 0
        assert "Augustine Protocol" in result.output or "Book 5" in result.output


class TestBaselineCommand:
    def test_generates_baseline(self, runner, sample_chapters_dir, tmp_path):
        output = tmp_path / "BOOK_BASELINE.md"
        result = runner.invoke(main, [
            "baseline",
            "--manuscript", str(sample_chapters_dir),
            "--output", str(output),
        ])
        assert result.exit_code == 0
        assert output.exists()
        content = output.read_text()
        assert "CANONICAL BASELINE" in content

    def test_with_title(self, runner, sample_chapters_dir, tmp_path):
        output = tmp_path / "BOOK_BASELINE.md"
        result = runner.invoke(main, [
            "baseline",
            "--manuscript", str(sample_chapters_dir),
            "--output", str(output),
            "--title", "My Book",
            "--book-number", "3",
        ])
        assert result.exit_code == 0
        content = output.read_text()
        assert "My Book" in content


class TestValidateCommand:
    def test_complete_dir(self, runner, tmp_path):
        # Create minimal valid structure
        ref = tmp_path / "_reference"
        ref.mkdir()
        (ref / "START_HERE.md").write_text("# Start")
        (ref / "EDITING_WORKFLOW.md").write_text("# Work")
        (ref / "writing").mkdir()
        (ref / "writing" / "GENRE_GUIDE.md").write_text("# Guide")
        (ref / "concepts").mkdir()
        (ref / "concepts" / "SYSTEMS_THINKING.md").write_text("# Sys")
        (tmp_path / "manuscript" / "chapters").mkdir(parents=True)
        (tmp_path / "manuscript" / "chapters" / "ch01.md").write_text("# Ch1\nText")
        (tmp_path / "BOOK_BASELINE.md").write_text("# Baseline\n**Book Number**: 1\n")

        result = runner.invoke(main, ["validate", "--book-dir", str(tmp_path)])
        assert "passed" in result.output.lower()

    def test_empty_dir(self, runner, tmp_path):
        result = runner.invoke(main, ["validate", "--book-dir", str(tmp_path)])
        assert result.exit_code != 0  # Should fail with issues


class TestDiffCommand:
    def test_identical_baselines(self, runner, tmp_path):
        content = (
            "# Test - CANONICAL BASELINE\n\n"
            "**Book Number**: 1\n"
            "**Last Updated**: 2026-01-01\n"
            "**Total Word Count**: 50,000 words\n"
            "**Verification Checksum**: `abc123`\n"
        )
        (tmp_path / "a.md").write_text(content)
        (tmp_path / "b.md").write_text(content)
        result = runner.invoke(main, ["diff", str(tmp_path / "a.md"), str(tmp_path / "b.md")])
        assert result.exit_code == 0
        assert "No differences" in result.output

    def test_different_word_counts(self, runner, tmp_path):
        base = (
            "# Test - CANONICAL BASELINE\n\n"
            "**Book Number**: 1\n"
            "**Last Updated**: 2026-01-01\n"
            "**Total Word Count**: {words} words\n"
            "**Verification Checksum**: `abc123`\n"
        )
        (tmp_path / "a.md").write_text(base.format(words="50,000"))
        (tmp_path / "b.md").write_text(base.format(words="60,000"))
        result = runner.invoke(main, ["diff", str(tmp_path / "a.md"), str(tmp_path / "b.md")])
        assert result.exit_code == 0
        assert "Words" in result.output or "Modified" in result.output


class TestIndexCommand:
    def test_with_baselines(self, runner, tmp_path):
        book_dir = tmp_path / "book_1_test"
        book_dir.mkdir()
        (book_dir / "BOOK_BASELINE.md").write_text(
            "# Test Book - CANONICAL BASELINE\n\n"
            "**Book Number**: 1\n"
            "**Last Updated**: 2026-01-01\n"
            "**Total Word Count**: 50,000 words\n"
            "**Verification Checksum**: `abc123`\n"
        )
        output = tmp_path / "INDEX.md"
        result = runner.invoke(main, ["index", "--series-dir", str(tmp_path), "--output", str(output)])
        assert result.exit_code == 0
        assert output.exists()

    def test_no_baselines(self, runner, tmp_path):
        output = tmp_path / "INDEX.md"
        result = runner.invoke(main, ["index", "--series-dir", str(tmp_path), "--output", str(output)])
        assert result.exit_code == 0


class TestCompareBaselines:
    def test_same_baselines(self):
        bl = Baseline(book_title="T", book_number=1, generated_date="x",
                      total_words=1000, chapter_count=5, checksum="abc")
        diffs = compare_baselines(bl, bl)
        assert len(diffs) == 0

    def test_word_count_changed(self):
        old = Baseline(book_title="T", book_number=1, generated_date="x",
                       total_words=1000, chapter_count=5, checksum="abc")
        new = Baseline(book_title="T", book_number=1, generated_date="x",
                       total_words=2000, chapter_count=5, checksum="abc")
        diffs = compare_baselines(old, new)
        assert any(d.field == "Total Words" for d in diffs)

    def test_keys_added(self):
        old = Baseline(book_title="T", book_number=1, generated_date="x",
                       total_words=1000, chapter_count=5, checksum="abc",
                       seven_keys=[])
        new = Baseline(book_title="T", book_number=1, generated_date="x",
                       total_words=1000, chapter_count=5, checksum="abc",
                       seven_keys=["Pattern Eye"])
        diffs = compare_baselines(old, new)
        assert any("Pattern Eye" in d.field for d in diffs)

    def test_keys_removed(self):
        old = Baseline(book_title="T", book_number=1, generated_date="x",
                       total_words=1000, chapter_count=5, checksum="abc",
                       seven_keys=["Blood Cipher"])
        new = Baseline(book_title="T", book_number=1, generated_date="x",
                       total_words=1000, chapter_count=5, checksum="abc",
                       seven_keys=[])
        diffs = compare_baselines(old, new)
        assert any("Blood Cipher" in d.field for d in diffs)

    def test_characters_changed(self):
        old = Baseline(book_title="T", book_number=1, generated_date="x",
                       total_words=1000, chapter_count=5, checksum="abc",
                       major_characters=[("Sarah", 10)])
        new = Baseline(book_title="T", book_number=1, generated_date="x",
                       total_words=1000, chapter_count=5, checksum="abc",
                       major_characters=[("Marcus", 10)])
        diffs = compare_baselines(old, new)
        assert any("Sarah" in d.field for d in diffs)
        assert any("Marcus" in d.field for d in diffs)

    def test_title_changed(self):
        old = Baseline(book_title="Old Title", book_number=1, generated_date="x",
                       total_words=1000, chapter_count=5, checksum="abc")
        new = Baseline(book_title="New Title", book_number=1, generated_date="x",
                       total_words=1000, chapter_count=5, checksum="abc")
        diffs = compare_baselines(old, new)
        assert any(d.field == "Title" for d in diffs)

    def test_checksum_changed(self):
        old = Baseline(book_title="T", book_number=1, generated_date="x",
                       total_words=1000, chapter_count=5, checksum="old")
        new = Baseline(book_title="T", book_number=1, generated_date="x",
                       total_words=1000, chapter_count=5, checksum="new")
        diffs = compare_baselines(old, new)
        assert any(d.field == "Checksum" for d in diffs)
