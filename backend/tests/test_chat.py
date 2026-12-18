import json
from types import SimpleNamespace

import pytest

from app import chat as chat_module

FIELDS = {
    "purpose": "Evaluating a partnership.",
    "effectiveDate": "2026-12-19",
    "mndaTerm": {"type": "expires", "years": 1},
    "confidentialityTerm": {"type": "years", "years": 1},
    "governingLaw": "",
    "jurisdiction": "",
    "modifications": "",
    "parties": [
        {"name": "", "title": "", "company": "", "noticeAddress": ""},
        {"name": "", "title": "", "company": "", "noticeAddress": ""},
    ],
}


@pytest.fixture
def fake_llm(monkeypatch):
    """Replace the LLM call; record its arguments and return a canned structured reply."""
    calls = []
    updated = {**FIELDS, "governingLaw": "Delaware"}

    def fake_completion(**kwargs):
        calls.append(kwargs)
        content = json.dumps({"reply": "Got it. Which courts?", "fields": updated})
        return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=content))])

    monkeypatch.setattr(chat_module, "completion", fake_completion)
    return calls


def test_chat_returns_reply_and_updated_fields(client, fake_llm):
    body = {"messages": [{"role": "user", "content": "Delaware law"}], "fields": FIELDS}
    response = client.post("/api/chat", json=body)
    assert response.status_code == 200
    data = response.json()
    assert data["reply"] == "Got it. Which courts?"
    assert data["fields"]["governingLaw"] == "Delaware"
    assert data["fields"]["parties"][0]["noticeAddress"] == ""


def test_chat_calls_cerebras_with_structured_output(client, fake_llm):
    body = {"messages": [{"role": "user", "content": "Delaware law"}], "fields": FIELDS}
    client.post("/api/chat", json=body)
    call = fake_llm[0]
    assert call["model"] == "openrouter/openai/gpt-oss-120b"
    assert call["extra_body"] == {"provider": {"order": ["cerebras"]}}
    assert call["response_format"] is chat_module.ChatTurn


def test_chat_sends_current_fields_and_history(client, fake_llm):
    history = [
        {"role": "assistant", "content": "Hi! What is this NDA for?"},
        {"role": "user", "content": "Delaware law"},
    ]
    client.post("/api/chat", json={"messages": history, "fields": FIELDS})
    messages = fake_llm[0]["messages"]
    assert messages[0]["role"] == "system"
    assert '"purpose":"Evaluating a partnership."' in messages[0]["content"]
    assert messages[1:] == history


def test_chat_rejects_invalid_fields(client, fake_llm):
    bad = {**FIELDS, "mndaTerm": {"type": "forever", "years": 1}}
    response = client.post("/api/chat", json={"messages": [], "fields": bad})
    assert response.status_code == 422
    assert fake_llm == []
