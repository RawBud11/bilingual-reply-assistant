"""The review page: read-only, escaped, every status visible, EN and ES."""

import re

import pytest

from helpers import INDEXES, FakeAI, ai_draft, ticket
from reply_assistant.ai import AIError
from reply_assistant.pipeline import draft_ticket
from reply_assistant.report import render_page


def sample_results():
    return [
        draft_ticket(ticket("My card was stolen", ticket_id="T1"), FakeAI(AIError("no_fixture")), INDEXES),
        draft_ticket(ticket("My transfer is pending <script>alert(1)</script>", ticket_id="T2"),
                     FakeAI(ai_draft("Hi <b>there</b> [KB-EN-04]")), INDEXES),
        draft_ticket(ticket("My transfer is pending", ticket_id="T3"),
                     FakeAI(ai_draft("Please send us your CVV [KB-EN-04]")), INDEXES),
        draft_ticket(ticket("Bonjour, merci", ticket_id="T4"), FakeAI(AIError("no_fixture")), INDEXES),
    ]


@pytest.mark.parametrize("lang", ["en", "es"])
def test_page_is_read_only(lang):
    page = render_page(sample_results(), lang).lower()
    for forbidden in ("<form", "<button", "<input", "<textarea", "<script", "onclick", "mailto:"):
        assert forbidden not in page


def test_ticket_and_draft_text_is_escaped():
    page = render_page(sample_results(), "en")
    assert "&lt;script&gt;alert(1)&lt;/script&gt;" in page
    assert "Hi &lt;b&gt;there&lt;/b&gt;" in page


@pytest.mark.parametrize("lang,banner,badges", [
    ("en", "Nothing is sent from this page.", ["ESCALATE", "READY FOR REVIEW", "BLOCKED", "NEEDS REVIEW"]),
    ("es", "Desde esta página no se envía nada.", ["ESCALAR", "LISTO PARA REVISAR", "BLOQUEADO", "POR REVISAR"]),
])
def test_banner_and_one_card_per_status(lang, banner, badges):
    page = render_page(sample_results(), lang)
    assert banner in page
    for badge in badges:
        assert f'<span class="badge">{badge}</span>' in page


def test_escalations_come_first_and_drafts_have_the_footer():
    page = render_page(sample_results(), "en")
    order = re.findall(r"<strong>(T\d)</strong>", page)
    assert order == ["T1", "T3", "T4", "T2"]  # escalate, blocked, needs review, ready
    assert page.count("DRAFT, an agent must review before sending.") == 3  # T4 has no draft
