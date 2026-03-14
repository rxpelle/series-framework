"""Data models for series-framework."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional


@dataclass
class ChapterSummary:
    """Summary of a single chapter."""
    number: int
    title: str
    word_count: int
    characters: list[str] = field(default_factory=list)
    locations: list[str] = field(default_factory=list)
    summary: str = ""
    checksum: str = ""
    file_name: str = ""
    dates_mentioned: list[str] = field(default_factory=list)
    seven_keys_mentioned: list[str] = field(default_factory=list)
    key_moments: list[str] = field(default_factory=list)


@dataclass
class Baseline:
    """Complete baseline for a book."""
    book_title: str
    book_number: int
    generated_date: str
    total_words: int
    chapter_count: int
    chapters: list[ChapterSummary] = field(default_factory=list)
    checksum: str = ""
    time_period: str = ""
    pov_character: str = ""
    status: str = "unknown"
    seven_keys: list[str] = field(default_factory=list)
    major_characters: list[tuple[str, int]] = field(default_factory=list)


@dataclass
class BibleEntry:
    """A single entry in a series bible document."""
    entry_type: str  # timeline, character, terminology, etc.
    content: dict = field(default_factory=dict)
    source_books: list[int] = field(default_factory=list)
    last_updated: str = ""


@dataclass
class BookFramework:
    """Framework configuration for a single book."""
    book_number: int
    title: str
    era: str
    time_period: str = ""
    systems_concepts: list[str] = field(default_factory=list)
    characters: list[str] = field(default_factory=list)
    locations: list[str] = field(default_factory=list)


@dataclass
class ValidationResult:
    """Result of a framework validation check."""
    passed: bool
    category: str
    message: str
    file_path: Optional[str] = None


@dataclass
class DiffResult:
    """Result of comparing two baselines."""
    field: str
    old_value: str
    new_value: str
    change_type: str = "modified"  # added, removed, modified
