"""Baseline generation from manuscript chapters."""

from __future__ import annotations

import hashlib
import re
from datetime import datetime
from pathlib import Path
from typing import Optional

import yaml

from .config import ACTION_KEYWORDS, COMMON_WORDS, NETWORK_KEYWORDS, SEVEN_KEYS
from .models import Baseline, ChapterSummary


def extract_yaml_frontmatter(content: str) -> dict:
    """Extract YAML frontmatter metadata if present."""
    if content.startswith("---"):
        parts = content.split("---", 2)
        if len(parts) >= 3:
            try:
                metadata = yaml.safe_load(parts[1])
                return metadata if metadata else {}
            except yaml.YAMLError:
                pass
    return {}


def strip_frontmatter(content: str) -> str:
    """Remove YAML frontmatter from content."""
    if content.startswith("---"):
        parts = content.split("---", 2)
        if len(parts) >= 3:
            return parts[2]
    return content


def calculate_checksum(file_paths: list[Path]) -> str:
    """Generate SHA256 checksum of all file contents."""
    hasher = hashlib.sha256()
    for path in sorted(file_paths):
        with open(path, "rb") as f:
            hasher.update(f.read())
    return hasher.hexdigest()[:16]


def calculate_file_checksum(file_path: Path) -> str:
    """Generate MD5 checksum of a single file."""
    hasher = hashlib.md5()
    with open(file_path, "rb") as f:
        hasher.update(f.read())
    return hasher.hexdigest()[:12]


def extract_characters(content: str, min_mentions: int = 3, max_chars: int = 10) -> list[str]:
    """Extract likely character names from text using regex."""
    potential = re.findall(r"\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+)?)\b", content)
    counts: dict[str, int] = {}
    for name in potential:
        if len(name) > 2 and name not in COMMON_WORDS:
            counts[name] = counts.get(name, 0) + 1
    characters = [
        name for name, count in sorted(counts.items(), key=lambda x: x[1], reverse=True)
        if count >= min_mentions
    ]
    return characters[:max_chars]


def extract_locations(content: str) -> list[str]:
    """Extract likely location names from text."""
    # Look for patterns like "in [Location]", "at [Location]", "the city of [Location]"
    patterns = [
        r"\bin\s+(?:the\s+)?([A-Z][a-z]+(?:\s+[A-Z][a-z]+)?)\b",
        r"\bat\s+(?:the\s+)?([A-Z][a-z]+(?:\s+[A-Z][a-z]+)?)\b",
        r"(?:city|town|village|kingdom|empire|temple|palace|monastery|church|fortress)\s+(?:of\s+)?([A-Z][a-z]+(?:\s+[A-Z][a-z]+)?)",
    ]
    locations = set()
    for pattern in patterns:
        matches = re.findall(pattern, content)
        for match in matches:
            if match not in COMMON_WORDS and len(match) > 2:
                locations.add(match)
    return sorted(locations)[:10]


def extract_dates(content: str) -> list[str]:
    """Extract historical dates (BCE/CE/AD) from text."""
    date_matches = re.findall(r"\b(\d{1,4})\s*(BCE|CE|AD)\b", content, re.IGNORECASE)
    dates = sorted(set(f"{d[0]} {d[1].upper()}" for d in date_matches))
    return dates


def extract_key_moments(content: str, max_moments: int = 5) -> list[str]:
    """Extract key narrative moments from text."""
    sentences = re.split(r"[.!?]+", content)
    moments = []
    for sentence in sentences:
        sentence = sentence.strip()
        if any(keyword in sentence.lower() for keyword in ACTION_KEYWORDS):
            if 20 < len(sentence) < 200:
                moments.append(sentence)
                if len(moments) >= max_moments:
                    break
    return moments


def extract_seven_keys(content: str) -> list[str]:
    """Find Seven Keys mentions in content."""
    return [key for key in SEVEN_KEYS if key in content]


def extract_network_terms(content: str) -> list[str]:
    """Find network-related terms in content."""
    return [term for term in NETWORK_KEYWORDS if term in content]


def summarize_chapter(chapter_path: Path) -> ChapterSummary:
    """Extract summary information from a single chapter file."""
    with open(chapter_path, "r", encoding="utf-8") as f:
        content = f.read()

    body = strip_frontmatter(content)

    # Extract title from first heading
    title_match = re.search(r"^#\s+(.+)$", body, re.MULTILINE)
    title = title_match.group(1).strip() if title_match else "Untitled"

    # Extract chapter number from filename
    num_match = re.search(r"chapter[_\s]?(\d+)", chapter_path.stem, re.IGNORECASE)
    if not num_match:
        num_match = re.search(r"^(\d+)", chapter_path.stem)
    chapter_num = int(num_match.group(1)) if num_match else 0

    word_count = len(body.split())
    characters = extract_characters(body)
    locations = extract_locations(body)
    dates = extract_dates(body)
    keys = extract_seven_keys(body)
    moments = extract_key_moments(body)
    checksum = calculate_file_checksum(chapter_path)

    return ChapterSummary(
        number=chapter_num,
        title=title,
        word_count=word_count,
        characters=characters,
        locations=locations,
        summary="",
        checksum=checksum,
        file_name=chapter_path.name,
        dates_mentioned=dates,
        seven_keys_mentioned=keys,
        key_moments=moments,
    )


