"""The read-only review page (output/drafts.html) and the shared reason text.

Static HTML: no server, no JavaScript, no form and no send button. Every
value from a ticket or a draft goes through html.escape, so a ticket that
contains "<script>" shows up as text instead of running.
"""

import html

import config

from .strings import t

STATUS_ORDER = ["escalate", "blocked", "needs_review", "ready"]
STATUS_COLORS = {"escalate": "#b42318", "blocked": "#b54708",
                 "needs_review": "#475467", "ready": "#067647"}

CSS = """
body { font-family: system-ui, -apple-system, "Segoe UI", sans-serif; margin: 0; background: #f2f4f7; color: #101828; }
main { max-width: 900px; margin: 0 auto; padding: 24px; }
.banner { background: #fffaeb; border: 1px solid #fec84b; padding: 12px 16px; border-radius: 8px; }
.card { background: #fff; border: 1px solid #d0d5dd; border-left: 6px solid var(--c); border-radius: 8px; padding: 16px; margin: 16px 0; }
.badge { background: var(--c); color: #fff; font-weight: 700; padding: 2px 8px; border-radius: 4px; font-size: 13px; }
.meta { color: #475467; font-size: 14px; margin: 8px 0; }
.reason { font-weight: 600; }
pre { white-space: pre-wrap; background: #f9fafb; border: 1px solid #eaecf0; padding: 12px; border-radius: 6px; font-family: inherit; }
.footer { color: #b42318; font-size: 13px; font-weight: 600; }
h3 { font-size: 14px; margin: 12px 0 4px; }
"""


def reason_text(result, lang, threshold=config.CONFIDENCE_THRESHOLD):
    """One line that says why a ticket has its status ("" for ready)."""
    reason = result["reason"]
    if not reason:
        return ""
    detail = result["detail"]
    if reason == "ai_problem":
        detail = t(lang, "ai_problems").get(detail, detail).format(threshold=threshold)
    return t(lang, "reasons")[reason].format(detail=detail)


def source_text(result, lang, model=""):
    if not result["source"]:
        return ""
    return t(lang, "sources").get(result["source"], result["source"]).format(model=model)


def counts(results):
    return {status: sum(r["status"] == status for r in results) for status in STATUS_ORDER}


def _card(result, lang, model, threshold):
    e = html.escape
    yes_no = t(lang, "yes") if result["needs_human"] else t(lang, "no")
    category = t(lang, "categories").get(result["category"], result["category"])
    articles = ", ".join(f"{a_id} ({title}, {score})" for a_id, title, score in result["articles"])
    reason = reason_text(result, lang, threshold)
    parts = [
        f'<section class="card" style="--c: {STATUS_COLORS[result["status"]]}">',
        f'<span class="badge">{e(t(lang, "status")[result["status"]])}</span> '
        f'<strong>{e(result["ticket_id"])}</strong>',
        f'<div class="meta">{e(t(lang, "label_language"))}: {e(result["language"])} · '
        f'{e(t(lang, "label_reply_lang"))}: {e(result["reply_lang"])} · '
        f'{e(t(lang, "label_category"))}: {e(category)} · '
        f'{e(t(lang, "label_human"))}: {e(yes_no)}</div>',
        f'<div class="meta">{e(t(lang, "label_articles"))}: {e(articles or t(lang, "none"))}</div>',
    ]
    if reason:
        parts.append(f'<p class="reason">{e(t(lang, "label_reason"))}: {e(reason)}</p>')
    parts.append(f'<h3>{e(t(lang, "label_ticket"))}</h3>')
    parts.append(f'<pre>{e((result["subject"] + chr(10) + result["body"]).strip())}</pre>')
    parts.append(f'<h3>{e(t(lang, "label_draft"))}</h3>')
    if result["draft"]:
        parts.append(f'<div class="meta">{e(t(lang, "label_source"))}: {e(source_text(result, lang, model))}</div>')
        parts.append(f'<pre>{e(result["draft"])}</pre>')
        parts.append(f'<p class="footer">{e(t(lang, "draft_footer"))}</p>')
    else:
        parts.append(f'<p class="meta">{e(t(lang, "page_no_draft"))}</p>')
    parts.append("</section>")
    return "\n".join(parts)


def render_page(results, lang, mode_line="", model="", threshold=config.CONFIDENCE_THRESHOLD):
    """Return the full HTML page as a string. Escalations come first."""
    e = html.escape
    ordered = sorted(results, key=lambda r: STATUS_ORDER.index(r["status"]))
    c = counts(results)
    summary = t(lang, "page_summary").format(total=len(results), **c)
    cards = "\n".join(_card(r, lang, model, threshold) for r in ordered)
    return (
        f'<!DOCTYPE html>\n<html lang="{lang}">\n<head>\n<meta charset="utf-8">\n'
        f"<title>{e(t(lang, 'page_title'))}</title>\n<style>{CSS}</style>\n</head>\n<body>\n<main>\n"
        f"<h1>{e(t(lang, 'page_title'))}</h1>\n"
        f'<p class="banner">{e(t(lang, "page_banner"))}</p>\n'
        f'<p class="meta">{e(mode_line)}</p>\n<p>{e(summary)}</p>\n'
        f"{cards}\n</main>\n</body>\n</html>\n"
    )


def write_page(path, results, lang, mode_line="", model="", threshold=config.CONFIDENCE_THRESHOLD):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(render_page(results, lang, mode_line, model, threshold))
