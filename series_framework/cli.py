"""CLI interface using Click and Rich."""

from __future__ import annotations

import sys
from pathlib import Path

import click
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from . import __version__
from .baseline import generate_baseline, parse_baseline_file, find_chapter_files
from .bible import generate_bible_entry, format_bible_output
from .config import BIBLE_TYPES, BOOK_ERAS
from .formatters import (
    format_baseline_markdown,
    format_diff_results,
    format_index_markdown,
    format_validation_results,
)
from .generator import generate_reference_structure, get_book_framework
from .models import DiffResult
from .validator import validate_book

console = Console()


@click.group()
@click.version_option(version=__version__)
def main():
    """Series Framework - Generate and manage series framework documents."""
    pass


@main.command()
@click.option("--book-number", type=int, required=True, help="Book number (1-12)")
@click.option("--title", required=True, help="Book title")
@click.option("--era", required=True, help="Historical era")
@click.option("--output-dir", type=click.Path(), default=".", help="Output directory")
def init(book_number: int, title: str, era: str, output_dir: str):
    """Initialize a new book's _reference/ structure."""
    output_path = Path(output_dir)

    if book_number < 1 or book_number > 12:
        console.print("[red]Book number must be between 1 and 12[/red]")
        sys.exit(1)

    framework = get_book_framework(book_number, title, era)

    console.print(Panel(
        f"[bold]Initializing Book {book_number}: {title}[/bold]\n"
        f"Era: {era}\n"
        f"Output: {output_path.resolve()}",
        title="series-framework init",
    ))

    created_files = generate_reference_structure(framework, output_path)

    table = Table(title="Created Files")
    table.add_column("File", style="green")
    table.add_column("Size", justify="right")

    for f in created_files:
        size = f.stat().st_size
        table.add_row(str(f.relative_to(output_path)), f"{size:,} bytes")

    console.print(table)
    console.print(f"\n[green]Created {len(created_files)} reference files.[/green]")


@main.command()
@click.option(
    "--type", "bible_type",
    type=click.Choice(BIBLE_TYPES),
    required=True,
    help="Type of bible document to generate",
)
@click.option("--source-dir", type=click.Path(exists=True), required=True, help="Manuscript directory")
@click.option("--output", type=click.Path(), required=True, help="Output file path")
def bible(bible_type: str, source_dir: str, output: str):
    """Generate/update series bible documents using Claude API."""
    source_path = Path(source_dir)
    output_path = Path(output)

    console.print(Panel(
        f"[bold]Generating {bible_type} bible[/bold]\n"
        f"Source: {source_path.resolve()}\n"
        f"Output: {output_path}",
        title="series-framework bible",
    ))

    with console.status(f"Analyzing manuscript for {bible_type}..."):
        try:
            entry = generate_bible_entry(bible_type, source_path)
            content = format_bible_output(entry)
            output_path.write_text(content, encoding="utf-8")
            console.print(f"[green]Generated: {output_path}[/green]")
        except ValueError as e:
            console.print(f"[red]Error: {e}[/red]")
            sys.exit(1)
        except Exception as e:
            console.print(f"[red]API Error: {e}[/red]")
            sys.exit(1)


@main.command()
@click.option("--manuscript", type=click.Path(exists=True), required=True, help="Manuscript file or chapter directory")
@click.option("--output", type=click.Path(), required=True, help="Output baseline path")
@click.option("--title", default="", help="Book title (auto-detected if not provided)")
@click.option("--book-number", type=int, default=0, help="Book number (auto-detected if not provided)")
def baseline(manuscript: str, output: str, title: str, book_number: int):
    """Generate a book baseline document."""
    manuscript_path = Path(manuscript)
    output_path = Path(output)

    chapter_files = find_chapter_files(manuscript_path)
    console.print(Panel(
        f"[bold]Generating baseline[/bold]\n"
        f"Source: {manuscript_path.resolve()}\n"
        f"Chapters found: {len(chapter_files)}\n"
        f"Output: {output_path}",
        title="series-framework baseline",
    ))

    with console.status("Analyzing chapters..."):
        bl = generate_baseline(manuscript_path, book_title=title, book_number=book_number)
        content = format_baseline_markdown(bl)
        output_path.write_text(content, encoding="utf-8")

    console.print(f"[green]Generated baseline: {output_path}[/green]")
    console.print(f"  Total words: {bl.total_words:,}")
    console.print(f"  Chapters: {bl.chapter_count}")
    console.print(f"  Checksum: {bl.checksum}")


