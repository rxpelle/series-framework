"""Tests for baseline generation."""

import hashlib
import os
import tempfile
from pathlib import Path

import pytest

from series_framework.baseline import (
    calculate_checksum,
    calculate_file_checksum,
    extract_characters,
    extract_dates,
    extract_key_moments,
    extract_locations,
    extract_seven_keys,
    extract_yaml_frontmatter,
    find_chapter_files,
    generate_baseline,
    parse_baseline_file,
    strip_frontmatter,
    summarize_chapter,
)


@pytest.fixture
def sample_chapter(tmp_path):
    """Create a sample chapter file."""
    content = """---
title: The Hunt Begins
chapter: 3
---
# Chapter 3: The Hunt Begins

Brother Marcus walked through the streets of London in 1348 CE. The plague had arrived.

Sarah Chen discovered the ancient cipher hidden beneath the monastery floor. She realized
the Pattern Eye was more than legend. Marcus had warned her about the Brotherhood.

The city of Canterbury was in chaos. Sarah escaped through the network of tunnels.
Marcus found the scroll in the temple of Alexandria. He understood the Blood Cipher
at last.

Sarah learned that the Network had been watching for centuries. She discovered the
Time Key hidden in the library. The Brotherhood attacked at dawn.

Marcus revealed the truth about the defensive network. Sarah realized she was the
last carrier. They escaped to the monastery near Oxford.
"""
    chapter_file = tmp_path / "chapter_03.md"
    chapter_file.write_text(content)
    return chapter_file


@pytest.fixture
def sample_chapters_dir(tmp_path):
    """Create a directory with multiple chapter files."""
    chapters = {
        "chapter_01.md": "# Chapter 1: The Beginning\n\nSarah walked. Sarah thought. Sarah ran.\nIn London, 1348 CE.\n" * 20,
        "chapter_02.md": "# Chapter 2: The Discovery\n\nMarcus discovered the scroll. Marcus fled. Marcus understood.\nIn Oxford, 1349 CE.\n" * 20,
        "chapter_03.md": "# Chapter 3: The Escape\n\nSarah escaped. Sarah found. Sarah learned.\nThe Pattern Eye glowed.\n" * 20,
    }
    for name, content in chapters.items():
        (tmp_path / name).write_text(content)
    return tmp_path


class TestExtractYamlFrontmatter:
    def test_with_frontmatter(self):
        content = "---\ntitle: Test\nchapter: 1\n---\n# Content"
        result = extract_yaml_frontmatter(content)
        assert result["title"] == "Test"
        assert result["chapter"] == 1

    def test_without_frontmatter(self):
        content = "# Just a heading\n\nSome text."
        result = extract_yaml_frontmatter(content)
        assert result == {}

    def test_invalid_yaml(self):
        content = "---\n: invalid: yaml: {{{\n---\n# Content"
        result = extract_yaml_frontmatter(content)
        # Should not raise, just return empty
        assert isinstance(result, dict)

    def test_empty_frontmatter(self):
        content = "---\n\n---\n# Content"
        result = extract_yaml_frontmatter(content)
        assert result == {}


class TestStripFrontmatter:
    def test_strips_frontmatter(self):
        content = "---\ntitle: Test\n---\n# Content here"
        result = strip_frontmatter(content)
        assert result == "\n# Content here"

    def test_no_frontmatter(self):
        content = "# Just content"
        result = strip_frontmatter(content)
        assert result == "# Just content"


class TestCalculateChecksum:
    def test_consistent(self, tmp_path):
        f1 = tmp_path / "a.md"
        f1.write_text("hello")
        cs1 = calculate_checksum([f1])
        cs2 = calculate_checksum([f1])
        assert cs1 == cs2

    def test_changes_with_content(self, tmp_path):
        f1 = tmp_path / "a.md"
        f1.write_text("hello")
        cs1 = calculate_checksum([f1])
        f1.write_text("world")
        cs2 = calculate_checksum([f1])
        assert cs1 != cs2

    def test_length(self, tmp_path):
        f1 = tmp_path / "a.md"
        f1.write_text("test")
        cs = calculate_checksum([f1])
        assert len(cs) == 16

    def test_deterministic_ordering(self, tmp_path):
        f1 = tmp_path / "a.md"
        f2 = tmp_path / "b.md"
        f1.write_text("one")
        f2.write_text("two")
        cs1 = calculate_checksum([f1, f2])
        cs2 = calculate_checksum([f2, f1])
        assert cs1 == cs2  # sorted internally


