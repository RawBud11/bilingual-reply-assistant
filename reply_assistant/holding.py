"""Urgent tickets: decide which ones never reach the AI, and what the agent gets.

Urgent means lost or stolen card, fraud wording, a charge the customer does
not recognize, or someone else in the account (the urgent rules copied from
bilingual-ticket-triage). For these the AI is never called: the agent gets a
fixed holding reply marked ESCALATE. The holding text is in strings.py, so it
can be changed (or translated) without touching this logic.
"""

import config

from .strings import t


def is_urgent(rule_result):
    """True when the rules found an urgent case (rule floor or category floor)."""
    if rule_result.floor == "urgent":
        return True
    return config.CATEGORY_URGENCY_FLOOR.get(rule_result.category) == "urgent"


def holding_reply(reply_lang):
    """The fixed holding reply in the customer's language ("en" or "es")."""
    return t(reply_lang, "holding_reply")
