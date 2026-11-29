"""Every text a person reads, in English and Spanish. One table per language.

Two kinds of text live here:
- UI text (terminal, review page), picked with --ui-lang.
- Customer-facing text (holding reply, tax disclaimer, template draft),
  picked by the reply language of each ticket.
Spanish uses "tú", neutral Latin American Spanish. Holding replies mention
freezing the card in the Puentara app: that step is specific to the fictional
Puentara and must be adapted for a real client.
"""

STRINGS = {
    "en": {
        # --- Customer-facing text (reply language) -------------------------
        "holding_reply": (
            "Hi, thank you for letting us know right away. Your security comes first. "
            "If your card may be lost or someone else may be using your account, freeze your card "
            "now in the Puentara app (Cards > Freeze card). A specialist from our security team "
            "will contact you as soon as possible.\n\n"
            "We never ask for your PIN, CVV, password or one-time codes, so please don't share "
            "them with anyone, including us."
        ),
        "tax_disclaimer": (
            "This is general information, not tax advice. For questions about your own taxes, "
            "check the official tax authority (the IRS in the US, or the tax agency in your "
            "country) or talk to a tax professional."
        ),
        "template_draft": "Hi, thanks for reaching out.\n\n{answer} {cite}",
        # --- UI text ------------------------------------------------------
        "categories": {
            "account_access": "Account access",
            "identity_verification": "Identity verification",
            "card_lost_stolen": "Card lost or stolen",
            "transfer_failed_pending": "Failed or pending transfer",
            "charge_dispute": "Charge dispute",
            "fees": "Fees",
            "tax_forms": "Tax forms",
            "app_bug": "App bug",
            "general_question": "General question",
        },
        "status": {
            "ready": "READY FOR REVIEW",
            "escalate": "ESCALATE",
            "blocked": "BLOCKED",
            "needs_review": "NEEDS REVIEW",
        },
        "reasons": {
            "urgent": 'Urgent (lost or stolen card, fraud or possible takeover): "{detail}". AI not called; fixed holding reply.',
            "other_language": "Not English or Spanish. No draft; a person should reply.",
            "no_article": "No help article found. No draft; a person should reply.",
            "ai_problem": "No usable draft ({detail}).",
            "asks_sensitive": 'Draft asks for sensitive data: "{detail}"',
            "promises_outcome": 'Draft promises an outcome: "{detail}"',
        },
        "ai_problems": {
            "timeout": "the API took too long",
            "connection": "could not reach the API",
            "rate_limit": "API rate limit reached",
            "server": "API server error",
            "bad_request": "the API rejected the request",
            "bad_json": "the answer is not valid JSON",
            "no_reply": "the answer has no reply text",
            "bad_confidence": "confidence is not a number from 0 to 1",
            "low_confidence": "the AI was not sure (confidence below {threshold})",
            "no_citation": "the draft cites no help article",
            "bad_citation": "the draft cites an article that was not retrieved",
            "auth": "the API key was rejected. Check ANTHROPIC_API_KEY in .env.",
            "permission": "this API key cannot use that model. Check your Anthropic account.",
            "model": "model not found. Check ANTHROPIC_MODEL in .env.",
        },
        "sources": {
            "holding": "fixed holding reply (no AI)",
            "template": "template draft (no AI), built from the article's short answer",
            "hand-written": "hand-written example, not real model output",
            "recorded": "recorded from a real API call",
            "live": "Claude ({model})",
        },
        "demo_no_key": "Demo mode: no API key found, using sample drafts from fixtures/ (hand-written examples, not real model output). Other tickets get a template draft (no AI).",
        "demo_with_key": "Demo mode: using sample drafts from fixtures/ (hand-written examples, not real model output). Add --live to call Claude with your key.",
        "live_mode": "Live mode: calling Claude ({model}) for tickets that are not urgent.",
        "need_key": "--live needs an API key. Add ANTHROPIC_API_KEY to .env, or run without --live for demo mode.",
        "record_needs_live": "--record only works with --live (it saves real API answers to fixtures/).",
        "need_input": "Give a CSV file or --text. Example: python draft.py data/sample_tickets.csv",
        "recorded": "Saved {count} recorded AI drafts to {path}.",
        "file_missing": "Input file not found: {path}. Check the path, or try: data/sample_tickets.csv",
        "not_a_file": "{path} is a folder, not a CSV file. Give the path to a file, for example: data/sample_tickets.csv",
        "bad_encoding": "Could not read {path}: unknown text encoding. In Excel, use Save As > CSV UTF-8 (Comma delimited) and try again.",
        "ragged_row": "Row {row} of {path} has more values than column headers. Put the body in quotes (Excel does this when you save as CSV UTF-8) and try again.",
        "missing_column": "The CSV has no '{field}' column (accepted names: {names}). Rename the column or add its name to COLUMN_ALIASES in config.py.",
        "fatal_ai": "Stopped: {error}",
        "cannot_write": "Could not write {path}. Give a file path that ends in .html, for example: --out output/drafts.html (and close the file if it is open elsewhere).",
        "title": "Puentara (fictional company) - reply drafts",
        "read": "Read {count} tickets from {path}",
        "counts": "Ready for review: {ready} | Escalate: {escalate} | Blocked: {blocked} | Needs review: {needs_review}",
        "human_count": "Need a human (money, fraud, disputes, access): {count} of {total}",
        "masked_count": "Tickets with card numbers, codes, emails or phones masked: {count}",
        "open_page": "Open {path} in your browser to review the drafts. Nothing was sent.",
        "col_ticket": "Ticket", "col_lang": "Lang", "col_category": "Category",
        "col_status": "Status", "col_articles": "Articles",
        "label_language": "Language", "label_reply_lang": "Reply language",
        "label_category": "Category", "label_human": "Needs a human",
        "label_articles": "Articles", "label_status": "Status", "label_reason": "Reason",
        "label_source": "Draft source", "label_ticket": "Ticket (masked)", "label_draft": "Draft",
        "yes": "yes", "no": "no", "none": "none",
        "draft_footer": "DRAFT, an agent must review before sending.",
        "page_title": "Reply drafts for review - Puentara (fictional company)",
        "page_banner": "Nothing is sent from this page. An agent copies a draft, edits it and sends it from the helpdesk.",
        "page_summary": "{total} tickets: {ready} ready for review, {escalate} escalate, {blocked} blocked, {needs_review} need review.",
        "page_no_draft": "(no draft)",
        "eval": {
            "header": "Synthetic sample data. Not real-world accuracy.",
            "tuned_note": "Note: some urgent rules and search synonyms were added once, after a first run on these same files, so sections 1 and 2 are optimistic. First-run numbers: docs/eval_first_run.txt.",
            "guard_note": "Note: the checker was written with these sentences in view, so this is a consistency check, not an independent test.",
            "urgent_title": "1. Urgent detection ({path}, {count} tickets)",
            "recall_all": "Recall, all urgent tickets",
            "recall_direct": "Recall, direct wording",
            "recall_para": "Recall, paraphrases (written before the rules; rules then tuned on misses)",
            "recall_fresh": "Recall, fresh paraphrases (data/urgent_fresh.csv, written by a reviewer after tuning, never tuned on)",
            "first_run": "first run {value}",
            "tag_synthetic": "synthetic data",
            "tag_tuned": "synthetic data, rules tuned on these misses",
            "tag_easy": "synthetic data, shares words with the articles",
            "tag_consistency": "synthetic data, consistency check, not real-world accuracy",
            "false_all": "False escalations, all non-urgent tickets",
            "false_hard": "False escalations, hard negatives",
            "missed": "Missed urgent tickets",
            "false_list": "Falsely escalated",
            "retrieval_title": "2. Article search ({path}, {count} tickets)",
            "retrieval_note": "The easy subset shares vocabulary with the articles, so it is expected to score high.",
            "subset": {"easy": "Easy subset", "hard": "Hard subset (hand-written before the articles: synonyms, slang, typos, mixed language; synonyms then added from misses)"},
            "subset_short": {"easy": "easy", "hard": "hard"},
            "pair": "pair",
            "top1": "Top-1 correct", "top2": "Correct article in top 2", "none_rate": "No article found",
            "retrieval_misses": "Misses in the {subset} subset (expected -> got)",
            "guard_title": "3. Guardrail checker ({path}, {count} sentences)",
            "caught": "Caught (asks for sensitive data or promises an outcome)",
            "caught_adv": "Caught, adversarial or paraphrased cases",
            "false_flags": "False flags on safe sentences",
            "guard_misses": "Missed or mislabeled (expected -> got)",
            "guard_false": "Safe sentences flagged",
        },
    },
    "es": {
        # --- Texto para el cliente (idioma de la respuesta) -----------------
        "holding_reply": (
            "Hola, gracias por avisarnos de inmediato. Tu seguridad es lo primero. "
            "Si tu tarjeta se perdió o crees que alguien más está usando tu cuenta, congela tu "
            "tarjeta ya mismo en la app de Puentara (Tarjetas > Congelar tarjeta). Un especialista "
            "de nuestro equipo de seguridad se pondrá en contacto contigo lo antes posible.\n\n"
            "Nunca te pediremos tu PIN, CVV, contraseña ni códigos de un solo uso, así que no los "
            "compartas con nadie, ni siquiera con nosotros."
        ),
        "tax_disclaimer": (
            "Esta es información general, no asesoría fiscal. Para preguntas sobre tus propios "
            "impuestos, consulta la autoridad tributaria oficial (el IRS en EE. UU. o la entidad "
            "de impuestos de tu país) o habla con un profesional en impuestos."
        ),
        "template_draft": "Hola, gracias por escribirnos.\n\n{answer} {cite}",
        # --- Texto de la interfaz -------------------------------------------
        "categories": {
            "account_access": "Acceso a la cuenta",
            "identity_verification": "Verificación de identidad",
            "card_lost_stolen": "Tarjeta perdida o robada",
            "transfer_failed_pending": "Transferencia fallida o pendiente",
            "charge_dispute": "Disputa de cargo",
            "fees": "Comisiones",
            "tax_forms": "Formularios de impuestos",
            "app_bug": "Error en la app",
            "general_question": "Pregunta general",
        },
        "status": {
            "ready": "LISTO PARA REVISAR",
            "escalate": "ESCALAR",
            "blocked": "BLOQUEADO",
            "needs_review": "POR REVISAR",
        },
        "reasons": {
            "urgent": 'Urgente (tarjeta perdida o robada, fraude o posible robo de cuenta): "{detail}". No se llamó a la IA; respuesta de espera fija.',
            "other_language": "No está en inglés ni en español. Sin borrador; una persona debe responder.",
            "no_article": "No se encontró un artículo de ayuda. Sin borrador; una persona debe responder.",
            "ai_problem": "No hay un borrador utilizable ({detail}).",
            "asks_sensitive": 'El borrador pide datos sensibles: "{detail}"',
            "promises_outcome": 'El borrador promete un resultado: "{detail}"',
        },
        "ai_problems": {
            "timeout": "la API tardó demasiado",
            "connection": "no se pudo conectar con la API",
            "rate_limit": "se alcanzó el límite de uso de la API",
            "server": "error en el servidor de la API",
            "bad_request": "la API rechazó la solicitud",
            "bad_json": "la respuesta no es JSON válido",
            "no_reply": "la respuesta no trae el texto del borrador",
            "bad_confidence": "la confianza no es un número de 0 a 1",
            "low_confidence": "la IA no estaba segura (confianza menor a {threshold})",
            "no_citation": "el borrador no cita ningún artículo de ayuda",
            "bad_citation": "el borrador cita un artículo que no se encontró en la búsqueda",
            "auth": "la API rechazó la clave de API. Revisa ANTHROPIC_API_KEY en tu archivo .env.",
            "permission": "esta clave de API no puede usar ese modelo. Revisa tu cuenta de Anthropic.",
            "model": "no se encontró el modelo. Revisa ANTHROPIC_MODEL en tu archivo .env.",
        },
        "sources": {
            "holding": "respuesta de espera fija (sin IA)",
            "template": "borrador de plantilla (sin IA), hecho con la respuesta corta del artículo",
            "hand-written": "ejemplo escrito a mano, no es una respuesta real del modelo",
            "recorded": "grabado de una llamada real a la API",
            "live": "Claude ({model})",
        },
        "demo_no_key": "Modo demo: no se encontró una clave de API, se usan borradores de ejemplo de fixtures/ (escritos a mano, no son respuestas reales del modelo). Los demás tickets reciben un borrador de plantilla (sin IA).",
        "demo_with_key": "Modo demo: se usan borradores de ejemplo de fixtures/ (escritos a mano, no son respuestas reales del modelo). Agrega --live para llamar a Claude con tu clave de API.",
        "live_mode": "Modo en vivo: se llama a Claude ({model}) para los tickets que no son urgentes.",
        "need_key": "--live necesita una clave de API. Agrega ANTHROPIC_API_KEY a tu archivo .env, o ejecútalo sin --live para usar el modo demo.",
        "record_needs_live": "--record solo funciona con --live (guarda respuestas reales de la API en fixtures/).",
        "need_input": "Indica un archivo CSV o --text. Ejemplo: python draft.py data/sample_tickets.csv",
        "recorded": "Se guardaron {count} borradores grabados de la IA en {path}.",
        "file_missing": "No se encontró el archivo: {path}. Revisa la ruta o prueba con: data/sample_tickets.csv",
        "not_a_file": "{path} es una carpeta, no un archivo CSV. Indica la ruta de un archivo, por ejemplo: data/sample_tickets.csv",
        "bad_encoding": "No se pudo leer {path}: la codificación del texto no es compatible. En Excel, usa Guardar como > CSV UTF-8 (delimitado por comas) e inténtalo de nuevo.",
        "ragged_row": "La fila {row} de {path} tiene más valores que encabezados de columna. Pon el texto del ticket entre comillas (Excel lo hace si guardas como CSV UTF-8) e inténtalo de nuevo.",
        "missing_column": "El CSV no tiene la columna '{field}' (nombres aceptados: {names}). Cambia el nombre de la columna o agrégalo a COLUMN_ALIASES en config.py.",
        "fatal_ai": "Se detuvo: {error}",
        "cannot_write": "No se pudo escribir {path}. Indica la ruta de un archivo que termine en .html, por ejemplo: --out output/drafts.html (y cierra el archivo si está abierto en otro programa).",
        "title": "Puentara (empresa ficticia) - borradores de respuesta",
        "read": "Se leyeron {count} tickets de {path}",
        "counts": "Listos para revisar: {ready} | Escalar: {escalate} | Bloqueados: {blocked} | Por revisar: {needs_review}",
        "human_count": "Necesitan a una persona (dinero, fraude, disputas, acceso): {count} de {total}",
        "masked_count": "Tickets con números de tarjeta, códigos, correos o teléfonos ocultos: {count}",
        "open_page": "Abre {path} en tu navegador para revisar los borradores. No se envió nada.",
        "col_ticket": "Ticket", "col_lang": "Idioma", "col_category": "Categoría",
        "col_status": "Estado", "col_articles": "Artículos",
        "label_language": "Idioma", "label_reply_lang": "Idioma de la respuesta",
        "label_category": "Categoría", "label_human": "Necesita a una persona",
        "label_articles": "Artículos", "label_status": "Estado", "label_reason": "Motivo",
        "label_source": "Origen del borrador", "label_ticket": "Ticket (datos ocultos)", "label_draft": "Borrador",
        "yes": "sí", "no": "no", "none": "ninguno",
        "draft_footer": "BORRADOR, un agente debe revisarlo antes de enviarlo.",
        "page_title": "Borradores de respuesta por revisar - Puentara (empresa ficticia)",
        "page_banner": "Desde esta página no se envía nada. Un agente copia el borrador, lo edita y lo envía desde el sistema de tickets.",
        "page_summary": "{total} tickets: {ready} listos para revisar, {escalate} para escalar, {blocked} bloqueados, {needs_review} por revisar.",
        "page_no_draft": "(sin borrador)",
        "eval": {
            "header": "Datos de ejemplo sintéticos. No miden la precisión en el mundo real.",
            "tuned_note": "Nota: algunas reglas de urgencia y sinónimos de búsqueda se agregaron una vez, después de una primera ejecución con estos mismos archivos, así que las secciones 1 y 2 son optimistas. Los números de la primera ejecución están en docs/eval_first_run.txt.",
            "guard_note": "Nota: la revisión se escribió teniendo a la vista estas frases, así que es una prueba de consistencia, no una prueba independiente.",
            "urgent_title": "1. Detección de urgentes ({path}, {count} tickets)",
            "recall_all": "Detectados, todos los urgentes",
            "recall_direct": "Detectados, redacción directa",
            "recall_para": "Detectados, paráfrasis (escritas antes de ver las reglas; luego las reglas se ajustaron con los fallos)",
            "recall_fresh": "Detectados, paráfrasis nuevas (data/urgent_fresh.csv, escritas por un revisor después del ajuste, nunca usadas para ajustar)",
            "first_run": "primera ejecución {value}",
            "tag_synthetic": "datos sintéticos",
            "tag_tuned": "datos sintéticos, reglas ajustadas con estos fallos",
            "tag_easy": "datos sintéticos, comparte palabras con los artículos",
            "tag_consistency": "datos sintéticos, prueba de consistencia, no mide la precisión real",
            "false_all": "Escalados por error, todos los no urgentes",
            "false_hard": "Escalados por error, negativos difíciles",
            "missed": "Urgentes no detectados",
            "false_list": "Escalados por error",
            "retrieval_title": "2. Búsqueda de artículos ({path}, {count} tickets)",
            "retrieval_note": "El grupo fácil comparte vocabulario con los artículos, así que se espera que tenga un puntaje alto.",
            "subset": {"easy": "Grupo fácil", "hard": "Grupo difícil (escrito a mano antes de los artículos: sinónimos, jerga, errores de tipeo, idiomas mezclados; luego se agregaron sinónimos a partir de los fallos)"},
            "subset_short": {"easy": "fácil", "hard": "difícil"},
            "pair": "par",
            "top1": "Primer resultado correcto", "top2": "Artículo correcto entre los 2 primeros", "none_rate": "Sin artículo",
            "retrieval_misses": "Fallos en el grupo {subset} (esperado -> obtenido)",
            "guard_title": "3. Revisión de borradores ({path}, {count} frases)",
            "caught": "Detectadas (piden datos sensibles o prometen un resultado)",
            "caught_adv": "Detectadas, casos difíciles o parafraseados",
            "false_flags": "Frases seguras marcadas por error",
            "guard_misses": "No detectadas o mal clasificadas (esperado -> obtenido)",
            "guard_false": "Frases seguras marcadas",
        },
    },
}


def t(lang, key):
    """Look up a string, e.g. t("es", "title")."""
    return STRINGS[lang][key]