class TestCalculateFileChecksum:
    def test_returns_12_chars(self, tmp_path):
        f = tmp_path / "test.md"
        f.write_text("content")
        assert len(calculate_file_checksum(f)) == 12

    def test_consistent(self, tmp_path):
        f = tmp_path / "test.md"
        f.write_text("same content")
        assert calculate_file_checksum(f) == calculate_file_checksum(f)


class TestExtractCharacters:
    def test_finds_repeated_names(self):
        text = "Sarah walked. Sarah talked. Sarah discovered. Marcus was there."
        chars = extract_characters(text, min_mentions=2)
        assert "Sarah" in chars

    def test_excludes_common_words(self):
        text = "The The The Chapter Chapter Chapter Book Book Book"
        chars = extract_characters(text, min_mentions=3)
        assert "The" not in chars
        assert "Chapter" not in chars

    def test_max_chars_limit(self):
        text = ("Alice Bob Carol Dave Eve Frank Grace Heidi Ivan Judy Karl " * 10)
        chars = extract_characters(text, min_mentions=3, max_chars=5)
        assert len(chars) <= 5

    def test_two_word_names(self):
        text = "Brother Marcus appeared. Brother Marcus spoke. Brother Marcus left."
        chars = extract_characters(text, min_mentions=3)
        assert "Brother Marcus" in chars


class TestExtractLocations:
    def test_finds_in_location(self):
        text = "She arrived in London on a cold morning."
        locs = extract_locations(text)
        assert "London" in locs

    def test_finds_at_location(self):
        text = "They met at Canterbury before dawn."
        locs = extract_locations(text)
        assert "Canterbury" in locs

    def test_finds_city_of(self):
        text = "The city of Alexandria was burning."
        locs = extract_locations(text)
        assert "Alexandria" in locs

    def test_excludes_common_words(self):
        text = "She arrived in The morning."
        locs = extract_locations(text)
        assert "The" not in locs


class TestExtractDates:
    def test_finds_ce_dates(self):
        text = "In 1348 CE, the plague arrived."
        dates = extract_dates(text)
        assert "1348 CE" in dates

    def test_finds_bce_dates(self):
        text = "The Bronze Age collapse of 1177 BCE."
        dates = extract_dates(text)
        assert "1177 BCE" in dates

    def test_finds_ad_dates(self):
        text = "In 33 AD, the events unfolded."
        dates = extract_dates(text)
        assert "33 AD" in dates

    def test_no_dates(self):
        text = "No dates here, just words."
        dates = extract_dates(text)
        assert dates == []

    def test_deduplicates(self):
        text = "In 1348 CE and again in 1348 CE."
        dates = extract_dates(text)
        assert len(dates) == 1


class TestExtractKeyMoments:
    def test_finds_discovery(self):
        text = "Sarah discovered the ancient scroll hidden beneath the stones. It was cold."
        moments = extract_key_moments(text)
        assert any("discovered" in m.lower() for m in moments)

    def test_max_moments(self):
        text = ". ".join([f"She discovered thing {i}" for i in range(20)])
        moments = extract_key_moments(text, max_moments=3)
        assert len(moments) <= 3

    def test_filters_short_sentences(self):
        text = "She found it. That was all."
        moments = extract_key_moments(text)
        # "She found it" is too short (<20 chars)
        assert len(moments) == 0


