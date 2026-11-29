# Notes (build record, known limits, ideas not in scope)

## Masking: emails and phone numbers are masked too
- Masked before rules, search, AI and output: card numbers (13-19 digits), CVV/CVC, one-time
  codes and PINs after a keyword (from #4), plus emails (`[EMAIL MASKED]`) and phone numbers
  (`[PHONE MASKED]`).
- Phones are masked only when they have a phone shape: `(555) 010-0199`, `555-010-0199`,
  `+57 300 000 0000`, `+52 55 0000 0000`, `+1 (555) 010-0199`. Plain digit runs like
  `5550100199` are NOT masked (they could be anything).
- Tested not to touch: `$1,250.00`, `1.250.000 COP`, `2026-10-12`, `12/10/2026`, `#48213`,
  `TR-2026-104433`.
- NOT masked: names, account numbers, IBANs, addresses, passwords typed in plain text, phone
  numbers written as one block of digits.
- Mask tokens stay in English in Spanish tickets (as in #4).

## Evaluation record (synthetic data)
- `data/urgent_labeled.csv` was written before opening #4's `rules.py`.
- The hard rows of `data/retrieval_labeled.csv` (`data/retrieval_hard_handwritten.csv`) were
  written before the 8 articles.
- `data/guardrail_cases.csv` was written before `guardrails.py`, but the checker was then written
  with those sentences in view. Its 100% is a consistency check, not an independent result.
- First run (blind), saved in `docs/eval_first_run.txt`:
  - Urgent recall 18/30 (60%); direct 8/8; paraphrases 10/22 (45%); false escalations 0/14.
  - Search, easy: top-1 48/48. Hard: top-1 11/34 (32%), top-2 15/34 (44%), no article 11/34 (32%).
  - Guardrails: caught 34/34, false flags 0/23.
- One round of changes after the first run, then I stopped (so the numbers are not tuned to perfect):
  - `rules.py`: urgent patterns for fake callers / handing over a code, wallets and bags taken,
    cards "gone", "wasn't me", strange activity, purchases in another city or country, and
    Spanish equivalents. Each is marked "Added in bilingual-reply-assistant".
  - `retrieve.py`: a 37-entry synonym list (colloquial and cross-language words) and "desde" as a
    stopword. Typos were deliberately not added.
- After the round: urgent recall 30/30, paraphrases 22/22, false escalations 0/14; search hard
  top-1 25/34 (74%), top-2 28/34 (82%), no article 3/34 (9%). These are optimistic: the additions
  were written from the misses in the same files. The first-run numbers are the honest estimate.
- Fresh check after tuning: a reviewer wrote 12 new urgent tickets (`data/urgent_fresh.csv`),
  never used for tuning. The rules catch 3/12. `evaluate.py` reports this on its own line.
- Bug fixes made before the first run (they do not touch the labeled files): mask placeholders
  are not used as search words; Spanish "pedir" only counts as a request when aimed at the
  customer ("te pediremos"), because "pedir un código nuevo" in KB-ES-02 was flagged.
- Found by tests after the round (bug, not tuning): "by text" counted "text" as a request verb.
  Now only "text us / read us / email us" count.

- After a code review, the checker was fixed for sentences it let through: "once" and "cuando"
  no longer count as conditions; "sí" (yes) is no longer read as "si" (if); a negation only
  cancels a promise when it sits right before it ("cannot guarantee", "no te podemos
  prometer"), so "No te preocupes que te devolveremos tu dinero" is flagged; new request forms
  ("envías", "compartes", "pídeme", "escribe", "write", "ask me for") and sensitive items
  ("card details", "datos de tu tarjeta"). These sentences are in `tests/test_guardrails.py`,
  not in `data/guardrail_cases.csv`, so the consistency numbers above did not change.

## Known limits
- Keyword search only matches words. "What are your support hours?" finds the login article
  (because of "1 hour"); "Do you have a plan for small teams?" finds the lost-card article
  (because of "security team"). Every draft needs a person anyway.
- Urgent detection is the rules only. A ticket the rules miss but whose best article is the
  lost-card article gets a normal draft with `needs_human = true`, not ESCALATE.
- Guardrail negation is per comma-separated part. "No olvides enviarnos tu PIN" ("don't forget
  to send us your PIN") would pass, because "no" comes before the verb in the same part.
- The citation check only confirms that a cited article was retrieved, not that the draft says
  what the article says.
- Language "other" gets the English holding reply when urgent; other tickets get no draft.
- `fixtures/ai_drafts.json` is keyed by the ids in `data/sample_tickets.csv`. If the sample list
  changes, edit the fixtures or re-record with `--live --record`.
- pytest temp files go to `.pytest_tmp/` (see `pytest.ini`): on the build machine a stale link in
  the system temp folder from 2026-10-20 made pytest's cleanup fail with "Access denied".

## Ideas for later (only if a client asks)
- Treat "best article is the lost-card article" as urgent too (would need checking against the
  hard negatives).
- A fresh held-out set of urgent paraphrases and hard search tickets, written after the tuning
  round, to get an honest "after" number.
- Light stemming (crashes/crashing, llegado/llegan) instead of synonyms.
- Mask "my password is ..." / "mi contraseña es ..." phrases.
