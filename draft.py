"""Draft replies to EN/ES support tickets from a help center, for an agent to review.

Usage:
  python draft.py data/sample_tickets.csv --out output/drafts.html
  python draft.py --text "Hola, mi transferencia lleva tres días pendiente. ¿Qué pasa?"
  python draft.py data/sample_tickets.csv --ui-lang es
  python draft.py data/sample_tickets.csv --live            (needs ANTHROPIC_API_KEY in .env)
  python draft.py data/sample_tickets.csv --live --record   (also saves answers to fixtures/)

Nothing is ever sent to a customer: the tool writes drafts and a read-only
review page. An agent copies, edits and sends. Puentara is a fictional company.
"""

import argparse
import csv
import os
import sys
from pathlib import Path

from dotenv import load_dotenv

import config
from reply_assistant.ai import AIError, FixtureClient, LiveClient, RecordingClient
from reply_assistant.kb import load_kb
from reply_assistant.pipeline import draft_ticket
from reply_assistant.report import counts, reason_text, source_text, write_page
from reply_assistant.retrieve import build_indexes
from reply_assistant.strings import t


class UserError(Exception):
    """A problem the user can fix; printed as one line, no stack trace."""


def read_tickets(path, lang):
    """Read the CSV and map its headers to ticket_id, subject and body."""
    if not path.exists():
        raise UserError(t(lang, "file_missing").format(path=path))
    if not path.is_file():
        raise UserError(t(lang, "not_a_file").format(path=path))
    # utf-8-sig reads UTF-8 files, with or without Excel's BOM. Excel's plain
    # "CSV (Comma delimited)" on Windows saves cp1252 instead, so try that next.
    for encoding in ("utf-8-sig", "cp1252"):
        try:
            with open(path, newline="", encoding=encoding) as f:
                reader = csv.DictReader(f)
                rows = list(reader)
                headers = reader.fieldnames or []
            break
        except UnicodeDecodeError:
            continue
    else:
        raise UserError(t(lang, "bad_encoding").format(path=path))
    for number, row in enumerate(rows, start=2):  # row 1 is the header
        if None in row:
            raise UserError(t(lang, "ragged_row").format(row=number, path=path))
    lookup = {h.strip().lower(): h for h in headers}
    column_for = {}
    for field, aliases in config.COLUMN_ALIASES.items():
        found = next((lookup[a] for a in aliases if a in lookup), None)
        if found is None and field in ("ticket_id", "body"):
            raise UserError(t(lang, "missing_column").format(field=field, names=", ".join(aliases)))
        column_for[field] = found
    return [{field: (row.get(col) or "") if col else "" for field, col in column_for.items()}
            for row in rows]


def make_client(args, lang):
    """Pick live or demo mode. Returns (client, model, mode_line)."""
    api_key = os.getenv("ANTHROPIC_API_KEY", "").strip()
    if api_key == "your-key-here":  # the placeholder from .env.example
        api_key = ""
    model = os.getenv("ANTHROPIC_MODEL", "").strip() or config.DEFAULT_MODEL
    if args.record and not args.live:
        raise UserError(t(lang, "record_needs_live"))
    if args.live:
        if not api_key:
            raise UserError(t(lang, "need_key"))
        client = LiveClient(api_key, model)
        return (RecordingClient(client) if args.record else client), model, \
            t(lang, "live_mode").format(model=model)
    mode_line = t(lang, "demo_with_key" if api_key else "demo_no_key")
    return FixtureClient(args.fixtures), model, mode_line


def print_one(result, lang, model):
    """--text: show one ticket in full."""
    category = result["category"]
    yes_no = t(lang, "yes") if result["needs_human"] else t(lang, "no")
    print()
    print(f'{t(lang, "label_language")}: {result["language"]}')
    print(f'{t(lang, "label_category")}: {category} ({t(lang, "categories").get(category, "")})')
    print(f'{t(lang, "label_human")}: {yes_no}')
    print(f'{t(lang, "label_articles")}: {", ".join(a[0] for a in result["articles"]) or t(lang, "none")}')
    print(f'{t(lang, "label_status")}: {t(lang, "status")[result["status"]]}')
    if result["reason"]:
        print(f'{t(lang, "label_reason")}: {reason_text(result, lang)}')
    if result["draft"]:
        print(f'{t(lang, "label_source")}: {source_text(result, lang, model)}')
        print()
        print(f'{t(lang, "label_draft")}:')
        print(result["draft"])
        print()
        print(t(lang, "draft_footer"))


