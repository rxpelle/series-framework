"""Tests for framework validation."""

import time
from pathlib import Path

import pytest

from series_framework.validator import (
    validate_baseline,
    validate_book,
    validate_manuscript,
    validate_reference_structure,
    validate_series_bibles,
)


@pytest.fixture
def complete_book_dir(tmp_path):
    """Create a complete book directory structure."""
    # Reference structure
    ref_dir = tmp_path / "_reference"
    ref_dir.mkdir()
    (ref_dir / "START_HERE.md").write_text("# Start")
    (ref_dir / "EDITING_WORKFLOW.md").write_text("# Workflow")
    writing_dir = ref_dir / "writing"
    writing_dir.mkdir()
    (writing_dir / "GENRE_GUIDE.md").write_text("# Guide")
    concepts_dir = ref_dir / "concepts"
    concepts_dir.mkdir()
    (concepts_dir / "SYSTEMS_THINKING.md").write_text("# Systems")

    # Manuscript
    chapters_dir = tmp_path / "manuscript" / "chapters"
    chapters_dir.mkdir(parents=True)
    (chapters_dir / "chapter_01.md").write_text("# Chapter 1\n\nContent here.")

    # Baseline
    (tmp_path / "BOOK_BASELINE.md").write_text(
        "# Test - CANONICAL BASELINE\n\n"
        "**Book Number**: 1\n"
        "**Last Updated**: 2026-01-01\n"
        "**Total Word Count**: 5,000 words\n"
        "**Verification Checksum**: `abc123def456`\n"
    )

    return tmp_path


class TestValidateReferenceStructure:
    def test_all_present(self, complete_book_dir):
        results = validate_reference_structure(complete_book_dir)
        assert all(r.passed for r in results)

    def test_missing_start_here(self, complete_book_dir):
        (complete_book_dir / "_reference" / "START_HERE.md").unlink()
        results = validate_reference_structure(complete_book_dir)
        failed = [r for r in results if not r.passed]
        assert len(failed) == 1
        assert "START_HERE" in failed[0].message

    def test_missing_all(self, tmp_path):
        results = validate_reference_structure(tmp_path)
        assert all(not r.passed for r in results)
        assert len(results) == 4  # 4 expected files


class TestValidateBaseline:
    def test_exists(self, complete_book_dir):
        results = validate_baseline(complete_book_dir)
        assert any(r.passed and "Found" in r.message for r in results)

    def test_missing(self, tmp_path):
        results = validate_baseline(tmp_path)
        assert any(not r.passed for r in results)
        assert any("Missing" in r.message for r in results)

    def test_freshness_fresh(self, complete_book_dir):
        # Touch baseline to make it fresh
        (complete_book_dir / "BOOK_BASELINE.md").write_text("# Fresh\n**Book Number**: 1\n")
        results = validate_baseline(complete_book_dir)
        freshness = [r for r in results if "days old" in r.message]
        assert all(r.passed for r in freshness)

    def test_chapters_newer_than_baseline(self, complete_book_dir):
        # Make baseline older than chapters
        import os
        baseline = complete_book_dir / "BOOK_BASELINE.md"
        old_time = time.time() - 100
        os.utime(baseline, (old_time, old_time))

        chapter = complete_book_dir / "manuscript" / "chapters" / "chapter_01.md"
        chapter.write_text("# Updated chapter content")

        results = validate_baseline(complete_book_dir)
        stale = [r for r in results if "regenerate" in r.message.lower()]
        assert len(stale) > 0


class TestValidateManuscript:
    def test_has_chapters(self, complete_book_dir):
        results = validate_manuscript(complete_book_dir)
        assert any(r.passed for r in results)
        assert any("1 chapter" in r.message for r in results)

    def test_no_manuscript_dir(self, tmp_path):
        results = validate_manuscript(tmp_path)
        assert any(not r.passed for r in results)

    def test_empty_chapters(self, tmp_path):
        chapters_dir = tmp_path / "manuscript" / "chapters"
        chapters_dir.mkdir(parents=True)
        results = validate_manuscript(tmp_path)
        assert any(not r.passed and "No chapter" in r.message for r in results)


class TestValidateSeriesBibles:
    def test_all_present(self, tmp_path):
        from series_framework.config import EXPECTED_BIBLE_FILES
        for f in EXPECTED_BIBLE_FILES:
            (tmp_path / f).write_text("# Bible")
        results = validate_series_bibles(tmp_path)
        assert all(r.passed for r in results)

    def test_all_missing(self, tmp_path):
        results = validate_series_bibles(tmp_path)
        assert all(not r.passed for r in results)
        assert len(results) == 8  # 8 expected bible files


class TestValidateBook:
    def test_complete_book(self, complete_book_dir):
        results = validate_book(complete_book_dir)
        passed = [r for r in results if r.passed]
        assert len(passed) > 0

    def test_empty_dir(self, tmp_path):
        results = validate_book(tmp_path)
        failed = [r for r in results if not r.passed]
        assert len(failed) > 0
