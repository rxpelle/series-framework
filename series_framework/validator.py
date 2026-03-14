"""Framework validation logic."""

from __future__ import annotations

from datetime import datetime, timedelta
from pathlib import Path

from .config import EXPECTED_BIBLE_FILES, EXPECTED_REFERENCE_FILES
from .models import ValidationResult


def validate_reference_structure(book_dir: Path) -> list[ValidationResult]:
    """Check that all expected reference files exist."""
    results = []

    for rel_path in EXPECTED_REFERENCE_FILES:
        full_path = book_dir / rel_path
        if full_path.exists():
            results.append(ValidationResult(
                passed=True,
                category="reference",
                message=f"Found: {rel_path}",
                file_path=str(full_path),
            ))
        else:
            results.append(ValidationResult(
                passed=False,
                category="reference",
                message=f"Missing: {rel_path}",
                file_path=str(full_path),
            ))

    return results


def validate_baseline(book_dir: Path) -> list[ValidationResult]:
    """Check baseline existence and freshness."""
    results = []
    baseline_path = book_dir / "BOOK_BASELINE.md"

    if not baseline_path.exists():
        results.append(ValidationResult(
            passed=False,
            category="baseline",
            message="Missing BOOK_BASELINE.md - run: series-framework baseline",
            file_path=str(baseline_path),
        ))
        return results

    results.append(ValidationResult(
        passed=True,
        category="baseline",
        message="Found BOOK_BASELINE.md",
        file_path=str(baseline_path),
    ))

    # Check freshness
    mtime = datetime.fromtimestamp(baseline_path.stat().st_mtime)
    age = datetime.now() - mtime
    if age > timedelta(days=7):
        results.append(ValidationResult(
            passed=False,
            category="baseline",
            message=f"Baseline is {age.days} days old (>7 days) - consider regenerating",
            file_path=str(baseline_path),
        ))
    else:
        results.append(ValidationResult(
            passed=True,
            category="baseline",
            message=f"Baseline is {age.days} days old (fresh)",
            file_path=str(baseline_path),
        ))

    # Check if manuscript chapters exist and are newer than baseline
    chapters_dir = book_dir / "manuscript" / "chapters"
    if chapters_dir.exists():
        chapter_files = list(chapters_dir.glob("*.md"))
        if chapter_files:
            newest_chapter = max(f.stat().st_mtime for f in chapter_files)
            if newest_chapter > baseline_path.stat().st_mtime:
                results.append(ValidationResult(
                    passed=False,
                    category="baseline",
                    message="Chapters modified after baseline - regenerate baseline",
                ))
            else:
                results.append(ValidationResult(
                    passed=True,
                    category="baseline",
                    message="Baseline is up-to-date with chapters",
                ))

    return results


def validate_manuscript(book_dir: Path) -> list[ValidationResult]:
    """Check manuscript structure."""
    results = []
    chapters_dir = book_dir / "manuscript" / "chapters"

    if not chapters_dir.exists():
        results.append(ValidationResult(
            passed=False,
            category="manuscript",
            message="Missing manuscript/chapters/ directory",
            file_path=str(chapters_dir),
        ))
        return results

    chapter_files = list(chapters_dir.glob("*.md"))
    if not chapter_files:
        results.append(ValidationResult(
            passed=False,
            category="manuscript",
            message="No chapter files found in manuscript/chapters/",
            file_path=str(chapters_dir),
        ))
    else:
        results.append(ValidationResult(
            passed=True,
            category="manuscript",
            message=f"Found {len(chapter_files)} chapter files",
            file_path=str(chapters_dir),
        ))

    return results


def validate_series_bibles(series_dir: Path) -> list[ValidationResult]:
    """Check series bible files at the series level."""
    results = []

    for bible_file in EXPECTED_BIBLE_FILES:
        full_path = series_dir / bible_file
        if full_path.exists():
            results.append(ValidationResult(
                passed=True,
                category="bible",
                message=f"Found: {bible_file}",
                file_path=str(full_path),
            ))
        else:
            results.append(ValidationResult(
                passed=False,
                category="bible",
                message=f"Missing: {bible_file}",
                file_path=str(full_path),
            ))

    return results


def validate_book(book_dir: Path) -> list[ValidationResult]:
    """Run all validation checks on a book directory."""
    all_results = []
    all_results.extend(validate_reference_structure(book_dir))
    all_results.extend(validate_baseline(book_dir))
    all_results.extend(validate_manuscript(book_dir))

    # Check if we're in a series directory (parent has SERIES_BIBLE files)
    parent = book_dir.parent
    if any((parent / f).exists() for f in EXPECTED_BIBLE_FILES):
        all_results.extend(validate_series_bibles(parent))

    return all_results
