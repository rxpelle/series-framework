"""Tests for data models."""

from series_framework.models import (
    Baseline,
    BibleEntry,
    BookFramework,
    ChapterSummary,
    DiffResult,
    ValidationResult,
)


class TestChapterSummary:
    def test_defaults(self):
        ch = ChapterSummary(number=1, title="Test", word_count=1000)
        assert ch.number == 1
        assert ch.title == "Test"
        assert ch.word_count == 1000
        assert ch.characters == []
        assert ch.locations == []
        assert ch.summary == ""
        assert ch.checksum == ""

    def test_with_all_fields(self):
        ch = ChapterSummary(
            number=3,
            title="The Hunt",
            word_count=5000,
            characters=["Sarah", "Marcus"],
            locations=["London", "Cairo"],
            summary="A tense chapter.",
            checksum="abc123",
            file_name="chapter_03.md",
            dates_mentioned=["1348 CE"],
            seven_keys_mentioned=["Pattern Eye"],
            key_moments=["She discovered the cipher"],
        )
        assert ch.characters == ["Sarah", "Marcus"]
        assert len(ch.dates_mentioned) == 1
        assert ch.file_name == "chapter_03.md"


class TestBaseline:
    def test_defaults(self):
        bl = Baseline(
            book_title="Test Book",
            book_number=1,
            generated_date="2026-01-01",
            total_words=50000,
            chapter_count=10,
        )
        assert bl.chapters == []
        assert bl.checksum == ""
        assert bl.seven_keys == []

    def test_with_chapters(self):
        ch = ChapterSummary(number=1, title="Ch1", word_count=5000)
        bl = Baseline(
            book_title="Test",
            book_number=2,
            generated_date="2026-01-01",
            total_words=5000,
            chapter_count=1,
            chapters=[ch],
        )
        assert len(bl.chapters) == 1
        assert bl.chapters[0].title == "Ch1"


class TestBibleEntry:
    def test_creation(self):
        entry = BibleEntry(
            entry_type="timeline",
            content={"markdown": "# Timeline\n\nEvents..."},
            source_books=[1, 2],
            last_updated="2026-01-01",
        )
        assert entry.entry_type == "timeline"
        assert entry.source_books == [1, 2]

    def test_defaults(self):
        entry = BibleEntry(entry_type="characters")
        assert entry.content == {}
        assert entry.source_books == []
        assert entry.last_updated == ""


class TestBookFramework:
    def test_creation(self):
        fw = BookFramework(
            book_number=3,
            title="The First Key",
            era="Bronze Age",
            time_period="1177 BCE",
            systems_concepts=["Feedback Loops"],
        )
        assert fw.book_number == 3
        assert fw.era == "Bronze Age"

    def test_defaults(self):
        fw = BookFramework(book_number=1, title="Test", era="Medieval")
        assert fw.time_period == ""
        assert fw.systems_concepts == []
        assert fw.characters == []


class TestValidationResult:
    def test_passed(self):
        r = ValidationResult(passed=True, category="reference", message="Found file")
        assert r.passed is True
        assert r.file_path is None

    def test_failed(self):
        r = ValidationResult(
            passed=False, category="baseline", message="Missing", file_path="/tmp/x"
        )
        assert r.passed is False
        assert r.file_path == "/tmp/x"


class TestDiffResult:
    def test_modified(self):
        d = DiffResult(field="Words", old_value="1000", new_value="2000")
        assert d.change_type == "modified"

    def test_added(self):
        d = DiffResult(field="Key", old_value="", new_value="Added", change_type="added")
        assert d.change_type == "added"
