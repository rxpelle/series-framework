"""Output formatting for baselines, indexes, and diffs."""

from __future__ import annotations

from .models import Baseline, ChapterSummary, DiffResult, ValidationResult


def format_baseline_markdown(baseline: Baseline) -> str:
    """Format a Baseline object as a markdown document."""
    md = f"""# {baseline.book_title} - CANONICAL BASELINE

**Book Number**: {baseline.book_number}
**Last Updated**: {baseline.generated_date}
**Source**: Auto-generated from {baseline.chapter_count} manuscript chapters
**Total Word Count**: {baseline.total_words:,} words
**Verification Checksum**: `{baseline.checksum}`

---

## IMPORTANT - SOURCE OF TRUTH

This baseline was **automatically generated from the actual manuscript chapters**.

**DO NOT TRUST**:
- Old outline files
- Summary documents created before this baseline
- Memory of previous sessions

**ALWAYS VERIFY**:
1. Check this BOOK_BASELINE.md first
2. If uncertain, read the actual chapter files
3. Update this baseline after any chapter modifications

---

## Quick Reference

- **Time Period**: {baseline.time_period or 'See dates below'}
- **POV Character**: {baseline.pov_character or 'See characters below'}
- **Status**: {baseline.status}

### Seven Keys Status in This Book
"""

    if baseline.seven_keys:
        for key in baseline.seven_keys:
            md += f"- **{key}**: Mentioned in this book\n"
    else:
        md += "- No Seven Keys explicitly mentioned in extracted text\n"

    md += "\n### Major Characters (by appearance frequency)\n"
    if baseline.major_characters:
        for char, count in baseline.major_characters[:10]:
            md += f"- **{char}**: {count} mentions across chapters\n"
    else:
        md += "- No characters extracted\n"

    md += "\n---\n\n## Chapter-by-Chapter Summary (FROM ACTUAL TEXT)\n\n"

    for chapter in baseline.chapters:
        md += format_chapter_summary(chapter)

    md += f"""
---

## Verification & Update Protocol

**Checksum**: `{baseline.checksum}`

This checksum is generated from all chapter files. If chapters are modified:
1. Re-run baseline generator: `series-framework baseline --manuscript manuscript/chapters`
2. Update BASELINE_SERIES_INDEX.md
3. Commit changes with note about which chapters changed

**Last Generation**: {baseline.generated_date}
**Source Files**: {baseline.chapter_count} chapters

---

**Note**: This is a living document. Regenerate after any manuscript changes.
"""

    return md


def format_chapter_summary(chapter: ChapterSummary) -> str:
    """Format a single chapter summary as markdown."""
    md = f"""### Chapter {chapter.number}: {chapter.title}

**File**: `{chapter.file_name}`
**Word Count**: {chapter.word_count:,}
**Checksum**: `{chapter.checksum}`

"""

    if chapter.dates_mentioned:
        md += f"**Dates**: {', '.join(chapter.dates_mentioned)}\n\n"

    if chapter.characters:
        md += f"**Characters**: {', '.join(chapter.characters[:8])}\n\n"

    if chapter.seven_keys_mentioned:
        md += f"**Seven Keys**: {', '.join(chapter.seven_keys_mentioned)}\n\n"

    if chapter.locations:
        md += f"**Locations**: {', '.join(chapter.locations[:5])}\n\n"

    if chapter.key_moments:
        md += "**Key Moments**:\n"
        for moment in chapter.key_moments:
            md += f"- {moment.strip()}\n"
        md += "\n"

    md += "---\n\n"
    return md


def format_index_markdown(baselines: list[Baseline]) -> str:
    """Format a series index from multiple baselines."""
    total_words = sum(b.total_words for b in baselines)
    completed = len([b for b in baselines if b.total_words > 0])

    md = f"""# Series - BASELINE SERIES INDEX

**Total Books**: {len(baselines)}
**Completed Books with Baselines**: {completed}
**Total Word Count**: {total_words:,} words

---

## Source of Truth Hierarchy

1. **Individual Book Baselines** (HIGHEST AUTHORITY)
2. **This Series Index** (SERIES-LEVEL OVERVIEW)
3. **Actual Chapter Files** (ULTIMATE SOURCE)

---

## Book Status Overview

| Book | Title | Words | Chapters | Checksum |
|------|-------|-------|----------|----------|
"""

    for b in sorted(baselines, key=lambda x: x.book_number):
        words = f"{b.total_words:,}" if b.total_words else "-"
        chapters = str(b.chapter_count) if b.chapter_count else "-"
        checksum = f"`{b.checksum}`" if b.checksum else "-"
        md += f"| {b.book_number} | {b.book_title} | {words} | {chapters} | {checksum} |\n"

    md += "\n---\n\n## Seven Keys Tracking\n\n"

    from .config import SEVEN_KEYS
    for key in SEVEN_KEYS:
        md += f"### {key}\n\n"
        books_with_key = [b for b in baselines if key in b.seven_keys]
        if books_with_key:
            for b in books_with_key:
                md += f"- **Book {b.book_number} ({b.book_title})**: Mentioned\n"
        else:
            md += "- No baseline mentions yet\n"
        md += "\n"

    md += "---\n\n## Major Characters Across Series\n\n"
    for b in sorted(baselines, key=lambda x: x.book_number):
        if b.major_characters:
            md += f"### Book {b.book_number}: {b.book_title}\n"
            for char, count in b.major_characters[:5]:
                md += f"- {char} ({count} mentions)\n"
            md += "\n"

    return md


def format_diff_results(diffs: list[DiffResult]) -> str:
    """Format diff results as markdown."""
    if not diffs:
        return "No differences found between baselines.\n"

    md = "# Baseline Diff Report\n\n"

    added = [d for d in diffs if d.change_type == "added"]
    removed = [d for d in diffs if d.change_type == "removed"]
    modified = [d for d in diffs if d.change_type == "modified"]

    if modified:
        md += "## Modified\n\n"
        for d in modified:
            md += f"- **{d.field}**: `{d.old_value}` -> `{d.new_value}`\n"
        md += "\n"

    if added:
        md += "## Added\n\n"
        for d in added:
            md += f"- **{d.field}**: {d.new_value}\n"
        md += "\n"

    if removed:
        md += "## Removed\n\n"
        for d in removed:
            md += f"- **{d.field}**: {d.old_value}\n"
        md += "\n"

    return md


def format_validation_results(results: list[ValidationResult]) -> str:
    """Format validation results as a report."""
    passed = [r for r in results if r.passed]
    failed = [r for r in results if not r.passed]

    md = f"# Validation Report\n\n"
    md += f"**Passed**: {len(passed)} | **Failed**: {len(failed)} | **Total**: {len(results)}\n\n"

    if failed:
        md += "## Issues Found\n\n"
        by_category: dict[str, list[ValidationResult]] = {}
        for r in failed:
            by_category.setdefault(r.category, []).append(r)

        for category, items in sorted(by_category.items()):
            md += f"### {category.title()}\n\n"
            for item in items:
                md += f"- {item.message}\n"
            md += "\n"

    if passed:
        md += "## Passed Checks\n\n"
        for r in passed:
            md += f"- {r.message}\n"

    return md