class TestExtractSevenKeys:
    def test_finds_pattern_eye(self):
        text = "The Pattern Eye glowed with ancient light."
        keys = extract_seven_keys(text)
        assert "Pattern Eye" in keys

    def test_finds_multiple_keys(self):
        text = "The Pattern Eye and the Blood Cipher were both activated."
        keys = extract_seven_keys(text)
        assert "Pattern Eye" in keys
        assert "Blood Cipher" in keys

    def test_no_keys(self):
        text = "Just ordinary text without any special mentions."
        keys = extract_seven_keys(text)
        assert keys == []


class TestSummarizeChapter:
    def test_extracts_number(self, sample_chapter):
        summary = summarize_chapter(sample_chapter)
        assert summary.number == 3

    def test_extracts_title(self, sample_chapter):
        summary = summarize_chapter(sample_chapter)
        assert "Hunt" in summary.title

    def test_word_count(self, sample_chapter):
        summary = summarize_chapter(sample_chapter)
        assert summary.word_count > 50

    def test_finds_characters(self, sample_chapter):
        summary = summarize_chapter(sample_chapter)
        assert any("Sarah" in c for c in summary.characters) or any("Marcus" in c for c in summary.characters)

    def test_finds_keys(self, sample_chapter):
        summary = summarize_chapter(sample_chapter)
        assert "Pattern Eye" in summary.seven_keys_mentioned

    def test_has_checksum(self, sample_chapter):
        summary = summarize_chapter(sample_chapter)
        assert len(summary.checksum) == 12

    def test_file_name(self, sample_chapter):
        summary = summarize_chapter(sample_chapter)
        assert summary.file_name == "chapter_03.md"


class TestFindChapterFiles:
    def test_finds_files_in_dir(self, sample_chapters_dir):
        files = find_chapter_files(sample_chapters_dir)
        assert len(files) == 3

    def test_single_file(self, sample_chapter):
        files = find_chapter_files(sample_chapter)
        assert len(files) == 1

    def test_nonexistent_path(self, tmp_path):
        files = find_chapter_files(tmp_path / "nonexistent")
        assert files == []

    def test_empty_dir(self, tmp_path):
        empty = tmp_path / "empty"
        empty.mkdir()
        files = find_chapter_files(empty)
        assert files == []


class TestGenerateBaseline:
    def test_basic_generation(self, sample_chapters_dir):
        bl = generate_baseline(sample_chapters_dir, book_title="Test", book_number=1)
        assert bl.book_title == "Test"
        assert bl.book_number == 1
        assert bl.chapter_count == 3
        assert bl.total_words > 0
        assert bl.checksum != ""

    def test_empty_directory(self, tmp_path):
        empty = tmp_path / "empty"
        empty.mkdir()
        bl = generate_baseline(empty)
        assert bl.chapter_count == 0
        assert bl.total_words == 0

    def test_chapters_sorted(self, sample_chapters_dir):
        bl = generate_baseline(sample_chapters_dir)
        numbers = [ch.number for ch in bl.chapters]
        assert numbers == sorted(numbers)

    def test_auto_detect_title(self, tmp_path):
        book_dir = tmp_path / "book_3_first_key"
        book_dir.mkdir()
        (book_dir / "chapter_01.md").write_text("# Chapter 1\n\nSome words here.")
        bl = generate_baseline(book_dir)
        assert bl.book_number == 3


class TestParseBaselineFile:
    def test_parses_generated_baseline(self, sample_chapters_dir, tmp_path):
        from series_framework.formatters import format_baseline_markdown
        bl = generate_baseline(sample_chapters_dir, book_title="Test Book", book_number=2)
        content = format_baseline_markdown(bl)
        baseline_file = tmp_path / "BOOK_BASELINE.md"
        baseline_file.write_text(content)

        parsed = parse_baseline_file(baseline_file)
        assert parsed is not None
        assert parsed.book_title == "Test Book"
        assert parsed.book_number == 2
        assert parsed.total_words == bl.total_words

    def test_nonexistent_file(self, tmp_path):
        result = parse_baseline_file(tmp_path / "missing.md")
        assert result is None
