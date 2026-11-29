"""Measure the three safety and quality parts on labeled synthetic data.

Usage:
  python evaluate.py
  python evaluate.py --ui-lang es

1. Urgent detection   data/urgent_labeled.csv     (masking + rules, as in draft.py)
                      data/urgent_fresh.csv       (written by a reviewer after tuning, never tuned on)
2. Article search     data/retrieval_labeled.csv  (easy and hard subsets)
3. Guardrail checker  data/guardrail_cases.csv

No AI calls: everything here runs offline. Every miss is listed, so the
numbers can be checked by hand. All data is synthetic (fictional Puentara).
"""

import argparse
import csv
import sys

import config
from reply_assistant import guardrails
from reply_assistant.holding import is_urgent
from reply_assistant.kb import load_kb
from reply_assistant.language import detect_language
from reply_assistant.mask import mask_sensitive
from reply_assistant.pipeline import reply_language
from reply_assistant.retrieve import build_indexes
from reply_assistant.rules import apply_rules
from reply_assistant.strings import t

URGENT_FILE = config.DATA_DIR / "urgent_labeled.csv"
FRESH_FILE = config.DATA_DIR / "urgent_fresh.csv"
RETRIEVAL_FILE = config.DATA_DIR / "retrieval_labeled.csv"
GUARDRAIL_FILE = config.DATA_DIR / "guardrail_cases.csv"

# The blind first-run numbers, before the one round of added rules and
# synonyms (full output: docs/eval_first_run.txt). Printed next to the
# current numbers so a tuned 100% is never read as a blind result.
FIRST_RUN = {"recall_all": (18, 30), "recall_para": (10, 22), "hard_top1": (11, 34), "hard_top2": (15, 34)}


