"""AI chat that picks a legal document and fills it in through conversation."""

import re
from datetime import date
from typing import Literal

from fastapi import APIRouter
from litellm import completion
from pydantic import BaseModel, ConfigDict, Field, create_model
from pydantic.alias_generators import to_camel

from app.auth import CurrentUser
from app.documents import DOCUMENTS, Document
from app.saved import save_draft

MODEL = "openrouter/openai/gpt-oss-120b"
EXTRA_BODY = {"provider": {"order": ["cerebras"]}}

SYSTEM_PROMPT = """You are Prelegal's assistant. You help the user draft a legal agreement \
based on Common Paper standard templates, through a friendly conversation.

Documents you can draft. Each has two parties (roles); every party has company, name \
(signatory), title and noticeAddress (an email or postal address for legal notices; an \
email the user gives for a party counts). Use these exact role and term names:
{catalog}

Rules:
- If no document is chosen yet, find out what the user needs and set documentId to the \
best match once they agree. If they ask for a document not in the list, explain that you \
cannot draft it and offer the closest one you can.
- If the user wants a different document, confirm, switch documentId and start its fields \
empty.
- When you choose a document, also fill in its fields from everything the user already said.
- Fill "terms" and "parties" with every value you know: the current values plus anything \
the user just gave or changed.
- Leave a field as an empty string until the user gives you its value. Never invent \
names, companies, titles, addresses, amounts or dates.
- Put your answer or confirmation in "reply". Put exactly one follow-on question about \
the next missing information in "question". Leave "question" empty only when every field \
is filled; then say in "reply" that the document is ready to download.

Today is {today}.
{document_section}"""

DOCUMENT_SECTION = """
Chosen document: {name} (documentId {id}). Current values as JSON:
{draft}
"""

router = APIRouter(prefix="/api")

DocumentId = Literal[tuple(DOCUMENTS)]  # type: ignore[valid-type]


class CamelModel(BaseModel):
    """Uses camelCase in JSON so the frontend and the LLM see the same names."""

    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True)


class Party(CamelModel):
    """No defaults: the LLM's strict JSON schema must list every field as required."""

    role: str
    company: str
    name: str
    title: str
    notice_address: str


def blank_party(role: str) -> Party:
    return Party(role=role, company="", name="", title="", notice_address="")


class Term(CamelModel):
    name: str
    value: str


class Draft(CamelModel):
    document_id: str | None = None
    terms: dict[str, str] = {}
    parties: list[Party] = []


class LlmTurn(CamelModel):
    """The structured output while no document is chosen (lists, since any document's fields
    may appear). Once one is chosen, its own schema from TURN_MODELS is used instead."""

    reply: str
    question: str
    document_id: DocumentId | None
    terms: list[Term]
    parties: list[Party]


class PartyValues(CamelModel):
    company: str
    name: str
    title: str
    notice_address: str


def document_turn_model(document: Document) -> type[BaseModel]:
    """A schema for one document where every term and party is a required key, so the LLM
    cannot skip a field the way it can return an empty list."""
    key = re.sub(r"\W", "_", document.id)
    terms = {f"t{i}": (str, Field(alias=name)) for i, name in enumerate(document.terms)}
    parties = {f"p{i}": (PartyValues, Field(alias=role)) for i, role in enumerate(document.parties)}
    return create_model(
        f"{key}_Turn",
        __base__=CamelModel,
        reply=(str, ...),
        question=(str, ...),
        document_id=(DocumentId | None, ...),
        terms=(create_model(f"{key}_Terms", **terms), ...),
        parties=(create_model(f"{key}_Parties", **parties), ...),
    )


TURN_MODELS = {document.id: document_turn_model(document) for document in DOCUMENTS.values()}


def parse_turn(content: str, model: type[BaseModel], draft: Draft) -> LlmTurn:
    """Read the LLM's JSON with the schema it was given, as an LlmTurn. On a switch to another
    document the values belong to the old one's schema, so they are dropped."""
    if model is LlmTurn:
        return LlmTurn.model_validate_json(content)
    data = model.model_validate_json(content).model_dump(by_alias=True)
    same_document = data["documentId"] == draft.document_id
    return LlmTurn(
        reply=data["reply"],
        question=data["question"],
        document_id=data["documentId"],
        terms=[Term(name=n, value=v) for n, v in data["terms"].items()] if same_document else [],
        parties=[Party(role=r, **v) for r, v in data["parties"].items()] if same_document else [],
    )


