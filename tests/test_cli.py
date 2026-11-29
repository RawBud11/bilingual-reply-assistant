"""End-to-end runs of draft.py and evaluate.py in demo mode, plus bilingual output."""

import json
from types import SimpleNamespace

import pytest

import config
import draft
import evaluate
from helpers import ai_draft
from reply_assistant.strings import STRINGS

SAMPLE = str(config.DATA_DIR / "sample_tickets.csv")


@pytest.fixture(autouse=True)
def no_key(monkeypatch):
    # Ignore any real .env on this machine: tests must never call the API.
    monkeypatch.setattr(draft, "load_dotenv", lambda *a, **k: None)
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    monkeypatch.delenv("ANTHROPIC_MODEL", raising=False)


def test_demo_run_writes_page_and_summary(tmp_path, capsys):
    out = tmp_path / "new_folder" / "drafts.html"
    assert draft.main([SAMPLE, "--out", str(out)]) == 0
    printed = capsys.readouterr().out
    assert printed.startswith("Demo mode: no API key found")
    assert "hand-written examples, not real model output" in printed
    assert "Read 20 tickets" in printed
    assert "Ready for review: 13 | Escalate: 3 | Blocked: 1 | Needs review: 3" in printed
    assert "S019 BLOCKED: Draft asks for sensitive data" in printed
    assert "S007 NEEDS REVIEW: No usable draft (the draft cites an article that was not retrieved)" in printed
    assert "Nothing was sent." in printed
    page = out.read_text(encoding="utf-8")
    assert page.count('class="card"') == 20
    assert "0000" not in page  # no card numbers on the review page


def test_demo_run_in_spanish(tmp_path, capsys):
    out = tmp_path / "drafts.html"
    assert draft.main([SAMPLE, "--out", str(out), "--ui-lang", "es"]) == 0
    printed = capsys.readouterr().out
    assert printed.startswith("Modo demo: no se encontró una clave de API")
    for text in ("borradores de respuesta", "LISTO PARA REVISAR", "ESCALAR", "BLOQUEADO",
                 "POR REVISAR", "No se envió nada."):
        assert text in printed
    assert 'lang="es"' in out.read_text(encoding="utf-8")


def test_text_ticket_in_spanish(capsys):
    text = "Hola, mi transferencia lleva tres días pendiente. ¿Qué pasa?"
    assert draft.main(["--text", text]) == 0
    printed = capsys.readouterr().out
    assert "Language: es" in printed
    assert "Category: transfer_failed_pending" in printed
    assert "Needs a human: yes" in printed
    assert "Articles: KB-ES-04" in printed
    assert "template draft (no AI)" in printed
    assert "Hola, gracias por escribirnos." in printed
    draft_text = printed.split("Draft:\n", 1)[1].split("\n\nDRAFT, an agent", 1)[0]
    assert draft_text.rstrip().endswith("[KB-ES-04]")
    assert printed.rstrip().endswith("DRAFT, an agent must review before sending.")


def test_text_ticket_in_english_with_spanish_ui(capsys):
    assert draft.main(["--text", "My transfer has been pending for 3 days.", "--ui-lang", "es"]) == 0
    printed = capsys.readouterr().out
    assert "Idioma: en" in printed
    assert "Hi, thanks for reaching out." in printed
    assert "BORRADOR, un agente debe revisarlo antes de enviarlo." in printed


def test_text_mixed_ticket_with_reply_lang(capsys):
    text = "Hola, my transfer sigue pending desde el lunes, ¿me ayudas?"
    assert draft.main(["--text", text, "--reply-lang", "en"]) == 0
    printed = capsys.readouterr().out
    assert "Language: mixed" in printed
    assert "[KB-EN-04]" in printed


def test_text_urgent_ticket_gets_holding_reply(capsys):
    assert draft.main(["--text", "Me robaron la tarjeta, ¿qué hago?"]) == 0
    printed = capsys.readouterr().out
    assert "Status: ESCALATE" in printed
    assert STRINGS["es"]["holding_reply"] in printed


@pytest.mark.parametrize("argv,code,expected", [
    (["nope.csv"], 2, "Input file not found"),
    ([], 2, "Give a CSV file or --text"),
    ([SAMPLE, "--live"], 2, "Add ANTHROPIC_API_KEY to .env"),
    ([SAMPLE, "--record"], 2, "--record only works with --live"),
    (["--text", "hola", "--live", "--ui-lang", "es"], 2, "Agrega ANTHROPIC_API_KEY a tu archivo .env"),
])
def test_clear_messages_for_user_errors(argv, code, expected, capsys):
    assert draft.main(argv) == code
    captured = capsys.readouterr()
    assert expected in captured.err
    assert captured.out == ""  # no mode line before the error


def test_missing_body_column(tmp_path, capsys):
    src = tmp_path / "bad.csv"
    src.write_text("ticket_id,notes\n1,hello\n", encoding="utf-8")
    assert draft.main([str(src), "--ui-lang", "es"]) == 2
    assert "no tiene la columna 'body'" in capsys.readouterr().err


def test_zendesk_style_headers_and_excel_encoding(tmp_path, capsys):
    src = tmp_path / "export.csv"
    src.write_bytes("Id,Subject,Description\n101,Ayuda,Mi transferencia sigue pendiente\n".encode("cp1252"))
    out = tmp_path / "out.html"
    assert draft.main([str(src), "--out", str(out)]) == 0
    assert "101" in capsys.readouterr().out
    assert "KB-ES-04" in out.read_text(encoding="utf-8")


