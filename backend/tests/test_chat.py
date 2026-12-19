import json
from types import SimpleNamespace

import pytest

from app import chat as chat_module
from app.documents import DOCUMENTS

PILOT_TERMS = DOCUMENTS["Pilot-Agreement"].terms


def party(role, **values):
    return {"role": role, "company": "", "name": "", "title": "", "noticeAddress": "", **values}


@pytest.fixture
def fake_llm(monkeypatch):
    """Replace the LLM call; record its arguments and return whatever llm_output holds."""
    state = SimpleNamespace(calls=[], output={})

    def fake_completion(**kwargs):
        state.calls.append(kwargs)
        message = SimpleNamespace(content=json.dumps(state.output))
        return SimpleNamespace(choices=[SimpleNamespace(message=message)])

    monkeypatch.setattr(chat_module, "completion", fake_completion)
    return state


def post(client, draft=None, messages=None):
    messages = messages or [{"role": "user", "content": "hello"}]
    return client.post("/api/chat", json={"messages": messages, "draft": draft or {}})


def test_unsupported_request_keeps_no_document(client, fake_llm):
    fake_llm.output = {
        "reply": "I can't draft an employment contract. The closest is a Professional Services Agreement.",
        "question": "Would you like that instead?",
        "documentId": None, "terms": [], "parties": [],
    }
    data = post(client).json()
    assert data["question"] == "Would you like that instead?"
    assert data["draft"] == {"documentId": None, "terms": {}, "parties": []}


def test_unsupported_request_mid_draft_keeps_the_current_draft(client, fake_llm):
    fake_llm.output = {
        "reply": "I can't draft that.", "question": "Shall we continue the Pilot Agreement?",
        "documentId": None, "terms": [], "parties": [],
    }
    current = {"documentId": "Pilot-Agreement", "terms": {"Pilot Period": "60 days"}, "parties": []}
    draft = post(client, draft=current).json()["draft"]
    assert draft == current


def test_draft_keeps_only_the_documents_fields_in_template_order(client, fake_llm):
    fake_llm.output = {
        "reply": "Pilot Agreement it is.", "question": "How long is the pilot?",
        "documentId": "Pilot-Agreement",
        "terms": [{"name": "Governing Law", "value": "Delaware"}, {"name": "Made Up", "value": "x"}],
        "parties": [party("Customer", company="Globex"), party("Stranger"), party("Extra")],
    }
    draft = post(client).json()["draft"]
    assert draft["documentId"] == "Pilot-Agreement"
    assert list(draft["terms"]) == list(PILOT_TERMS)
    assert draft["terms"]["Governing Law"] == "Delaware"
    assert draft["terms"]["Pilot Period"] == ""
    assert [p["role"] for p in draft["parties"]] == ["Provider", "Customer"]
    assert draft["parties"][1]["company"] == "Globex"


def test_fallback_question_when_llm_forgets_to_ask(client, fake_llm):
    fake_llm.output = {
        "reply": "Noted.", "question": " ",
        "documentId": "Pilot-Agreement", "terms": [], "parties": [],
    }
    assert post(client).json()["question"] == f"Could you tell me the {PILOT_TERMS[0]}?"


def test_fallback_question_asks_for_document_when_none_chosen(client, fake_llm):
    fake_llm.output = {"reply": "Hi.", "question": "", "documentId": None, "terms": [], "parties": []}
    assert post(client).json()["question"] == "Which document would you like to create?"


def test_no_question_when_every_field_is_filled(client, fake_llm):
    filled = {"company": "C", "name": "N", "title": "T", "noticeAddress": "A"}
    fake_llm.output = {
        "reply": "Your Pilot Agreement is ready to download.", "question": "",
        "documentId": "Pilot-Agreement",
        "terms": [{"name": n, "value": "v"} for n in PILOT_TERMS],
        "parties": [party("Provider", **filled), party("Customer", **filled)],
    }
    assert post(client).json()["question"] == ""


def test_llm_call_uses_cerebras_structured_output_with_catalog_and_draft(client, fake_llm):
    fake_llm.output = {"reply": "Hi.", "question": "Which?", "documentId": None, "terms": [], "parties": []}
    history = [{"role": "assistant", "content": "Hi!"}, {"role": "user", "content": "Pilot please"}]
    draft = {"documentId": "Pilot-Agreement", "terms": {"Pilot Period": "90 days"}, "parties": []}
    post(client, draft=draft, messages=history)
    call = fake_llm.calls[0]
    assert call["model"] == "openrouter/openai/gpt-oss-120b"
    assert call["extra_body"] == {"provider": {"order": ["cerebras"]}}
    assert call["response_format"] is chat_module.LlmTurn
    system = call["messages"][0]["content"]
    assert all(document.name in system for document in DOCUMENTS.values())
    assert '"Pilot Period":"90 days"' in system
    assert call["messages"][1:] == history


def test_chat_rejects_malformed_request(client, fake_llm):
    response = client.post("/api/chat", json={"messages": [{"role": "robot", "content": "x"}], "draft": {}})
    assert response.status_code == 422
    assert fake_llm.calls == []


PILOT_DRAFT = {
    "documentId": "Pilot-Agreement",
    "terms": {"Pilot Period": "60 days", "Governing Law": "Delaware"},
    "parties": [party("Provider", company="Acme"), party("Customer", company="Globex")],
}


def test_fields_the_llm_leaves_out_keep_their_values(client, fake_llm):
    """Regression: the LLM sometimes returns empty terms/parties lists; that must not wipe the draft."""
    fake_llm.output = {"reply": "Noted.", "question": "Who signs?", "documentId": "Pilot-Agreement",
                       "terms": [], "parties": []}
    draft = post(client, draft=PILOT_DRAFT).json()["draft"]
    assert draft["terms"]["Pilot Period"] == "60 days"
    assert draft["terms"]["Governing Law"] == "Delaware"
    assert [p["company"] for p in draft["parties"]] == ["Acme", "Globex"]


def test_new_values_merge_and_empty_values_do_not_overwrite(client, fake_llm):
    fake_llm.output = {
        "reply": "Added.", "question": "Next?", "documentId": "Pilot-Agreement",
        "terms": [{"name": "Chosen Courts", "value": "Wilmington, DE"}, {"name": "Pilot Period", "value": ""}],
        "parties": [party("Provider", name="Jane Doe")],
    }
    draft = post(client, draft=PILOT_DRAFT).json()["draft"]
    assert draft["terms"]["Chosen Courts"] == "Wilmington, DE"
    assert draft["terms"]["Pilot Period"] == "60 days"
    assert draft["parties"][0] == party("Provider", company="Acme", name="Jane Doe")


def test_switching_document_starts_empty(client, fake_llm):
    fake_llm.output = {"reply": "Switching to an SLA.", "question": "Target uptime?", "documentId": "sla",
                       "terms": [], "parties": []}
    draft = post(client, draft=PILOT_DRAFT).json()["draft"]
    assert draft["documentId"] == "sla"
    assert not any(draft["terms"].values())
    assert not any(p["company"] for p in draft["parties"])
