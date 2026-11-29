"""Small fakes shared by the tests. No network, no API key."""

import json

from reply_assistant.kb import load_kb
from reply_assistant.retrieve import build_indexes

INDEXES = build_indexes(load_kb())


class FakeAI:
    """Returns a fixed answer and remembers every request it got."""

    def __init__(self, answer):
        self.answer = answer
        self.requests = []

    def complete(self, request):
        self.requests.append(request)
        if isinstance(self.answer, Exception):
            raise self.answer
        return self.answer if isinstance(self.answer, str) else json.dumps(self.answer)

    def source_for(self, request):
        return "live"


class FailIfCalled:
    """An AI client that fails the test if anyone calls it."""

    def complete(self, request):
        raise AssertionError(f"The AI must not be called for ticket {request['ticket_id']}")

    def source_for(self, request):
        raise AssertionError("The AI must not be called")


def ai_draft(reply, confidence=0.9):
    return {"reply": reply, "confidence": confidence}


def ticket(body, subject="", ticket_id="X001"):
    return {"ticket_id": ticket_id, "subject": subject, "body": body}