def find_chapter_files(manuscript_path: Path) -> list[Path]:
    """Find all markdown chapter files in a directory or return single file."""
    if manuscript_path.is_file():
        return [manuscript_path]

    if not manuscript_path.is_dir():
        return []

    files = sorted(manuscript_path.glob("*.md"))
    return files


def generate_baseline(
    manuscript_path: Path,
    book_title: str = "",
    book_number: int = 0,
) -> Baseline:
    """Generate a complete baseline from a manuscript path."""
    chapter_files = find_chapter_files(manuscript_path)

    if not chapter_files:
        return Baseline(
            book_title=book_title or "Unknown",
            book_number=book_number,
            generated_date=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            total_words=0,
            chapter_count=0,
        )

    # Summarize each chapter
    chapters = []
    for chapter_file in chapter_files:
        summary = summarize_chapter(chapter_file)
        chapters.append(summary)

    chapters.sort(key=lambda c: c.number)

    # Aggregate stats
    total_words = sum(c.word_count for c in chapters)
    overall_checksum = calculate_checksum(chapter_files)

    # Aggregate characters across chapters
    char_counts: dict[str, int] = {}
    for ch in chapters:
        for char in ch.characters:
            char_counts[char] = char_counts.get(char, 0) + 1
    major_characters = sorted(char_counts.items(), key=lambda x: x[1], reverse=True)[:15]

    # Aggregate seven keys
    all_keys = set()
    for ch in chapters:
        all_keys.update(ch.seven_keys_mentioned)

    # Infer book info from directory if not provided
    if not book_title:
        parent = manuscript_path if manuscript_path.is_dir() else manuscript_path.parent
        parts = parent.name.split("_")
        if len(parts) > 2:
            book_title = " ".join(parts[2:]).replace("_", " ").title()
        else:
            book_title = parent.name

    if book_number == 0:
        parent = manuscript_path if manuscript_path.is_dir() else manuscript_path.parent
        num_match = re.search(r"book[_\s](\d+)", str(parent), re.IGNORECASE)
        if num_match:
            book_number = int(num_match.group(1))

    return Baseline(
        book_title=book_title,
        book_number=book_number,
        generated_date=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        total_words=total_words,
        chapter_count=len(chapters),
        chapters=chapters,
        checksum=overall_checksum,
        seven_keys=sorted(all_keys),
        major_characters=major_characters,
    )


def parse_baseline_file(baseline_path: Path) -> Optional[Baseline]:
    """Parse an existing baseline markdown file back into a Baseline object."""
    if not baseline_path.exists():
        return None

    with open(baseline_path, "r", encoding="utf-8") as f:
        content = f.read()

    # Extract fields
    def extract(pattern: str, default: str = "") -> str:
        match = re.search(pattern, content, re.MULTILINE)
        return match.group(1).strip() if match else default

    title = extract(r"^#\s+(.+?)\s*-\s*CANONICAL BASELINE")
    book_number = int(extract(r"\*\*Book Number\*\*:\s*(\d+)", "0"))
    last_updated = extract(r"\*\*Last Updated\*\*:\s*(.+)$")
    word_count_str = extract(r"\*\*Total Word Count\*\*:\s*([\d,]+)\s*words", "0")
    total_words = int(word_count_str.replace(",", ""))
    checksum = extract(r"\*\*Verification Checksum\*\*:\s*`([^`]+)`")
    time_period = extract(r"\*\*Time Period\*\*:\s*(.+)$")
    pov_character = extract(r"\*\*POV Character\*\*:\s*(.+)$")
    status = extract(r"\*\*Status\*\*:\s*(.+)$")

    # Count chapters
    chapter_matches = re.findall(r"^### Chapter \d+:", content, re.MULTILINE)

    # Extract seven keys
    keys_section = re.search(
        r"### Seven Keys Status in This Book(.+?)(?=###|---|\Z)", content, re.DOTALL
    )
    seven_keys = []
    if keys_section:
        seven_keys = re.findall(r"-\s*\*\*([^*]+)\*\*:", keys_section.group(1))

    # Extract major characters
    char_section = re.search(
        r"### Major Characters \(by appearance frequency\)(.+?)(?=###|---|\Z)",
        content,
        re.DOTALL,
    )
    major_characters = []
    if char_section:
        chars = re.findall(r"-\s*\*\*([^*]+)\*\*:\s*(\d+)", char_section.group(1))
        major_characters = [(name, int(count)) for name, count in chars]

    return Baseline(
        book_title=title,
        book_number=book_number,
        generated_date=last_updated,
        total_words=total_words,
        chapter_count=len(chapter_matches),
        checksum=checksum,
        time_period=time_period,
        pov_character=pov_character,
        status=status,
        seven_keys=seven_keys,
        major_characters=major_characters,
    )