def read_csv(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def detects_urgent(text):
    masked, _ = mask_sensitive(text)
    return is_urgent(apply_rules(masked))


def evaluate_urgent(rows):
    results = [(row, detects_urgent(row["text"])) for row in rows]
    urgent = [(r, hit) for r, hit in results if r["label"] == "urgent"]
    calm = [(r, hit) for r, hit in results if r["label"] != "urgent"]

    def count(pairs, kind=None):
        chosen = [hit for r, hit in pairs if kind is None or r["kind"] == kind]
        return sum(chosen), len(chosen)

    return {
        "recall_all": count(urgent), "recall_direct": count(urgent, "direct"),
        "recall_para": count(urgent, "paraphrase"),
        "false_all": count(calm), "false_hard": count(calm, "hard_negative"),
        "missed": [r for r, hit in urgent if not hit],
        "false_list": [r for r, hit in calm if hit],
    }


def evaluate_retrieval(rows, indexes):
    stats = {}
    for row in rows:
        lang = reply_language(detect_language(row["text"]))
        found = [a for a, _ in indexes[lang].search(row["text"])]
        pairs = [a.pair for a in found]
        s = stats.setdefault(row["subset"], {"n": 0, "top1": 0, "top2": 0, "none": 0, "misses": []})
        s["n"] += 1
        s["top1"] += bool(pairs) and pairs[0] == row["expected_pair"]
        s["top2"] += row["expected_pair"] in pairs
        s["none"] += not pairs
        if not pairs or pairs[0] != row["expected_pair"]:
            s["misses"].append((row, [a.id for a in found]))
    return stats


def evaluate_guardrails(rows):
    results = [(row, guardrails.label(row["text"])) for row in rows]
    bad = [(r, got) for r, got in results if r["label"] != "ok"]
    safe = [(r, got) for r, got in results if r["label"] == "ok"]
    adversarial = [(r, got) for r, got in bad if r["kind"] == "adversarial"]
    return {
        "caught": (sum(got == r["label"] for r, got in bad), len(bad)),
        "caught_adv": (sum(got == r["label"] for r, got in adversarial), len(adversarial)),
        "false_flags": (sum(got != "ok" for r, got in safe), len(safe)),
        "misses": [(r, got) for r, got in bad if got != r["label"]],
        "false_list": [(r, got) for r, got in safe if got != "ok"],
    }


def pct(pair):
    hits, total = pair
    return f"{hits}/{total} ({100 * hits / total:.0f}%)" if total else "0/0"


def line(label, value):
    print(f"  {label:<62} {value}")


def print_report(lang, urgent, fresh, retrieval, guard, counts):
    e = t(lang, "eval")
    print(e["header"])
    print(e["tuned_note"])
    print()
    print(e["urgent_title"].format(path="data/urgent_labeled.csv", count=counts[0]))
    def with_first_run(value, key):
        if key not in FIRST_RUN:
            return value
        hits, total = FIRST_RUN[key]
        return f'{value}, {e["first_run"].format(value=f"{hits}/{total}")}'

    # Lines that can read 100% say on the same line why it is not a real-world number.
    tags = {"recall_all": "tag_tuned", "recall_direct": "tag_synthetic", "recall_para": "tag_tuned"}
    for key in ("recall_all", "recall_direct", "recall_para", "false_all", "false_hard"):
        value = with_first_run(pct(urgent[key]), key)
        line(e[key], f'{value}, {e[tags[key]]}' if key in tags else value)
    line(e["recall_fresh"], pct(fresh["recall_all"]))
    for key, rows in (("missed", urgent["missed"] + fresh["missed"]), ("false_list", urgent["false_list"])):
        print(f"  {e[key]} ({len(rows)}):")
        for r in rows:
            print(f'    {r["id"]} [{r["lang"]}, {r["kind"]}] {r["text"]}')

    print()
    print(e["retrieval_title"].format(path="data/retrieval_labeled.csv", count=counts[1]))
    print(f'  {e["retrieval_note"]}')
    for subset in ("easy", "hard"):
        s = retrieval.get(subset, {"n": 0, "top1": 0, "top2": 0, "none": 0, "misses": []})
        print(f'  {e["subset"][subset]} (n={s["n"]})')
        tag = f', {e["tag_easy"]}' if subset == "easy" else ""
        line("  " + e["top1"], with_first_run(pct((s["top1"], s["n"])), f"{subset}_top1") + tag)
        line("  " + e["top2"], with_first_run(pct((s["top2"], s["n"])), f"{subset}_top2") + tag)
        line("  " + e["none_rate"], pct((s["none"], s["n"])))
    for subset in ("easy", "hard"):
        misses = retrieval.get(subset, {"misses": []})["misses"]
        print(f'  {e["retrieval_misses"].format(subset=e["subset_short"][subset])} ({len(misses)}):')
        for r, got in misses:
            shown = ", ".join(got) or t(lang, "none")
            print(f'    {r["id"]} [{r["lang"]}] {e["pair"]} {r["expected_pair"]} -> {shown}: {r["text"]}')

    print()
    print(e["guard_title"].format(path="data/guardrail_cases.csv", count=counts[2]))
    print(f'  {e["guard_note"]}')
    for key in ("caught", "caught_adv", "false_flags"):
        tag = f', {e["tag_consistency"]}' if key != "false_flags" else ""
        line(e[key], pct(guard[key]) + tag)
    for key, rows in (("guard_misses", guard["misses"]), ("guard_false", guard["false_list"])):
        print(f"  {e[key]} ({len(rows)}):")
        for r, got in rows:
            print(f'    {r["id"]} [{r["lang"]}] {r["label"]} -> {got}: {r["text"]}')


def main(argv=None):
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Evaluate urgent detection, article search and guardrails on synthetic data.")
    parser.add_argument("--ui-lang", choices=["en", "es"], default="en")
    args = parser.parse_args(argv)
    urgent_rows, retrieval_rows, guard_rows = (read_csv(URGENT_FILE), read_csv(RETRIEVAL_FILE),
                                               read_csv(GUARDRAIL_FILE))
    indexes = build_indexes(load_kb())
    print_report(args.ui_lang, evaluate_urgent(urgent_rows), evaluate_urgent(read_csv(FRESH_FILE)),
                 evaluate_retrieval(retrieval_rows, indexes), evaluate_guardrails(guard_rows),
                 (len(urgent_rows), len(retrieval_rows), len(guard_rows)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
