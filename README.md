# series-framework

Generate and manage series framework documents for a 12-book intellectual historical thriller series.

## Install

```bash
pip install -e ".[dev]"
```

## Commands

```bash
# Initialize a new book's reference structure
series-framework init --book-number 3 --title "The First Key" --era "Bronze Age"

# Generate/update series bible documents (requires ANTHROPIC_API_KEY)
series-framework bible --type timeline --source-dir ./manuscript --output timeline.md

# Generate a book baseline
series-framework baseline --manuscript ./manuscript/chapters --output BOOK_BASELINE.md

# Generate series cross-reference index
series-framework index --series-dir ./plague_novel --output SERIES_INDEX.md

# Validate framework completeness
series-framework validate --book-dir ./book_3_first_key

# Compare two baselines
series-framework diff baseline_v1.md baseline_v2.md
```

## Environment Variables

- `ANTHROPIC_API_KEY` - Required for `bible` command (Claude API)
