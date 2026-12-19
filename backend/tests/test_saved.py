import json
from types import SimpleNamespace

import pytest

from app import chat as chat_module


def sign_up(client, email):
    client.cookies.clear()
    client.post("/api/signup", json={"email": email, "password": "correct horse"})


@pytest.fixture
def llm(monkeypatch):
    """The LLM picks the Pilot Agreement and fills the provider's company."""
    output = {"reply": "Pilot it is.", "question": "How long is the pilot?", "documentId": "Pilot-Agreement",
              "terms": [], "parties": [{"role": "Provider", "company": "Acme", "name": "", "title": "",
                                        "noticeAddress": ""}]}

    def fake_completion(**kwargs):
        message = SimpleNamespace(content=json.dumps(output))
        return SimpleNamespace(choices=[SimpleNamespace(message=message)])

    monkeypatch.setattr(chat_module, "completion", fake_completion)
    return output


def chat(client, saved_id=None, text="A pilot with Acme"):
    body = {"messages": [{"role": "user", "content": text}], "draft": {}, "savedId": saved_id}
    return client.post("/api/chat", json=body).json()


def test_chat_saves_the_document_and_conversation(client, llm):
    sign_up(client, "ada@example.com")
    turn = chat(client)
    assert turn["savedId"] == 1
    saved = client.get("/api/saved/1").json()
    assert saved["documentName"] == "Pilot Agreement"
    assert saved["parties"] == ["Acme"]
    assert saved["draft"] == turn["draft"]
    assert saved["messages"] == [
        {"role": "user", "content": "A pilot with Acme"},
        {"role": "assistant", "content": "Pilot it is.\n\nHow long is the pilot?"},
    ]


def test_later_turns_update_the_same_document(client, llm):
    sign_up(client, "ada@example.com")
    saved_id = chat(client)["savedId"]
    assert chat(client, saved_id=saved_id, text="60 days")["savedId"] == saved_id
    assert len(client.get("/api/saved").json()) == 1
    assert client.get(f"/api/saved/{saved_id}").json()["messages"][0]["content"] == "60 days"


def test_nothing_is_saved_before_a_document_is_chosen(client, llm):
    llm["documentId"] = None
    sign_up(client, "ada@example.com")
    assert chat(client)["savedId"] is None
    assert client.get("/api/saved").json() == []


def test_list_is_most_recent_first(client, llm):
    sign_up(client, "ada@example.com")
    first = chat(client)["savedId"]
    second = chat(client)["savedId"]
    chat(client, saved_id=first, text="update the first")
    assert [d["id"] for d in client.get("/api/saved").json()] == [first, second]


def test_users_only_see_their_own_documents(client, llm):
    sign_up(client, "ada@example.com")
    ada_doc = chat(client)["savedId"]
    sign_up(client, "bob@example.com")
    assert client.get("/api/saved").json() == []
    assert client.get(f"/api/saved/{ada_doc}").status_code == 404
    body = {"messages": [{"role": "user", "content": "x"}], "draft": {}, "savedId": ada_doc}
    assert client.post("/api/chat", json=body).status_code == 404
