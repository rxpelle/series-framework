"""Template strings for generating reference documents."""

from __future__ import annotations


def start_here_template(book_number: int, title: str, era: str) -> str:
    """Generate START_HERE.md content."""
    return f"""# Book {book_number}: {title} - START HERE
**Quick Reference Guide for Every New Session**

---

## Quick Start

### Just Tell Claude What You Want

**No need to memorize file paths.** Just say:

```
"Let's work on Book {book_number}"
"I want to edit Book {book_number}, Chapter 3"
"Help me with {title}"
```

Claude will automatically:
- Load the series index
- Find your book's manuscript or baseline
- Read relevant context based on your request

---

## Manual File Reading (Optional)

### For EVERY New Session:
1. **Read this file** (you're doing it!)
2. **Read:** `BOOK_BASELINE.md` - Current state of this book
3. **Check date:** Is the baseline recent? If >7 days old during active work, regenerate

### Before Editing:
4. **Read:** The specific chapter files you'll be working on
5. **Check:** Series bible docs if working on cross-book continuity
6. **Verify:** Character names, timeline dates, Seven Keys status

---

## Book {book_number} Details

- **Title**: {title}
- **Era**: {era}
- **Series**: The Architecture of Survival (Book {book_number} of 12)

---

## Reference Structure

```
book_{book_number}_{title.lower().replace(' ', '_')}/
├── _reference/
│   ├── START_HERE.md              <- This file
│   ├── EDITING_WORKFLOW.md        <- Step-by-step editing guide
│   ├── writing/
│   │   └── GENRE_GUIDE.md        <- Intellectual historical thriller guide
│   └── concepts/
│       └── SYSTEMS_THINKING.md   <- Systems concepts for this era
├── manuscript/
│   └── chapters/                  <- Actual chapter files
└── BOOK_BASELINE.md              <- Auto-generated canonical state
```

---

## Source of Truth Hierarchy

1. **BOOK_BASELINE.md** (highest authority for this book)
2. **Actual chapter files** (ultimate source if baseline seems wrong)
3. **Series Bible files** (for cross-book continuity)
4. **This reference folder** (for workflow and genre guidance)

**DO NOT TRUST**: Old outline files, summary documents without checksums, memory from previous sessions.

---

## Regenerating the Baseline

```bash
series-framework baseline --manuscript manuscript/chapters --output BOOK_BASELINE.md
```

Or from the series root:
```bash
series-framework index --series-dir . --output BASELINE_SERIES_INDEX.md
```
"""


def editing_workflow_template(book_number: int, title: str) -> str:
    """Generate EDITING_WORKFLOW.md content."""
    return f"""# Book {book_number}: {title} - Editing Workflow
**Step-by-step guide for editing chapters with full context**

---

## Goal

Ensure Claude has complete context before editing, maintains consistency during editing, and updates all references after editing.

---

## Complete Workflow

### Phase 1: Session Initialization (Every Session)

**Your command to Claude:**
```
"Read _reference/START_HERE.md and BOOK_BASELINE.md.
I want to work on Book {book_number} today."
```

**What Claude will do:**
1. Read the master guide and baseline
2. Confirm current status of Book {book_number}
3. Note last update dates

**Estimated time:** 1-2 minutes

---

### Phase 2: Load Book-Specific Context

**Your command to Claude:**
```
"Read BOOK_BASELINE.md, then read chapters [X, Y, Z]
that we'll be editing."
```

**What Claude will do:**
1. Load the book's current canonical state (baseline)
2. Read the specific chapters for detailed context
3. Understand current plot, characters, continuity

**Estimated time:** 2-3 minutes

---

### Phase 3: Reference Check (If Needed)

**If editing involves cross-book continuity:**

Check relevant Series Bible documents:
- **Bloodline questions:** SERIES_BIBLE_bloodline_tracker.md
- **Timeline questions:** SERIES_BIBLE_master_timeline.md
- **Keys locations:** SERIES_BIBLE_seven_keys_tracker.md
- **Network details:** SERIES_BIBLE_network_evolution.md
- **Terms/concepts:** SERIES_BIBLE_terminology_glossary.md

**Estimated time:** 1-2 minutes per reference

---

### Phase 4: Make Your Edits

**Your instruction to Claude:**
```
"Edit Chapter 3 to [specific changes you want]."
```

**Claude's editing rules:**
- Maintain voice consistency with rest of book
- Preserve all continuity anchors (dates, names, key references)
- Flag any changes that might affect other chapters or books
- Keep word count appropriate for the book's pacing

---

### Phase 5: Verify Continuity

After making edits:
```
"Check that the edits in Chapter 3 don't contradict
anything in the baseline or series bible."
```

---

### Phase 6: Update Baseline

After completing edits:
```bash
series-framework baseline --manuscript manuscript/chapters --output BOOK_BASELINE.md
```

---

### Phase 7: Cross-Reference Check

If edits affected series-level elements:
```bash
series-framework validate --book-dir .
```

---

### Phase 8: Session Close

Before ending:
1. Confirm all edited chapters are saved
2. Baseline has been regenerated
3. Note any deferred issues for next session
"""


