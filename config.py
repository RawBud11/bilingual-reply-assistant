"""Settings in one place: model, files, categories, escalation table, search.

Puentara is a fictional company used for this demo.
"""

from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent

# --- Claude API -------------------------------------------------------------
# Used when ANTHROPIC_MODEL is not set in .env. A small, fast model is enough
# to rewrite a help article into a short reply.
DEFAULT_MODEL = "claude-haiku-5-5"
AI_TIMEOUT_SECONDS = 30
AI_MAX_TOKENS = 700
# Drafts below this confidence are not trusted: the ticket goes to review.
CONFIDENCE_THRESHOLD = 0.7

PROMPT_FILE = PROJECT_DIR / "prompts" / "draft_system.txt"
FIXTURES_FILE = PROJECT_DIR / "fixtures" / "ai_drafts.json"
KB_DIR = PROJECT_DIR / "kb"
DATA_DIR = PROJECT_DIR / "data"

# --- Input columns (same aliases as bilingual-ticket-triage) ----------------
# Each field accepts several header names, so a Zendesk or Freshdesk CSV
# export works without renaming columns.
COLUMN_ALIASES = {
    "ticket_id": ["ticket_id", "id", "ticket id", "ticket number"],
    "subject": ["subject", "title"],
    "body": ["body", "description", "message", "text"],
}

# --- Languages --------------------------------------------------------------
# A ticket that mixes English and Spanish gets a reply in this language,
# unless --reply-lang says otherwise.
MIXED_REPLY_LANGUAGE = "es"

# --- Categories and escalation (copied from bilingual-ticket-triage) --------
CATEGORIES = [
    "account_access",
    "identity_verification",
    "card_lost_stolen",
    "transfer_failed_pending",
    "charge_dispute",
    "fees",
    "tax_forms",
    "app_bug",
    "general_question",
]

# Escalation table. One row per category:
#   default urgency, queue, needs_human
ROUTING = {
    "card_lost_stolen":        ("urgent", "fraud_security", True),
    "charge_dispute":          ("high",   "disputes",       True),
    "account_access":          ("high",   "account_access", True),
    "identity_verification":   ("high",   "account_access", True),
    "transfer_failed_pending": ("high",   "payments",       True),
    "fees":                    ("normal", "billing_tax",    True),
    "tax_forms":               ("normal", "billing_tax",    True),  # no tax advice
    "app_bug":                 ("normal", "tech_support",   False),
    "general_question":        ("low",    "general",        False),
}

# Minimum urgency per category (copied from #4). Here "urgent" means the AI
# is never called: the agent gets the fixed holding reply instead.
CATEGORY_URGENCY_FLOOR = {
    "card_lost_stolen": "urgent",
    "charge_dispute": "high",
    "account_access": "high",
    "identity_verification": "high",
    "transfer_failed_pending": "high",
}

# --- Keyword search (BM25) --------------------------------------------------
SEARCH_TOP_K = 2
# BM25 scores are not percentages. With 8 articles, one word that appears in
# only one article scores about 1.8, so 1.5 means "at least one fairly
# specific word in common". Below it: "no article found", ticket to review.
SEARCH_MIN_SCORE = 1.5
BM25_K1 = 1.5
BM25_B = 0.75
