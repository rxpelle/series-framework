"""Tests for configuration constants."""

from series_framework.config import (
    BIBLE_TYPES,
    BOOK_ERAS,
    COMMON_WORDS,
    EXPECTED_BIBLE_FILES,
    EXPECTED_REFERENCE_FILES,
    SEVEN_KEYS,
    TOTAL_BOOKS,
)


class TestConfig:
    def test_seven_keys_count(self):
        assert len(SEVEN_KEYS) == 7

    def test_seven_keys_names(self):
        assert "Pattern Eye" in SEVEN_KEYS
        assert "Final Key" in SEVEN_KEYS

    def test_total_books(self):
        assert TOTAL_BOOKS == 12

    def test_book_eras_count(self):
        assert len(BOOK_ERAS) == 12

    def test_all_eras_have_concepts(self):
        for book_num, era_config in BOOK_ERAS.items():
            assert "concepts" in era_config
            assert len(era_config["concepts"]) > 0

    def test_all_eras_have_period(self):
        for book_num, era_config in BOOK_ERAS.items():
            assert "period" in era_config
            assert len(era_config["period"]) > 0

    def test_bible_types(self):
        assert "timeline" in BIBLE_TYPES
        assert "characters" in BIBLE_TYPES
        assert "continuity" in BIBLE_TYPES
        assert len(BIBLE_TYPES) == 7

    def test_common_words_not_empty(self):
        assert len(COMMON_WORDS) > 20
        assert "The" in COMMON_WORDS
        assert "Chapter" in COMMON_WORDS

    def test_expected_reference_files(self):
        assert any("START_HERE" in f for f in EXPECTED_REFERENCE_FILES)
        assert any("EDITING_WORKFLOW" in f for f in EXPECTED_REFERENCE_FILES)

    def test_expected_bible_files(self):
        assert any("master_timeline" in f for f in EXPECTED_BIBLE_FILES)
        assert any("bloodline_tracker" in f for f in EXPECTED_BIBLE_FILES)
        assert len(EXPECTED_BIBLE_FILES) == 8
