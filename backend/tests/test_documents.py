from app.documents import DOCUMENTS, extract_fields


def test_every_catalog_document_is_loaded_except_cover_pages():
    assert len(DOCUMENTS) == 11
    assert "Mutual-NDA-coverpage" not in DOCUMENTS
    assert DOCUMENTS["Mutual-NDA"].name == "Mutual Non-Disclosure Agreement"


def test_every_document_has_two_parties_and_some_terms():
    for document in DOCUMENTS.values():
        assert len(document.parties) == 2, document.id
        assert document.terms, document.id


def test_party_roles_come_from_the_template():
    assert DOCUMENTS["CSA"].parties == ("Provider", "Customer")
    assert DOCUMENTS["Partnership-Agreement"].parties == ("Partner", "Company")
    assert DOCUMENTS["Mutual-NDA"].parties == ("Party 1", "Party 2")


def test_extract_fields_cleans_possessives_and_plural_duplicates():
    markdown = (
        '<span class="coverpage_link">Customer’s</span> '
        '<span class="coverpage_link">Provider</span> '
        '<span class="orderform_link">Subscription Period</span> '
        '<span class="orderform_link">Subscription Periods</span> '
        '<span class="keyterms_link">Fees</span>'
    )
    parties, terms = extract_fields(markdown)
    assert parties == ("Provider", "Customer")
    assert terms == ("Subscription Period", "Fees")


def test_extract_fields_defaults_parties_when_template_names_none():
    parties, terms = extract_fields('<span class="coverpage_link">Purpose</span>')
    assert parties == ("Party 1", "Party 2")
    assert terms == ("Purpose",)
