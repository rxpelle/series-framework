"""Tests for template generation."""

from series_framework.templates import (
    editing_workflow_template,
    genre_guide_template,
    start_here_template,
    systems_thinking_template,
)


class TestStartHereTemplate:
    def test_contains_book_number(self):
        result = start_here_template(3, "The First Key", "Bronze Age")
        assert "Book 3" in result

    def test_contains_title(self):
        result = start_here_template(3, "The First Key", "Bronze Age")
        assert "The First Key" in result

    def test_contains_era(self):
        result = start_here_template(3, "The First Key", "Bronze Age")
        assert "Bronze Age" in result

    def test_contains_source_of_truth(self):
        result = start_here_template(1, "Test", "Medieval")
        assert "Source of Truth" in result

    def test_contains_baseline_reference(self):
        result = start_here_template(1, "Test", "Medieval")
        assert "BOOK_BASELINE.md" in result

    def test_different_book_numbers(self):
        r1 = start_here_template(1, "Book One", "Era One")
        r7 = start_here_template(7, "Book Seven", "Era Seven")
        assert "Book 1" in r1
        assert "Book 7" in r7
        assert "Book 1" not in r7

    def test_contains_series_name(self):
        result = start_here_template(1, "Test", "Medieval")
        assert "Architecture of Survival" in result


class TestEditingWorkflowTemplate:
    def test_contains_phases(self):
        result = editing_workflow_template(2, "The Genesis Protocol")
        assert "Phase 1" in result
        assert "Phase 8" in result

    def test_contains_book_number(self):
        result = editing_workflow_template(5, "Test Book")
        assert "Book 5" in result

    def test_contains_series_bible_references(self):
        result = editing_workflow_template(1, "Test")
        assert "SERIES_BIBLE" in result

    def test_contains_baseline_regeneration(self):
        result = editing_workflow_template(1, "Test")
        assert "series-framework baseline" in result


class TestGenreGuideTemplate:
    def test_contains_genre_name(self):
        result = genre_guide_template()
        assert "Intellectual Historical Thriller" in result

    def test_contains_comp_titles(self):
        result = genre_guide_template()
        assert "Name of the Rose" in result
        assert "Cloud Atlas" in result

    def test_contains_editor_personas(self):
        result = genre_guide_template()
        assert "DEVELOPMENTAL EDITOR" in result
        assert "CONTINUITY EDITOR" in result
        assert "LINE EDITOR" in result

    def test_contains_accessibility_editor(self):
        result = genre_guide_template()
        assert "ACCESSIBILITY" in result
        assert "10th Grade" in result

    def test_is_not_empty(self):
        result = genre_guide_template()
        assert len(result) > 1000


class TestSystemsThinkingTemplate:
    def test_contains_book_info(self):
        result = systems_thinking_template(3, "The First Key", "Bronze Age", ["Feedback Loops"])
        assert "Book 3" in result
        assert "The First Key" in result
        assert "Bronze Age" in result

    def test_contains_concepts(self):
        concepts = ["Feedback Loops", "Interconnection", "Delays"]
        result = systems_thinking_template(3, "Test", "Bronze Age", concepts)
        assert "Feedback Loops" in result
        assert "Interconnection" in result
        assert "Delays" in result

    def test_contains_fiction_bargain(self):
        result = systems_thinking_template(1, "Test", "Medieval", ["Pattern Recognition"])
        assert "Fiction Bargain" in result or "REAL" in result

    def test_contains_writing_guidelines(self):
        result = systems_thinking_template(1, "Test", "Medieval", ["Pattern Recognition"])
        assert "Writing Guidelines" in result

    def test_empty_concepts(self):
        result = systems_thinking_template(1, "Test", "Medieval", [])
        assert "Book 1" in result  # should still generate without concepts
