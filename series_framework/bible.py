"""Series bible generation using Claude API."""

from __future__ import annotations

import os
from datetime import datetime
from pathlib import Path

from .config import ANTHROPIC_API_KEY, BIBLE_TYPES, CLAUDE_MODEL
from .models import BibleEntry


def get_client():
    """Get an Anthropic client instance."""
    import anthropic

    api_key = os.environ.get("ANTHROPIC_API_KEY", ANTHROPIC_API_KEY)
    if not api_key:
        raise ValueError(
            "ANTHROPIC_API_KEY environment variable is required for bible generation. "
            "Set it with: export ANTHROPIC_API_KEY=your_key"
        )
    return anthropic.Anthropic(api_key=api_key)


def read_manuscript_files(source_dir: Path) -> str:
    """Read all markdown files from a directory into a single text."""
    if not source_dir.exists():
        raise FileNotFoundError(f"Source directory not found: {source_dir}")

    files = sorted(source_dir.glob("*.md"))
    if not files:
        raise FileNotFoundError(f"No markdown files found in: {source_dir}")

    texts = []
    for f in files:
        with open(f, "r", encoding="utf-8") as fh:
            texts.append(f"--- FILE: {f.name} ---\n{fh.read()}")

    return "\n\n".join(texts)


def build_prompt(bible_type: str, manuscript_text: str) -> str:
    """Build the analysis prompt for a specific bible type."""
    prompts = {
        "timeline": (
            "Analyze this manuscript and extract a chronological timeline of all events. "
            "For each event, provide:\n"
            "- Date (exact or approximate, BCE/CE)\n"
            "- Event description\n"
            "- Characters involved\n"
            "- Location\n"
            "- Significance to the overall series arc\n\n"
            "Format as a markdown document with events in chronological order.\n\n"
            "MANUSCRIPT:\n{text}"
        ),
        "characters": (
            "Analyze this manuscript and create a character database. "
            "For each character, provide:\n"
            "- Full name and any aliases\n"
            "- Time period and era\n"
            "- Role in the story\n"
            "- Key relationships\n"
            "- Character arc summary\n"
            "- First and last appearance (chapter)\n"
            "- Bloodline connection (if any)\n\n"
            "Format as a markdown document organized by significance.\n\n"
            "MANUSCRIPT:\n{text}"
        ),
        "terminology": (
            "Analyze this manuscript and build a terminology glossary. "
            "Extract all specialized terms including:\n"
            "- Series-specific concepts (Seven Keys, defensive network, etc.)\n"
            "- Historical terms and their usage\n"
            "- Systems thinking vocabulary\n"
            "- In-world organizations and groups\n\n"
            "For each term, provide: definition, first usage, context.\n"
            "Format as a markdown glossary.\n\n"
            "MANUSCRIPT:\n{text}"
        ),
        "bloodlines": (
            "Analyze this manuscript and track all bloodline references. "
            "Map the generational chain from earliest ancestor to latest descendant. "
            "For each generation:\n"
            "- Name\n"
            "- Time period\n"
            "- Key traits/abilities\n"
            "- How knowledge was passed\n"
            "- Connection to Seven Keys\n\n"
            "Format as a markdown document with the full chain.\n\n"
            "MANUSCRIPT:\n{text}"
        ),
        "keys": (
            "Analyze this manuscript and track all Seven Keys references. "
            "The Seven Keys are: Pattern Eye, Time Key, Blood Cipher, Memory Matrix, "
            "Network Seed, Synthesis Protocol, Final Key.\n\n"
            "For each key mentioned:\n"
            "- Which key\n"
            "- Current custodian\n"
            "- Location\n"
            "- Status (found/hidden/lost/activated)\n"
            "- Chapter references\n\n"
            "Format as a markdown tracking document.\n\n"
            "MANUSCRIPT:\n{text}"
        ),
        "networks": (
            "Analyze this manuscript and track the defensive network's evolution. "
            "Document:\n"
            "- Network structure in this era\n"
            "- Key members and roles\n"
            "- Communication methods\n"
            "- Threats faced\n"
            "- How the network adapted\n"
            "- Connection to networks in other eras\n\n"
            "Format as a markdown document.\n\n"
            "MANUSCRIPT:\n{text}"
        ),
        "continuity": (
            "Analyze this manuscript for continuity issues. Check:\n"
            "- Internal contradictions (dates, names, facts that don't match)\n"
            "- Timeline inconsistencies\n"
            "- Character behavior inconsistencies\n"
            "- Unresolved plot threads\n"
            "- References that need verification against other books\n\n"
            "Format as a markdown checklist of issues found.\n\n"
            "MANUSCRIPT:\n{text}"
        ),
    }

    if bible_type not in prompts:
        raise ValueError(f"Unknown bible type: {bible_type}. Valid types: {BIBLE_TYPES}")

    return prompts[bible_type].format(text=manuscript_text)


def generate_bible_entry(
    bible_type: str,
    source_dir: Path,
    book_numbers: list[int] | None = None,
) -> BibleEntry:
    """Generate a bible entry by analyzing manuscript text with Claude."""
    manuscript_text = read_manuscript_files(source_dir)
    prompt = build_prompt(bible_type, manuscript_text)

    client = get_client()
    response = client.messages.create(
        model=CLAUDE_MODEL,
        max_tokens=8192,
        messages=[
            {
                "role": "user",
                "content": prompt,
            }
        ],
    )

    content_text = response.content[0].text

    return BibleEntry(
        entry_type=bible_type,
        content={"markdown": content_text},
        source_books=book_numbers or [],
        last_updated=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    )


def format_bible_output(entry: BibleEntry) -> str:
    """Format a BibleEntry into a markdown document."""
    header = f"""# SERIES_BIBLE_{entry.entry_type}

**Type**: {entry.entry_type}
**Last Updated**: {entry.last_updated}
**Source Books**: {', '.join(str(b) for b in entry.source_books) if entry.source_books else 'All'}
**Generated by**: series-framework bible command

---

"""
    return header + entry.content.get("markdown", "")
