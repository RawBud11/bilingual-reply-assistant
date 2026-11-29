# Upwork portfolio text: Bilingual Reply Assistant (EN/ES)

Copy each block into the Upwork portfolio form or a proposal. Edit it into your own voice first.

## Title

Draft English and Spanish support replies from your help center

## Your role

Planned, built and tested the tool.

(The help articles are placeholders. Only add "wrote the bilingual content" after you rewrite them yourself.)

## Short description

Agents lose time searching the help center and retyping the same answers, and Spanish tickets wait for a Spanish speaker. I built a tool that does reply drafting from a help center with keyword search, source citations and mandatory human review. It masks card numbers, codes, emails and phones, replies in the customer's language, and blocks drafts that ask for a CVV or promise a refund. Lost cards and fraud skip the AI and go to a person. Nothing is sent automatically. Free demo mode, 278 tests. Demo company and data are fictional.

(Check the current character limit in the Upwork form. This text is under 600 characters.)

## Long description

When the answers are already in your help center, agents still spend each ticket finding the right article and retyping it. Spanish tickets wait for whoever speaks Spanish. And when the queue is long, someone promises a refund, or asks a customer to "confirm the code we just sent".

I spent about three years on the phone with bank customers, so I built a tool that helps with that part of the job. It reads your tickets, hides card numbers, codes, emails and phone numbers, and finds the matching help articles with keyword search. Then it drafts a reply in the customer's language and cites the articles it used, so an agent can check the source in seconds.

Every draft is checked. If it asks for a CVV, PIN, password or code, or promises a refund, it is blocked. Lost cards, fraud and account takeovers never reach the AI: the agent gets a fixed holding reply and a person takes over. Nothing is sent automatically. An agent reviews, edits and sends every reply.

It runs free in demo mode. The repo includes an evaluation on synthetic sample tickets, with every miss listed.

For your team, I'd load your own help articles, adjust the categories and holding replies to your process, and test it on your tickets.

Send me a few sanitized sample tickets and a couple of your help articles, and I'll show you the drafts it makes.

## Skills

- Customer Service
- Python
- Automation
- API Integration
- Artificial Intelligence

(API Integration and Artificial Intelligence are marked "Unknown" in your profile. They are listed as tags only. Remove them if you prefer.)

## Job posts this fits

- "Zendesk AI Assistant ..." for support agents (a real post seen on 2026-10-19). That post asked for more than this project builds, such as a live Zendesk connection and search over past tickets. Say so in the proposal.
- "AI Chatbot Developer for Customer Support Automation"
- Bilingual EN/ES support roles, as a work sample to link.

## Proposal snippet

**English:**

I built a tool that drafts English and Spanish replies from a help center, with the source articles cited and a person reviewing every draft. It hides card numbers and codes, blocks drafts that ask for a CVV or promise a refund, and sends lost cards and fraud straight to a person. You can try it free in demo mode: GitHub: https://github.com/RawBud11/bilingual-reply-assistant. Send me a few sanitized sample tickets and a couple of your help articles, and I'll show you the drafts it makes.

**Español:**

Hice una herramienta que redacta borradores de respuesta en inglés y español a partir de un centro de ayuda, citando los artículos que usa, y una persona revisa cada borrador antes de enviarlo. Oculta números de tarjeta y códigos, bloquea borradores que piden el CVV o prometen un reembolso, y manda las tarjetas perdidas y los fraudes directo a una persona. Puedes probarla gratis en modo demo: GitHub: https://github.com/RawBud11/bilingual-reply-assistant. Envíame algunos tickets de ejemplo, sin datos reales, y un par de tus artículos de ayuda, y te muestro los borradores que genera.

(The Spanish snippet uses tú. If the client writes with usted, switch to usted: "Puede probarla", "Envíeme", "sus artículos", "le muestro".)

## Spanish version of the short description

Los agentes pierden tiempo buscando en el centro de ayuda y escribiendo una y otra vez las mismas respuestas, y los tickets en español esperan a alguien que hable español. Hice una herramienta que redacta borradores desde un centro de ayuda con búsqueda por palabras clave, cita sus fuentes y siempre pasa por revisión humana. Oculta tarjetas, códigos, correos y teléfonos, responde en el idioma del cliente y bloquea borradores que piden el CVV o prometen un reembolso. Tarjetas perdidas y fraudes van a una persona. No envía nada sola. Modo demo gratis. Empresa y datos ficticios.

## Media to upload

**Cover image:** `docs/review_page.png`, the review page with ESCALATE, BLOCKED and NEEDS REVIEW cards and the "Nothing is sent from this page" banner. Retake it first so it also shows a READY FOR REVIEW card with a cited draft, then upload it first so Upwork uses it as the thumbnail.

Optional extra images, taken from a real demo run:

- `docs/review_page_es.png` (to take): `output/borradores.html` from `--ui-lang es`.
- `docs/terminal.png` (to take): the terminal after `python draft.py data/sample_tickets.csv`, showing the status table.
- `docs/evaluate.png` (to take): `python evaluate.py`, with "Synthetic sample data" visible at the top.

## Link

GitHub: https://github.com/RawBud11/bilingual-reply-assistant