def test_live_record_path_with_fake_sdk(tmp_path, monkeypatch, capsys):
    """--live --record end to end, with a fake SDK instead of the network."""
    from reply_assistant.ai import LiveClient

    def create(**kwargs):
        lang = "ES" if "in Spanish" in kwargs["system"] else "EN"
        reply = json.dumps(ai_draft(f"Reply [KB-{lang}-04]"))
        return SimpleNamespace(content=[SimpleNamespace(type="text", text=reply)])

    fake_sdk = SimpleNamespace(messages=SimpleNamespace(create=create))
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key")
    monkeypatch.setattr(draft, "LiveClient", lambda key, model: LiveClient(key, model, sdk_client=fake_sdk))
    fixtures = tmp_path / "fx.json"
    code = draft.main(["--text", "Mi transferencia sigue pendiente", "--live", "--record",
                       "--fixtures", str(fixtures), "--ui-lang", "es"])
    assert code == 0
    printed = capsys.readouterr().out
    assert printed.startswith(f"Modo en vivo: se llama a Claude ({config.DEFAULT_MODEL})")
    saved = json.loads(fixtures.read_text(encoding="utf-8"))["responses"]["TEXT"]["es"]
    assert saved["source"] == "recorded" and saved["model"] == config.DEFAULT_MODEL


def test_model_comes_from_env(monkeypatch, capsys):
    from reply_assistant.ai import LiveClient
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key")
    monkeypatch.setenv("ANTHROPIC_MODEL", "claude-test-model")
    seen = {}

    def fake_live(key, model):
        seen["model"] = model
        sdk = SimpleNamespace(messages=SimpleNamespace(create=lambda **kw: SimpleNamespace(
            content=[SimpleNamespace(type="text", text=json.dumps(ai_draft("Hi [KB-EN-04]")))])))
        return LiveClient(key, model, sdk_client=sdk)

    monkeypatch.setattr(draft, "LiveClient", fake_live)
    assert draft.main(["--text", "My transfer is pending", "--live"]) == 0
    assert seen["model"] == "claude-test-model"
    assert config.DEFAULT_MODEL == "claude-haiku-5-5"


def test_both_languages_have_the_same_strings():
    def keys(d, prefix=""):
        out = set()
        for k, v in d.items():
            out.add(prefix + k)
            if isinstance(v, dict):
                out |= keys(v, prefix + k + ".")
        return out
    assert keys(STRINGS["en"]) == keys(STRINGS["es"])


@pytest.mark.parametrize("lang,header", [
    ("en", "Synthetic sample data. Not real-world accuracy."),
    ("es", "Datos de ejemplo sintéticos. No miden la precisión en el mundo real."),
])
def test_evaluate_runs_offline_and_labels_data_synthetic(lang, header, capsys):
    assert evaluate.main(["--ui-lang", lang]) == 0
    printed = capsys.readouterr().out
    assert printed.startswith(header)
    assert printed.count("%") >= 14
    assert "docs/eval_first_run.txt" in printed


@pytest.mark.parametrize("lang,expected,english_leftovers", [
    ("en", ["first run 10/22", "first run 11/34", "first run 15/34", "Misses in the hard subset",
            "] pair 0"], []),
    ("es", ["primera ejecución 10/22", "primera ejecución 11/34", "primera ejecución 15/34",
            "Fallos en el grupo difícil", "Fallos en el grupo fácil", "] par 0"],
     ["] pair ", "grupo hard", "grupo easy", "first run"]),
])
def test_evaluate_shows_first_run_next_to_tuned_numbers(lang, expected, english_leftovers, capsys):
    assert evaluate.main(["--ui-lang", lang]) == 0
    printed = capsys.readouterr().out
    for text in expected:
        assert text in printed
    for text in english_leftovers:
        assert text not in printed


@pytest.mark.parametrize("lang,label", [
    ("en", "Recall, fresh paraphrases"),
    ("es", "Detectados, paráfrasis nuevas"),
])
def test_evaluate_reports_the_fresh_urgent_set_separately(lang, label, capsys):
    fresh = evaluate.read_csv(evaluate.FRESH_FILE)
    assert len(fresh) == 12 and all(r["label"] == "urgent" for r in fresh)
    assert evaluate.main(["--ui-lang", lang]) == 0
    printed = capsys.readouterr().out
    assert label in printed
    assert "first run 18/30" in printed or "primera ejecución 18/30" in printed


@pytest.mark.parametrize("lang,tag", [("en", "synthetic data"), ("es", "datos sintéticos")])
def test_every_100_percent_line_says_synthetic(lang, tag, capsys):
    assert evaluate.main(["--ui-lang", lang]) == 0
    full_lines = [ln for ln in capsys.readouterr().out.splitlines() if "(100%)" in ln]
    assert full_lines
    for ln in full_lines:
        assert tag in ln


@pytest.mark.parametrize("lang,expected", [("en", "Could not write"), ("es", "No se pudo escribir")])
def test_out_pointing_to_a_folder_gives_clear_message(tmp_path, lang, expected, capsys):
    assert draft.main([SAMPLE, "--out", str(tmp_path), "--ui-lang", lang]) == 2
    err = capsys.readouterr().err
    assert expected in err
    assert "Traceback" not in err


def test_labeled_sets_have_the_minimum_sizes():
    urgent = evaluate.read_csv(evaluate.URGENT_FILE)
    assert len(urgent) >= 40
    assert sum(r["kind"] == "paraphrase" for r in urgent) >= len(urgent) / 2
    assert sum(r["kind"] == "hard_negative" for r in urgent) >= 8
    retrieval = evaluate.read_csv(evaluate.RETRIEVAL_FILE)
    assert len(retrieval) >= 80 and sum(r["subset"] == "hard" for r in retrieval) >= 25
    guard = evaluate.read_csv(evaluate.GUARDRAIL_FILE)
    assert len(guard) >= 55 and sum(r["kind"] == "adversarial" for r in guard) >= 15