class Message(BaseModel):
    role: Literal["user", "assistant"]
    content: str


class ChatRequest(CamelModel):
    messages: list[Message]
    draft: Draft
    saved_id: int | None = None


class ChatTurn(CamelModel):
    reply: str
    question: str
    draft: Draft
    saved_id: int | None


def to_draft(turn: LlmTurn, current: Draft) -> Draft:
    """Apply the LLM's non-empty values on top of the current draft, using only the chosen
    document's own fields in template order. A different document starts empty."""
    document = DOCUMENTS[turn.document_id]
    kept = current if current.document_id == document.id else Draft()
    terms = {name: kept.terms.get(name, "") for name in document.terms}
    terms.update({t.name: t.value for t in turn.terms if t.name in terms and t.value.strip()})
    old_parties = {party.role: party for party in kept.parties}
    given_parties = {party.role: party for party in turn.parties}
    parties = []
    for role in document.parties:
        party = old_parties.get(role, blank_party(role))
        if role in given_parties:
            values = given_parties[role].model_dump(exclude={"role"})
            party = party.model_copy(update={k: v for k, v in values.items() if v.strip()})
        parties.append(party)
    return Draft(document_id=document.id, terms=terms, parties=parties)


def missing_fields(draft: Draft) -> list[str]:
    """Human-readable labels of the fields still blank."""
    labels = [name for name, value in draft.terms.items() if not value.strip()]
    for party in draft.parties:
        for field, label in (("company", "company"), ("name", "signatory name"),
                             ("title", "signatory title"), ("notice_address", "notice address")):
            if not getattr(party, field).strip():
                labels.append(f"{party.role} {label}")
    return labels


def follow_on_question(question: str, draft: Draft) -> str:
    """The LLM's question, or a fallback when it forgot to ask while information is missing."""
    if question.strip():
        return question
    if draft.document_id is None:
        return "Which document would you like to create?"
    missing = missing_fields(draft)
    return f"Could you tell me the {missing[0]}?" if missing else ""


def document_section(draft: Draft) -> str:
    if draft.document_id is None:
        return "No document is chosen yet."
    document = DOCUMENTS[draft.document_id]
    return DOCUMENT_SECTION.format(
        name=document.name, id=document.id, draft=draft.model_dump_json(by_alias=True)
    )


def catalog_line(document: Document) -> str:
    return (
        f"- {document.id}: {document.name} - {document.description} "
        f"Parties: {', '.join(document.parties)}. Terms: {', '.join(document.terms)}."
    )


def system_message(draft: Draft) -> dict[str, str]:
    catalog = "\n".join(catalog_line(d) for d in DOCUMENTS.values())
    content = SYSTEM_PROMPT.format(
        catalog=catalog, today=date.today().isoformat(), document_section=document_section(draft)
    )
    return {"role": "system", "content": content}


@router.post("/chat")
def chat(body: ChatRequest, user: CurrentUser) -> ChatTurn:
    """Send the conversation to the LLM and return its reply, next question and updated draft.
    Once a document is chosen, it is saved to the user's documents with the conversation."""
    messages = [system_message(body.draft), *(m.model_dump() for m in body.messages)]
    turn_model = TURN_MODELS.get(body.draft.document_id, LlmTurn)
    response = completion(
        model=MODEL,
        messages=messages,
        response_format=turn_model,
        reasoning_effort="low",
        extra_body=EXTRA_BODY,
    )
    turn = parse_turn(response.choices[0].message.content, turn_model, body.draft)
    # No document in the answer (e.g. an unsupported request) keeps the current draft.
    draft = to_draft(turn, body.draft) if turn.document_id else body.draft
    question = follow_on_question(turn.question, draft)
    saved_id = body.saved_id
    if draft.document_id:
        reply = {"role": "assistant", "content": "\n\n".join(x for x in (turn.reply, question) if x)}
        messages = [*(m.model_dump() for m in body.messages), reply]
        saved_id = save_draft(user.id, saved_id, draft.model_dump(by_alias=True), messages)
    return ChatTurn(reply=turn.reply, question=question, draft=draft, saved_id=saved_id)
