"""Draft a reply for one ticket, in this order:

mask -> language -> rules -> urgent check -> search articles -> draft -> guardrails -> needs_human

Statuses:
  escalate      urgent case: fixed holding reply, the AI is never called
  needs_review  no draft (other language, no article, or no usable AI answer)
  blocked       a draft exists but failed a guardrail; never marked ready
  ready         a draft an agent can review, edit and send
"""

import config

from .ai import AIError, build_request, parse_draft
from .guardrails import check_draft
from .holding import holding_reply, is_urgent
from .language import detect_language
from .mask import mask_sensitive
from .rules import apply_rules
from .strings import t

HUMAN_CATEGORIES = {c for c, (_, _, human) in config.ROUTING.items() if human}


def reply_language(language, override=None):
    """Customers get a reply in their language. Mixed EN/ES uses the config
    default unless --reply-lang overrides it. "other" falls back to English
    (only used for the holding reply; other tickets get no draft)."""
    if language in ("en", "es"):
        return language
    if language == "mixed":
        return override or config.MIXED_REPLY_LANGUAGE
    return "en"


def pick_category(rule, top_article):
    """Rules first. If they cannot decide, the best article's category. Then
    general_question. Returns (category, decided_by)."""
    if rule.category:
        return rule.category, "rules"
    if top_article is not None:
        return top_article.category, "article"
    if rule.candidates:
        return rule.candidates[0], "rules"
    return "general_question", "default"


def template_draft(article, reply_lang):
    """Demo mode without a fixture: the article's short answer in a greeting."""
    return t(reply_lang, "template_draft").format(answer=article.short_answer,
                                                  cite=f"[{article.id}]")


def add_tax_disclaimer(draft, reply_lang):
    disclaimer = t(reply_lang, "tax_disclaimer")
    return draft if draft.rstrip().endswith(disclaimer) else f"{draft.rstrip()}\n\n{disclaimer}"


def draft_ticket(ticket, client, indexes, model=config.DEFAULT_MODEL, reply_lang_override=None,
                 threshold=config.CONFIDENCE_THRESHOLD):
    """Return a dict with everything the CLI and the review page show.

    ticket:  dict with ticket_id, subject, body.
    client:  anything with complete(request) -> text (see ai.py).
    indexes: {"en": Index, "es": Index} from retrieve.build_indexes().
    """
    subject, masked_a = mask_sensitive(ticket.get("subject", ""))
    body, masked_b = mask_sensitive(ticket.get("body", ""))
    text = f"{subject}\n{body}"
    language = detect_language(text)
    lang = reply_language(language, reply_lang_override)
    rule = apply_rules(text)
    result = {
        "ticket_id": ticket["ticket_id"], "subject": subject, "body": body,
        "masked": masked_a + masked_b, "language": language, "reply_lang": lang,
        "category": "", "decided_by": "", "articles": [], "draft": "", "source": "",
        "status": "", "reason": "", "detail": "", "findings": [], "needs_human": True,
    }

    # 1. Urgent: a person handles it now. The AI is never called.
    if is_urgent(rule):
        result.update(category=rule.category, decided_by="rules", status="escalate",
                      reason="urgent", detail=rule.matched, draft=holding_reply(lang),
                      source="holding")
        return result

    # 2. Only English and Spanish get a draft.
    if language == "other":
        category, decided_by = pick_category(rule, None)
        result.update(category=category, decided_by=decided_by, status="needs_review",
                      reason="other_language")
        return result

    # 3. Search the help articles in the reply language.
    found = indexes[lang].search(f"{subject} {body}")
    articles = [a for a, _ in found]
    category, decided_by = pick_category(rule, articles[0] if articles else None)
    # Defense in depth: money, disputes, access and tax categories always need
    # a person, also when the urgent rules missed the ticket.
    needs_human = category in HUMAN_CATEGORIES or any(c in HUMAN_CATEGORIES for c in rule.candidates)
    result.update(category=category, decided_by=decided_by, needs_human=needs_human,
                  articles=[(a.id, a.title, round(s, 2)) for a, s in found])
    if not articles:
        result.update(status="needs_review", reason="no_article", needs_human=True)
        return result

    # 4. Draft: AI (live or fixture), or a template when demo mode has no fixture.
    request = build_request(ticket["ticket_id"], subject, body, articles, lang, model)
    try:
        answer = parse_draft(client.complete(request), [a.id for a in articles], threshold)
        draft, source = answer["reply"], client.source_for(request)
    except AIError as error:
        if error.fatal:
            raise
        if error.code != "no_fixture":
            result.update(status="needs_review", reason="ai_problem", detail=error.code,
                          needs_human=True)
            return result
        draft, source = template_draft(articles[0], lang), "template"

    if category == "tax_forms":
        draft = add_tax_disclaimer(draft, lang)

    # 5. Guardrails: a blocked draft is shown with the reason, never as ready.
    findings = check_draft(draft)
    result.update(draft=draft, source=source, findings=findings)
    if findings:
        result.update(status="blocked", reason=findings[0]["kind"], detail=findings[0]["match"],
                      needs_human=True)
    else:
        result["status"] = "ready"
    return result
