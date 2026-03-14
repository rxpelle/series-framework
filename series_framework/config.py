"""Configuration and constants for series-framework."""

import os
from pathlib import Path

# Claude API
ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY", "")
CLAUDE_MODEL = "claude-sonnet-4-20250514"

# Series constants
SERIES_NAME = "The Architecture of Survival"
TOTAL_BOOKS = 12

SEVEN_KEYS = [
    "Pattern Eye",
    "Time Key",
    "Blood Cipher",
    "Memory Matrix",
    "Network Seed",
    "Synthesis Protocol",
    "Final Key",
]

NETWORK_KEYWORDS = ["Network", "Brotherhood", "Order", "Society", "Circle"]

ACTION_KEYWORDS = [
    "discovered", "revealed", "realized", "found", "died",
    "attacked", "escaped", "learned", "understood",
]

# Common words to exclude from character extraction
COMMON_WORDS = {
    "The", "Chapter", "Book", "He", "She", "They", "His", "Her",
    "Their", "This", "That", "But", "And", "For", "Not", "You",
    "All", "Can", "Had", "Has", "Was", "Were", "What", "When",
    "Where", "Who", "With", "From", "Into", "Each", "Which",
    "There", "Then", "Than", "Part", "One", "Two", "Three",
    "Four", "Five", "Six", "Seven", "Eight", "Nine", "Ten",
    "Like", "Just", "Even", "Still", "Back", "Down", "Over",
    "After", "Before", "Between", "Through", "About", "Some",
    "Would", "Could", "Should", "Will", "Been", "Being",
    "Every", "Only", "Other", "More", "Most", "Much", "Many",
    "Such", "Here", "Now", "How", "Why", "Said", "Knew",
    "Thought", "Something", "Nothing", "Everything", "Anything",
    "Yes", "Epilogue", "Prologue", "Appendix",
}

# Book era configurations
BOOK_ERAS = {
    1: {"era": "Medieval England", "period": "1348-1349 CE", "concepts": ["Pattern Recognition", "Feedback Loops"]},
    2: {"era": "Modern Day", "period": "2018 CE", "concepts": ["Systems Dynamics", "Network Theory"]},
    3: {"era": "Bronze Age", "period": "1177 BCE", "concepts": ["Feedback Loops", "Interconnection", "Delays", "Threshold Effects"]},
    4: {"era": "Roman Judea", "period": "30-33 CE", "concepts": ["Emergence", "Self-Organization", "Distributed Networks"]},
    5: {"era": "Late Roman Empire", "period": "354-430 CE", "concepts": ["Resilience", "Adaptation", "Institutional Memory"]},
    6: {"era": "Dark Ages", "period": "793-850 CE", "concepts": ["Redundancy", "Hidden Networks", "Knowledge Preservation"]},
    7: {"era": "Crusades", "period": "1095-1187 CE", "concepts": ["Competing Systems", "Resource Flows", "Alliance Networks"]},
    8: {"era": "Medieval Academy", "period": "1347-1348 CE", "concepts": ["Information Theory", "Signal vs Noise", "Scholarly Networks"]},
    9: {"era": "Reconquista Spain", "period": "1391-1492 CE", "concepts": ["Cultural Systems", "Forced Migration", "Underground Networks"]},
    10: {"era": "Reformation", "period": "1517-1555 CE", "concepts": ["Disruption", "Schism Dynamics", "Print Networks"]},
    11: {"era": "Scientific Revolution", "period": "1609-1666 CE", "concepts": ["Paradigm Shifts", "Empirical Method", "Invisible Colleges"]},
    12: {"era": "Modern Network", "period": "1918-2018 CE", "concepts": ["Global Systems", "Complexity Theory", "Network Collapse"]},
}

# Bible document types
BIBLE_TYPES = [
    "timeline",
    "characters",
    "terminology",
    "bloodlines",
    "keys",
    "networks",
    "continuity",
]

# Expected reference files
EXPECTED_REFERENCE_FILES = [
    "_reference/START_HERE.md",
    "_reference/EDITING_WORKFLOW.md",
    "_reference/writing/GENRE_GUIDE.md",
    "_reference/concepts/SYSTEMS_THINKING.md",
]

# Expected series bible files
EXPECTED_BIBLE_FILES = [
    "SERIES_BIBLE_master_timeline.md",
    "SERIES_BIBLE_bloodline_tracker.md",
    "SERIES_BIBLE_seven_keys_tracker.md",
    "SERIES_BIBLE_network_evolution.md",
    "SERIES_BIBLE_terminology_glossary.md",
    "SERIES_BIBLE_continuity_gaps.md",
    "SERIES_BIBLE_collapse_and_rise.md",
    "SERIES_BIBLE_system_dynamics.md",
]
