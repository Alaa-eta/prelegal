"""Mutual NDA fields, mirroring NdaFields in frontend/app/utils/nda.ts."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field
from pydantic.alias_generators import to_camel


class CamelModel(BaseModel):
    """Uses camelCase in JSON so the frontend and the LLM see the same names."""

    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True)


class Party(CamelModel):
    name: str = Field(description="Full name of the person signing")
    title: str = Field(description="Job title of the person signing")
    company: str = Field(description="Legal company name")
    notice_address: str = Field(description="Email or postal address for legal notices")


class MndaTerm(CamelModel):
    type: Literal["expires", "until-terminated"]
    years: int = Field(description="Whole years, 1 to 99. Used only when type is 'expires'")


class ConfidentialityTerm(CamelModel):
    type: Literal["years", "perpetual"]
    years: int = Field(description="Whole years, 1 to 99. Used only when type is 'years'")


class NdaFields(CamelModel):
    purpose: str = Field(description="How Confidential Information may be used")
    effective_date: str = Field(description="ISO date YYYY-MM-DD")
    mnda_term: MndaTerm
    confidentiality_term: ConfidentialityTerm
    governing_law: str = Field(description="US state whose laws govern, e.g. Delaware")
    jurisdiction: str = Field(description="City or county and state of the courts, e.g. New Castle, DE")
    modifications: str = Field(description="Changes to the Standard Terms, empty if none")
    parties: list[Party] = Field(description="Exactly two parties: Party 1 then Party 2")
