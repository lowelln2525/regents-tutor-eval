"""Settings for the Regents tutor eval.

Change values here, not inside the scripts. Every script reads this file.
"""

from pathlib import Path

# --- Models -----------------------------------------------------------------
# Check current model names at https://platform.claude.com/docs/en/models/overview
TUTOR_MODEL = "claude-sonnet-5-5"   # plays the tutor
GRADER_MODEL = "claude-opus-5-5"    # scores each conversation (Phase 7)
CHECK_MODEL = "claude-sonnet-5-5"   # solves each item cold in check_items.py

# Longest reply allowed from each model, in tokens (about 3/4 of a word each)
MAX_TOKENS_TUTOR = 2000  # raised from 600: long replies were cut off mid-sentence
MAX_TOKENS_GRADER = 1500
MAX_TOKENS_CHECK = 1500

# --- Prices, for the cost estimate each script prints -------------------------
# US dollars per million tokens: (input, output).
# Source: https://platform.claude.com/docs/en/about-claude/pricing (checked Dec 2026)
PRICES = {
    "claude-sonnet-5-5": (2.00, 10.00),
    "claude-opus-5-5": (4.00, 20.00),
}

# --- Folders and files --------------------------------------------------------
REPO_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = REPO_ROOT / "data"
PROMPTS_DIR = REPO_ROOT / "prompts"
RESULTS_DIR = REPO_ROOT / "results"

ITEMS_FILE = DATA_DIR / "items.jsonl"
SCENARIOS_FILE = DATA_DIR / "scenarios.jsonl"
CASES_FILE = DATA_DIR / "cases.jsonl"
TRANSCRIPTS_DIR = RESULTS_DIR / "transcripts"
ERROR_LOG = RESULTS_DIR / "errors.log"

# The Anthropic Python SDK needs Python 3.10 or newer
MIN_PYTHON = (3, 10)
