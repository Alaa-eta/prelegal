"""AI chat that drafts the Mutual NDA through conversation (PL-5)."""

from datetime import date
from typing import Literal

from fastapi import APIRouter
from litellm import completion
from pydantic import BaseModel

from app.nda import CamelModel, NdaFields

MODEL = "openrouter/openai/gpt-oss-120b"
EXTRA_BODY = {"provider": {"order": ["cerebras"]}}

SYSTEM_PROMPT = """You are Prelegal's assistant. You help the user complete a Mutual \
Non-Disclosure Agreement (the Common Paper Mutual NDA) through a friendly conversation.

Each turn:
- Read the user's message and update the NDA fields with anything they told you.
- Return ALL fields every time. Keep every current value the user has not asked to change.
- Leave a text field as an empty string until the user gives you its value. Never invent \
names, companies, titles or addresses.
- Then ask about one or two missing fields at a time, in plain language. Explain a term \
briefly if the user seems unsure.
- When every field is filled, say the NDA is ready to download and ask if anything \
should change.

The fields: purpose, effective date, MNDA term (expires after N years, or until \
terminated), term of confidentiality (N years, or perpetual), governing law (a US state), \
jurisdiction (city or county and state of the courts), modifications (optional), and for \
each of the two parties: company, signatory name, title and notice address.

Today is {today}. Current fields as JSON:
{fields}
"""

router = APIRouter(prefix="/api")


class Message(BaseModel):
    role: Literal["user", "assistant"]
    content: str


class ChatRequest(BaseModel):
    messages: list[Message]
    fields: NdaFields


class ChatTurn(CamelModel):
    """The structured output the LLM must return, and the endpoint's response."""

    reply: str
    fields: NdaFields


def system_message(fields: NdaFields) -> dict[str, str]:
    content = SYSTEM_PROMPT.format(
        today=date.today().isoformat(), fields=fields.model_dump_json(by_alias=True)
    )
    return {"role": "system", "content": content}


@router.post("/chat")
def chat(body: ChatRequest) -> ChatTurn:
    """Send the conversation to the LLM and return its reply with the updated fields."""
    messages = [system_message(body.fields), *(m.model_dump() for m in body.messages)]
    response = completion(
        model=MODEL,
        messages=messages,
        response_format=ChatTurn,
        reasoning_effort="low",
        extra_body=EXTRA_BODY,
    )
    return ChatTurn.model_validate_json(response.choices[0].message.content)