def genre_guide_template() -> str:
    """Generate GENRE_GUIDE.md content."""
    return """# Comprehensive Editorial Prompt - INTELLECTUAL HISTORICAL THRILLER EDITION

**Genre Priority**: Intellectual Historical Thriller
**Comp Titles**: *The Name of the Rose* (Eco), *Cloud Atlas* (Mitchell), *The Historian* (Kostova), *Foucault's Pendulum* (Eco)
**NOT**: Immersive historical fiction, atmospheric period pieces, sensory-first narratives

---

## CRITICAL UNDERSTANDING: WHAT IS AN INTELLECTUAL HISTORICAL THRILLER?

### Genre Characteristics:
- **Ideas drive plot**: Philosophical debates, epistemological questions, conceptual mysteries
- **Efficient prose**: Sensory detail anchors scenes but doesn't decorate every paragraph
- **Smart pacing**: Moves at thought-speed, not immersion-speed
- **Trust readers**: Complex concepts explained through character understanding, not author hand-holding
- **Historical accuracy serves ideas**: Period details matter, but don't overshadow intellectual content

### What Readers Expect:
- Mind-bending concepts that make them think
- Philosophical depth in character conversations
- Historical details that illuminate ideas (not for their own sake)
- Propulsive pacing despite intellectual content
- Mystery/conspiracy that operates on conceptual level

### What Readers DON'T Expect:
- Exhaustive sensory immersion in every scene
- Over-explaining period details unrelated to plot
- Slow, atmospheric pacing prioritizing "being there"
- Dumbing down complex concepts for mass market

---

## EDITOR PERSONAS - REORDERED BY PRIORITY

All feedback should be filtered through: "Does this serve the intellectual thriller genre, or push it toward immersive historical fiction?"

---

## 1. DEVELOPMENTAL EDITOR (Ideas & Structure)
**Priority**: #1 - Intellectual thrillers live or die on big-picture coherence
**Focus**: Story structure, philosophical coherence, conceptual pacing, idea payoffs

**Questions**:
- Does the philosophical argument track logically across the narrative?
- Do character debates feel authentic to their historical/intellectual context?
- Is pacing appropriate for idea-driven thriller (not action or atmosphere)?
- Are conceptual mysteries properly set up and paid off?
- Does each scene advance the intellectual argument or reveal new information?

---

## 2. ACCESSIBILITY & CLARITY EDITOR (Concept Comprehension)
**Priority**: #2 - Complex ideas must engage, not alienate
**Focus**: Making sophisticated concepts accessible without dumbing down
**Target Reading Level**: 10th Grade (age 15-16)

**Questions**:
- Are technical terms introduced after readers understand the concept?
- Do characters demonstrate ideas before naming them?
- Do abstract concepts have specific, relatable anchors?
- Can readers follow the plot on surface level even if they miss deeper concepts?

---

## 3. LINE EDITOR (Prose Quality)
**Priority**: #3 - Clean, propulsive prose
**Focus**: Sentence-level clarity, rhythm, word choice

**Questions**:
- Is every sentence pulling its weight?
- Are there unnecessary words, phrases, or repetitions?
- Does dialogue sound natural for the era and character?
- Is the prose style consistent within each timeline?

---

## 4. CONTINUITY EDITOR (Series Consistency)
**Priority**: #4 - 12-book series demands rigorous tracking
**Focus**: Cross-book consistency, timeline accuracy, character tracking

**Questions**:
- Do dates, names, and locations match the series bible?
- Are Seven Keys custody chains consistent?
- Do bloodline references match the tracker?
- Are network evolution references accurate?

---

## 5. PACING EDITOR (Momentum)
**Priority**: #5 - Intellectual content must never feel slow
**Focus**: Chapter-level and scene-level momentum

**Questions**:
- Does each chapter end with a reason to keep reading?
- Are information dumps broken up with action or dialogue?
- Does the balance of exposition/action/dialogue serve pacing?

---

## 6. COLD READER (Fresh Eyes)
**Priority**: #6 - Final sanity check
**Focus**: Reader experience, confusion points, satisfaction

**Questions**:
- Would a first-time reader understand what's happening?
- Are there moments of genuine surprise or intellectual delight?
- Does the ending deliver on promises made by the opening?

---

## 7-12. ADDITIONAL SPECIALIST EDITORS

7. **Historical Accuracy Editor** - Period-specific details
8. **Dialogue Editor** - Voice authenticity per character/era
9. **Systems Thinking Editor** - Conceptual framework consistency
10. **Sensitivity Reader** - Cultural representation
11. **Market Positioning Editor** - Commercial viability
12. **Audio/Visual Editor** - Read-aloud quality, scene visualization
"""


