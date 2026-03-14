"""Tests for framework structure generation."""

from pathlib import Path

import pytest

from series_framework.generator import generate_reference_structure, get_book_framework
from series_framework.models import BookFramework


class TestGetBookFramework:
    def test_known_book(self):
        fw = get_book_framework(3, "The First Key", "Bronze Age")
        assert fw.book_number == 3
        assert fw.title == "The First Key"
        assert fw.era == "Bronze Age"
        assert fw.time_period == "1177 BCE"
        assert "Feedback Loops" in fw.systems_concepts

    def test_unknown_book(self):
        fw = get_book_framework(99, "Unknown", "Unknown Era")
        assert fw.book_number == 99
        assert fw.systems_concepts == ["Pattern Recognition", "Systems Thinking"]

    def test_all_12_books(self):
        for i in range(1, 13):
            fw = get_book_framework(i, f"Book {i}", f"Era {i}")
            assert fw.book_number == i
            assert len(fw.systems_concepts) > 0


class TestGenerateReferenceStructure:
    def test_creates_files(self, tmp_path):
        fw = BookFramework(
            book_number=3,
            title="The First Key",
            era="Bronze Age",
            systems_concepts=["Feedback Loops"],
        )
        files = generate_reference_structure(fw, tmp_path)
        assert len(files) == 4

    def test_creates_start_here(self, tmp_path):
        fw = BookFramework(book_number=1, title="Test", era="Medieval")
        generate_reference_structure(fw, tmp_path)
        assert (tmp_path / "_reference" / "START_HERE.md").exists()

    def test_creates_editing_workflow(self, tmp_path):
        fw = BookFramework(book_number=1, title="Test", era="Medieval")
        generate_reference_structure(fw, tmp_path)
        assert (tmp_path / "_reference" / "EDITING_WORKFLOW.md").exists()

    def test_creates_genre_guide(self, tmp_path):
        fw = BookFramework(book_number=1, title="Test", era="Medieval")
        generate_reference_structure(fw, tmp_path)
        assert (tmp_path / "_reference" / "writing" / "GENRE_GUIDE.md").exists()

    def test_creates_systems_thinking(self, tmp_path):
        fw = BookFramework(book_number=1, title="Test", era="Medieval")
        generate_reference_structure(fw, tmp_path)
        assert (tmp_path / "_reference" / "concepts" / "SYSTEMS_THINKING.md").exists()

    def test_creates_manuscript_dir(self, tmp_path):
        fw = BookFramework(book_number=1, title="Test", era="Medieval")
        generate_reference_structure(fw, tmp_path)
        assert (tmp_path / "manuscript" / "chapters").is_dir()

    def test_files_have_content(self, tmp_path):
        fw = BookFramework(
            book_number=3,
            title="The First Key",
            era="Bronze Age",
            systems_concepts=["Feedback Loops"],
        )
        files = generate_reference_structure(fw, tmp_path)
        for f in files:
            assert f.stat().st_size > 0

    def test_idempotent(self, tmp_path):
        fw = BookFramework(book_number=1, title="Test", era="Medieval")
        generate_reference_structure(fw, tmp_path)
        # Running again should not fail
        files = generate_reference_structure(fw, tmp_path)
        assert len(files) == 4

    def test_content_has_book_number(self, tmp_path):
        fw = BookFramework(book_number=7, title="Crusader Bloodlines", era="Crusades")
        generate_reference_structure(fw, tmp_path)
        content = (tmp_path / "_reference" / "START_HERE.md").read_text()
        assert "Book 7" in content
        assert "Crusader Bloodlines" in content
