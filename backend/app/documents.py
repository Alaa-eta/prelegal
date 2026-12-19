"""Supported legal documents, read from catalog.json and the templates at import time."""

import json
import re
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PARTY_ROLES = ("Provider", "Customer", "Partner", "Company")
DEFAULT_PARTIES = ("Party 1", "Party 2")
TERM_PATTERN = re.compile(r'<span class="\w+_link">([^<]+)</span>')


@dataclass(frozen=True)
class Document:
    id: str
    name: str
    description: str
    filename: str
    parties: tuple[str, ...]
    terms: tuple[str, ...]


def strip_possessive(term: str) -> str:
    return re.sub(r"[’']s?$", "", term.strip())


def extract_fields(markdown: str) -> tuple[tuple[str, ...], tuple[str, ...]]:
    """Split the template's referenced cover-page fields into party roles and other terms."""
    names = list(dict.fromkeys(strip_possessive(m) for m in TERM_PATTERN.findall(markdown)))
    parties = tuple(name for name in PARTY_ROLES if name in names) or DEFAULT_PARTIES
    terms = tuple(
        n for n in names
        if n not in PARTY_ROLES and not (n.endswith("s") and n[:-1] in names)  # plural duplicate
    )
    return parties, terms


def load_documents() -> dict[str, Document]:
    """One Document per catalog template. Cover-page templates belong to their main document."""
    catalog = json.loads((ROOT / "catalog.json").read_text())
    documents = {}
    for entry in catalog["templates"]:
        if entry["filename"].endswith("-coverpage.md"):
            continue
        path = ROOT / entry["filename"]
        parties, terms = extract_fields(path.read_text())
        name = entry["name"].removesuffix(" - Standard Terms")
        documents[path.stem] = Document(
            path.stem, name, entry["description"], entry["filename"], parties, terms
        )
    return documents


DOCUMENTS = load_documents()
