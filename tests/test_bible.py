"""Tests for bible generation (all API calls mocked)."""

from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from series_framework.bible import (
    build_prompt,
    format_bible_output,
    generate_bible_entry,
    read_manuscript_files,
)
from series_framework.models import BibleEntry


@pytest.fixture
def sample_manuscript_dir(tmp_path):
    """Create a sample manuscript directory."""
    (tmp_path / "chapter_01.md").write_text("# Chapter 1\n\nSarah discovered the cipher.")
    (tmp_path / "chapter_02.md").write_text("# Chapter 2\n\nMarcus revealed the truth.")
    return tmp_path


class TestReadManuscriptFiles:
    def test_reads_all_files(self, sample_manuscript_dir):
        text = read_manuscript_files(sample_manuscript_dir)
        assert "chapter_01.md" in text
        assert "chapter_02.md" in text
        assert "Sarah discovered" in text
        assert "Marcus revealed" in text

    def test_nonexistent_dir(self, tmp_path):
        with pytest.raises(FileNotFoundError):
            read_manuscript_files(tmp_path / "missing")

    def test_empty_dir(self, tmp_path):
        empty = tmp_path / "empty"
        empty.mkdir()
        with pytest.raises(FileNotFoundError):
            read_manuscript_files(empty)


class TestBuildPrompt:
    def test_timeline_prompt(self):
        prompt = build_prompt("timeline", "sample text")
        assert "chronological" in prompt.lower()
        assert "sample text" in prompt

    def test_characters_prompt(self):
        prompt = build_prompt("characters", "sample text")
        assert "character" in prompt.lower()

    def test_terminology_prompt(self):
        prompt = build_prompt("terminology", "sample text")
        assert "glossary" in prompt.lower()

    def test_bloodlines_prompt(self):
        prompt = build_prompt("bloodlines", "sample text")
        assert "bloodline" in prompt.lower()

    def test_keys_prompt(self):
        prompt = build_prompt("keys", "sample text")
        assert "Pattern Eye" in prompt

    def test_networks_prompt(self):
        prompt = build_prompt("networks", "sample text")
        assert "network" in prompt.lower()

    def test_continuity_prompt(self):
        prompt = build_prompt("continuity", "sample text")
        assert "continuity" in prompt.lower()

    def test_invalid_type(self):
        with pytest.raises(ValueError, match="Unknown bible type"):
            build_prompt("invalid_type", "text")


class TestGenerateBibleEntry:
    @patch("series_framework.bible.get_client")
    def test_calls_api(self, mock_get_client, sample_manuscript_dir):
        mock_client = MagicMock()
        mock_response = MagicMock()
        mock_response.content = [MagicMock(text="# Timeline\n\n- 1348 CE: Plague arrives")]
        mock_client.messages.create.return_value = mock_response
        mock_get_client.return_value = mock_client

        entry = generate_bible_entry("timeline", sample_manuscript_dir, [1, 2])

        assert entry.entry_type == "timeline"
        assert entry.source_books == [1, 2]
        assert "Timeline" in entry.content["markdown"]
        mock_client.messages.create.assert_called_once()

    @patch("series_framework.bible.get_client")
    def test_characters_type(self, mock_get_client, sample_manuscript_dir):
        mock_client = MagicMock()
        mock_response = MagicMock()
        mock_response.content = [MagicMock(text="# Characters\n\n## Sarah Chen")]
        mock_client.messages.create.return_value = mock_response
        mock_get_client.return_value = mock_client

        entry = generate_bible_entry("characters", sample_manuscript_dir)
        assert entry.entry_type == "characters"
        assert "Sarah Chen" in entry.content["markdown"]

    @patch("series_framework.bible.get_client")
    def test_last_updated_set(self, mock_get_client, sample_manuscript_dir):
        mock_client = MagicMock()
        mock_response = MagicMock()
        mock_response.content = [MagicMock(text="content")]
        mock_client.messages.create.return_value = mock_response
        mock_get_client.return_value = mock_client

        entry = generate_bible_entry("terminology", sample_manuscript_dir)
        assert entry.last_updated != ""


class TestFormatBibleOutput:
    def test_includes_header(self):
        entry = BibleEntry(
            entry_type="timeline",
            content={"markdown": "# Events\n\nStuff happened."},
            source_books=[1],
            last_updated="2026-01-01",
        )
        output = format_bible_output(entry)
        assert "SERIES_BIBLE_timeline" in output
        assert "2026-01-01" in output
        assert "Events" in output

    def test_includes_source_books(self):
        entry = BibleEntry(
            entry_type="characters",
            content={"markdown": "chars"},
            source_books=[1, 2, 3],
            last_updated="2026-01-01",
        )
        output = format_bible_output(entry)
        assert "1, 2, 3" in output

    def test_no_source_books(self):
        entry = BibleEntry(
            entry_type="terminology",
            content={"markdown": "terms"},
            last_updated="2026-01-01",
        )
        output = format_bible_output(entry)
        assert "All" in output