@main.command()
@click.option("--series-dir", type=click.Path(exists=True), required=True, help="Series root directory")
@click.option("--output", type=click.Path(), required=True, help="Output index path")
def index(series_dir: str, output: str):
    """Generate series-level cross-reference index."""
    series_path = Path(series_dir)
    output_path = Path(output)

    console.print(Panel(
        f"[bold]Generating series index[/bold]\n"
        f"Series dir: {series_path.resolve()}\n"
        f"Output: {output_path}",
        title="series-framework index",
    ))

    # Find all book directories with baselines
    book_dirs = sorted([
        d for d in series_path.iterdir()
        if d.is_dir() and d.name.startswith("book_")
    ])

    baselines = []
    for book_dir in book_dirs:
        baseline_path = book_dir / "BOOK_BASELINE.md"
        if baseline_path.exists():
            bl = parse_baseline_file(baseline_path)
            if bl:
                baselines.append(bl)

    content = format_index_markdown(baselines)
    output_path.write_text(content, encoding="utf-8")

    console.print(f"[green]Generated index: {output_path}[/green]")
    console.print(f"  Books found: {len(baselines)}")


@main.command()
@click.option("--book-dir", type=click.Path(exists=True), required=True, help="Book directory to validate")
def validate(book_dir: str):
    """Check framework completeness."""
    book_path = Path(book_dir)

    console.print(Panel(
        f"[bold]Validating framework[/bold]\n"
        f"Book dir: {book_path.resolve()}",
        title="series-framework validate",
    ))

    results = validate_book(book_path)
    report = format_validation_results(results)
    console.print(report)

    passed = sum(1 for r in results if r.passed)
    failed = sum(1 for r in results if not r.passed)

    if failed > 0:
        console.print(f"\n[yellow]{failed} issues found, {passed} checks passed.[/yellow]")
        sys.exit(1)
    else:
        console.print(f"\n[green]All {passed} checks passed.[/green]")


@main.command()
@click.argument("baseline_a", type=click.Path(exists=True))
@click.argument("baseline_b", type=click.Path(exists=True))
def diff(baseline_a: str, baseline_b: str):
    """Compare two baselines for changes."""
    path_a = Path(baseline_a)
    path_b = Path(baseline_b)

    console.print(Panel(
        f"[bold]Comparing baselines[/bold]\n"
        f"A: {path_a}\n"
        f"B: {path_b}",
        title="series-framework diff",
    ))

    bl_a = parse_baseline_file(path_a)
    bl_b = parse_baseline_file(path_b)

    if not bl_a or not bl_b:
        console.print("[red]Could not parse one or both baseline files.[/red]")
        sys.exit(1)

    diffs = compare_baselines(bl_a, bl_b)
    report = format_diff_results(diffs)
    console.print(report)


def compare_baselines(old, new) -> list[DiffResult]:
    """Compare two Baseline objects and return differences."""
    diffs = []

    if old.total_words != new.total_words:
        delta = new.total_words - old.total_words
        sign = "+" if delta > 0 else ""
        diffs.append(DiffResult(
            field="Total Words",
            old_value=f"{old.total_words:,}",
            new_value=f"{new.total_words:,} ({sign}{delta:,})",
            change_type="modified",
        ))

    if old.chapter_count != new.chapter_count:
        diffs.append(DiffResult(
            field="Chapter Count",
            old_value=str(old.chapter_count),
            new_value=str(new.chapter_count),
            change_type="modified",
        ))

    if old.checksum != new.checksum:
        diffs.append(DiffResult(
            field="Checksum",
            old_value=old.checksum,
            new_value=new.checksum,
            change_type="modified",
        ))

    # Compare seven keys
    old_keys = set(old.seven_keys)
    new_keys = set(new.seven_keys)
    for key in new_keys - old_keys:
        diffs.append(DiffResult(
            field=f"Seven Key: {key}",
            old_value="",
            new_value="Added",
            change_type="added",
        ))
    for key in old_keys - new_keys:
        diffs.append(DiffResult(
            field=f"Seven Key: {key}",
            old_value="Removed",
            new_value="",
            change_type="removed",
        ))

    # Compare major characters
    old_chars = {c[0] for c in old.major_characters}
    new_chars = {c[0] for c in new.major_characters}
    for char in new_chars - old_chars:
        diffs.append(DiffResult(
            field=f"Character: {char}",
            old_value="",
            new_value="Added",
            change_type="added",
        ))
    for char in old_chars - new_chars:
        diffs.append(DiffResult(
            field=f"Character: {char}",
            old_value="Removed",
            new_value="",
            change_type="removed",
        ))

    if old.book_title != new.book_title:
        diffs.append(DiffResult(
            field="Title",
            old_value=old.book_title,
            new_value=new.book_title,
            change_type="modified",
        ))

    return diffs


if __name__ == "__main__":
    main()