def systems_thinking_template(book_number: int, title: str, era: str, concepts: list[str]) -> str:
    """Generate SYSTEMS_THINKING.md content for a specific book."""
    concepts_section = ""
    for i, concept in enumerate(concepts, 1):
        concepts_section += f"""
### {i}. {concept}

**{era} Context:**
- How this concept manifests in the {era} setting
- Historical examples that illustrate the principle
- Connection to the broader series arc

**What Carriers Inherit:**
- Instinctive understanding related to {concept.lower()}

"""

    return f"""# SYSTEMS THINKING: Book {book_number} - {title}

**Era**: {era}
**Core Concepts for This Book**

---

## What Is Systems Thinking in This Series?

**Systems Thinking** = The defensive network's core methodology for preventing civilizational collapse.

### The Fiction Bargain:

**REAL (Anyone Can Learn):**
- Recognizing feedback loops (causes feeding effects feeding causes)
- Seeing interconnections (how systems link together)
- Understanding delays (effects appear generations after causes)
- Identifying leverage points (where small changes create big impact)
- Pattern recognition across time (collapses repeat predictably)

**FICTIONAL (The Boost):**
- Encoding this knowledge in bloodlines (genetic memory)
- Physical keys that unlock/amplify inherited knowledge
- "Perfect carriers" who access it instinctively

**The Key Point:**
> "The METHOD is real and teachable. The ENCODING is the speculative element. The defensive network teaches the method; blood memory just gives some people a head start."

---

## Book {book_number} Systems Concepts

**Systems Thinking Level for Book {book_number}:**
{concepts_section}

---

## Connection to Series Arc

Book {book_number} adds these layers to the reader's cumulative understanding of systems thinking. By this point in the series, readers should grasp the concepts from previous books and see how {title}'s era demonstrates new dimensions.

### Integration Points:
- How do the concepts in this book build on earlier books?
- What new vocabulary or frameworks does this book introduce?
- How do characters in this era articulate systems ideas in period-appropriate language?

---

## Writing Guidelines for Systems Concepts

1. **Show before tell**: Characters should demonstrate systems thinking before naming it
2. **Era-appropriate language**: No modern jargon; translate concepts into period metaphors
3. **Layered revelation**: Surface readers get the plot; attentive readers get the systems lesson
4. **Character-driven**: Systems insights should feel like personal discoveries, not lectures
"""
