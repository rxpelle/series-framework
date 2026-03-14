"""Tests for output formatters."""

from series_framework.formatters import (
    format_baseline_markdown,
    format_chapter_summary,
    format_diff_results,
    format_index_markdown,
    format_validation_results,
)
from series_framework.models import (
    Baseline,
    ChapterSummary,
    DiffResult,
    ValidationResult,
)


class TestFormatChapterSummary:
    def test_basic(self):
        ch = ChapterSummary(number=1, title="The Beginning", word_count=5000, file_name="ch01.md", checksum="abc")
        result = format_chapter_summary(ch)
        assert "Chapter 1" in result
        assert "The Beginning" in result
        assert "5,000" in result

    def test_with_characters(self):
        ch = ChapterSummary(number=1, title="T", word_count=100, characters=["Sarah", "Marcus"])
        result = format_chapter_summary(ch)
        assert "Sarah" in result
        assert "Marcus" in result

    def test_with_dates(self):
        ch = ChapterSummary(number=1, title="T", word_count=100, dates_mentioned=["1348 CE"])
        result = format_chapter_summary(ch)
        assert "1348 CE" in result

    def test_with_keys(self):
        ch = ChapterSummary(number=1, title="T", word_count=100, seven_keys_mentioned=["Pattern Eye"])
        result = format_chapter_summary(ch)
        assert "Pattern Eye" in result

    def test_with_locations(self):
        ch = ChapterSummary(number=1, title="T", word_count=100, locations=["London"])
        result = format_chapter_summary(ch)
        assert "London" in result

    def test_with_moments(self):
        ch = ChapterSummary(number=1, title="T", word_count=100, key_moments=["She discovered the truth"])
        result = format_chapter_summary(ch)
        assert "discovered the truth" in result


class TestFormatBaselineMarkdown:
    def test_includes_title(self):
        bl = Baseline(book_title="The Aethelred Cipher", book_number=1,
                      generated_date="2026-01-01", total_words=50000, chapter_count=10, checksum="abc123")
        result = format_baseline_markdown(bl)
        assert "The Aethelred Cipher" in result
        assert "CANONICAL BASELINE" in result

    def test_includes_stats(self):
        bl = Baseline(book_title="Test", book_number=2, generated_date="2026-01-01",
                      total_words=75000, chapter_count=20, checksum="def456")
        result = format_baseline_markdown(bl)
        assert "75,000" in result
        assert "20" in result

    def test_includes_seven_keys(self):
        bl = Baseline(book_title="Test", book_number=1, generated_date="2026-01-01",
                      total_words=1000, chapter_count=1, checksum="x",
                      seven_keys=["Pattern Eye", "Blood Cipher"])
        result = format_baseline_markdown(bl)
        assert "Pattern Eye" in result
        assert "Blood Cipher" in result

    def test_no_keys_message(self):
        bl = Baseline(book_title="Test", book_number=1, generated_date="2026-01-01",
                      total_words=1000, chapter_count=1, checksum="x")
        result = format_baseline_markdown(bl)
        assert "No Seven Keys" in result

    def test_includes_chapters(self):
        ch = ChapterSummary(number=1, title="Ch1", word_count=5000, file_name="ch01.md", checksum="x")
        bl = Baseline(book_title="Test", book_number=1, generated_date="2026-01-01",
                      total_words=5000, chapter_count=1, chapters=[ch], checksum="x")
        result = format_baseline_markdown(bl)
        assert "Chapter 1" in result
        assert "Ch1" in result

    def test_includes_source_of_truth(self):
        bl = Baseline(book_title="Test", book_number=1, generated_date="2026-01-01",
                      total_words=1000, chapter_count=1, checksum="x")
        result = format_baseline_markdown(bl)
        assert "SOURCE OF TRUTH" in result

    def test_includes_characters(self):
        bl = Baseline(book_title="Test", book_number=1, generated_date="2026-01-01",
                      total_words=1000, chapter_count=1, checksum="x",
                      major_characters=[("Sarah", 50), ("Marcus", 30)])
        result = format_baseline_markdown(bl)
        assert "Sarah" in result
        assert "50 mentions" in result


class TestFormatIndexMarkdown:
    def test_single_book(self):
        bl = Baseline(book_title="Book One", book_number=1, generated_date="2026-01-01",
                      total_words=50000, chapter_count=10, checksum="abc")
        result = format_index_markdown([bl])
        assert "Book One" in result
        assert "50,000" in result

    def test_multiple_books(self):
        baselines = [
            Baseline(book_title=f"Book {i}", book_number=i, generated_date="2026-01-01",
                     total_words=i * 10000, chapter_count=i * 3, checksum=f"cs{i}")
            for i in range(1, 4)
        ]
        result = format_index_markdown(baselines)
        assert "Book 1" in result
        assert "Book 2" in result
        assert "Book 3" in result

    def test_includes_seven_keys_section(self):
        bl = Baseline(book_title="Test", book_number=1, generated_date="2026-01-01",
                      total_words=1000, chapter_count=1, checksum="x",
                      seven_keys=["Pattern Eye"])
        result = format_index_markdown([bl])
        assert "Seven Keys Tracking" in result
        assert "Pattern Eye" in result

    def test_empty_baselines(self):
        result = format_index_markdown([])
        assert "Total Books" in result
        assert "0" in result


class TestFormatDiffResults:
    def test_no_diffs(self):
        result = format_diff_results([])
        assert "No differences" in result

    def test_modified(self):
        diffs = [DiffResult(field="Words", old_value="1000", new_value="2000")]
        result = format_diff_results(diffs)
        assert "Modified" in result
        assert "1000" in result
        assert "2000" in result

    def test_added(self):
        diffs = [DiffResult(field="Key", old_value="", new_value="Added", change_type="added")]
        result = format_diff_results(diffs)
        assert "Added" in result

    def test_removed(self):
        diffs = [DiffResult(field="Key", old_value="Removed", new_value="", change_type="removed")]
        result = format_diff_results(diffs)
        assert "Removed" in result

    def test_mixed(self):
        diffs = [
            DiffResult(field="Words", old_value="1", new_value="2"),
            DiffResult(field="Key", old_value="", new_value="X", change_type="added"),
            DiffResult(field="Char", old_value="Y", new_value="", change_type="removed"),
        ]
        result = format_diff_results(diffs)
        assert "Modified" in result
        assert "Added" in result
        assert "Removed" in result


class TestFormatValidationResults:
    def test_all_passed(self):
        results = [
            ValidationResult(passed=True, category="ref", message="OK 1"),
            ValidationResult(passed=True, category="ref", message="OK 2"),
        ]
        output = format_validation_results(results)
        assert "**Passed**: 2" in output
        assert "**Failed**: 0" in output

    def test_some_failed(self):
        results = [
            ValidationResult(passed=True, category="ref", message="OK"),
            ValidationResult(passed=False, category="baseline", message="Missing baseline"),
        ]
        output = format_validation_results(results)
        assert "Issues Found" in output
        assert "Missing baseline" in output

    def test_categories_grouped(self):
        results = [
            ValidationResult(passed=False, category="reference", message="Missing A"),
            ValidationResult(passed=False, category="reference", message="Missing B"),
            ValidationResult(passed=False, category="baseline", message="Stale"),
        ]
        output = format_validation_results(results)
        assert "Reference" in output
        assert "Baseline" in output
