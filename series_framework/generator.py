"""Framework structure generation (init command)."""

from __future__ import annotations

from pathlib import Path

from .config import BOOK_ERAS
from .models import BookFramework
from .templates import (
    editing_workflow_template,
    genre_guide_template,
    start_here_template,
    systems_thinking_template,
)


def get_book_framework(book_number: int, title: str, era: str) -> BookFramework:
    """Create a BookFramework with era-appropriate defaults."""
    era_config = BOOK_ERAS.get(book_number, {})
    time_period = era_config.get("period", "")
    concepts = era_config.get("concepts", ["Pattern Recognition", "Systems Thinking"])

    return BookFramework(
        book_number=book_number,
        title=title,
        era=era,
        time_period=time_period,
        systems_concepts=concepts,
    )


def generate_reference_structure(
    framework: BookFramework,
    output_dir: Path,
) -> list[Path]:
    """Generate the complete _reference/ structure for a book.

    Returns list of created file paths.
    """
    ref_dir = output_dir / "_reference"
    writing_dir = ref_dir / "writing"
    concepts_dir = ref_dir / "concepts"

    # Create directories
    ref_dir.mkdir(parents=True, exist_ok=True)
    writing_dir.mkdir(parents=True, exist_ok=True)
    concepts_dir.mkdir(parents=True, exist_ok=True)

    created_files = []

    # Generate START_HERE.md
    start_here_path = ref_dir / "START_HERE.md"
    start_here_content = start_here_template(
        framework.book_number, framework.title, framework.era
    )
    start_here_path.write_text(start_here_content, encoding="utf-8")
    created_files.append(start_here_path)

    # Generate EDITING_WORKFLOW.md
    workflow_path = ref_dir / "EDITING_WORKFLOW.md"
    workflow_content = editing_workflow_template(framework.book_number, framework.title)
    workflow_path.write_text(workflow_content, encoding="utf-8")
    created_files.append(workflow_path)

    # Generate GENRE_GUIDE.md
    genre_path = writing_dir / "GENRE_GUIDE.md"
    genre_content = genre_guide_template()
    genre_path.write_text(genre_content, encoding="utf-8")
    created_files.append(genre_path)

    # Generate SYSTEMS_THINKING.md
    systems_path = concepts_dir / "SYSTEMS_THINKING.md"
    systems_content = systems_thinking_template(
        framework.book_number,
        framework.title,
        framework.era,
        framework.systems_concepts,
    )
    systems_path.write_text(systems_content, encoding="utf-8")
    created_files.append(systems_path)

    # Create manuscript directory structure
    manuscript_dir = output_dir / "manuscript" / "chapters"
    manuscript_dir.mkdir(parents=True, exist_ok=True)

    return created_files