def print_summary(results, lang, in_path, out_path):
    print()
    print(t(lang, "title"))
    print(t(lang, "read").format(count=len(results), path=in_path))
    print()
    header = (f'  {t(lang, "col_ticket"):<7} {t(lang, "col_lang"):<7} '
              f'{t(lang, "col_category"):<24} {t(lang, "col_status"):<19} {t(lang, "col_articles")}')
    print(header)
    for r in results:
        articles = ", ".join(a[0] for a in r["articles"]) or "-"
        print(f'  {r["ticket_id"]:<7} {r["language"]:<7} {r["category"]:<24} '
              f'{t(lang, "status")[r["status"]]:<19} {articles}')
    print()
    print(t(lang, "counts").format(**counts(results)))
    for r in results:
        if r["status"] != "ready":
            print(f'  {r["ticket_id"]} {t(lang, "status")[r["status"]]}: {reason_text(r, lang)}')
    print()
    print(t(lang, "human_count").format(count=sum(r["needs_human"] for r in results),
                                         total=len(results)))
    print(t(lang, "masked_count").format(count=sum(r["masked"] > 0 for r in results)))
    print(t(lang, "open_page").format(path=out_path))


def parse_args(argv):
    parser = argparse.ArgumentParser(
        description="Draft EN/ES replies from a help center for an agent to review "
                    "(demo company Puentara is fictional). Nothing is sent.")
    parser.add_argument("input", type=Path, nargs="?", help="CSV file with tickets")
    parser.add_argument("--text", help="draft a reply for one ticket typed here")
    parser.add_argument("--out", type=Path, default=Path("output/drafts.html"),
                        help="where to write the review page (default: output/drafts.html)")
    parser.add_argument("--ui-lang", choices=["en", "es"], default="en",
                        help="language of the terminal output and review page (default: en)")
    parser.add_argument("--reply-lang", choices=["en", "es"], default=None,
                        help=f"reply language for tickets that mix English and Spanish "
                             f"(default: {config.MIXED_REPLY_LANGUAGE})")
    parser.add_argument("--live", action="store_true",
                        help="call Claude for drafts (needs a key in .env)")
    parser.add_argument("--record", action="store_true",
                        help="with --live: save the real answers to fixtures/ for demo mode")
    parser.add_argument("--fixtures", type=Path, default=config.FIXTURES_FILE, help=argparse.SUPPRESS)
    return parser.parse_args(argv)


def main(argv=None):
    # Windows consoles default to an old code page; force UTF-8 so á, ñ and ¿ print.
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    load_dotenv(config.PROJECT_DIR / ".env")
    args = parse_args(argv)
    lang = args.ui_lang
    try:
        if args.text is not None:
            tickets = [{"ticket_id": "TEXT", "subject": "", "body": args.text}]
        elif args.input is not None:
            # Check the input first, so a bad path fails before the mode line prints.
            tickets = read_tickets(args.input, lang)
        else:
            raise UserError(t(lang, "need_input"))
        client, model, mode_line = make_client(args, lang)
        print(mode_line)
        indexes = build_indexes(load_kb())
        results = [draft_ticket(ticket, client, indexes, model, args.reply_lang)
                   for ticket in tickets]
    except UserError as error:
        print(error, file=sys.stderr)
        return 2
    except AIError as error:  # only fatal ones reach here (bad key, unknown model)
        detail = t(lang, "ai_problems").get(error.code, error.code)
        print(t(lang, "fatal_ai").format(error=detail), file=sys.stderr)
        return 1
    if args.text is not None:
        print_one(results[0], lang, model)
    else:
        try:
            write_page(args.out, results, lang, mode_line, model, config.CONFIDENCE_THRESHOLD)
        except OSError:  # a folder, a read-only file, a file open elsewhere...
            print(t(lang, "cannot_write").format(path=args.out), file=sys.stderr)
            return 2
        print_summary(results, lang, args.input, args.out)
    if isinstance(client, RecordingClient):
        print(t(lang, "recorded").format(count=client.save(args.fixtures), path=args.fixtures))
    return 0


if __name__ == "__main__":
    sys.exit(main())
