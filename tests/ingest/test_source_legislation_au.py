"""Federal Register of Legislation connector on a saved EPUB excerpt (no network)."""

from pathlib import Path

import pytest

lxml = pytest.importorskip("lxml")  # the source parsers need the ingest extra

from lexcore.ingest.manifest import attribution  # noqa: E402
from lexcore.ingest.sources import legislation_au  # noqa: E402
from lexcore.leangen import doc_name  # noqa: E402

RAW = Path(__file__).parent / "fixtures" / "raw"
PRE = "legislation-au:C2004A00818/section/911A"


@pytest.fixture(scope="module")
def s911a():
    xhtml = (RAW / "legislation-au-C2004A00818-s911A-excerpt.xhtml").read_text(encoding="utf-8")
    provs, meta = legislation_au.parse_section_xhtml(
        xhtml, "C2004A00818", "911A", "2026-12-04", "https://example/911A"
    )
    return {p["id"]: p for p in provs}, meta


def test_ids_kinds_and_as_of(s911a):
    d, meta = s911a
    assert meta.as_of == "2026-12-04" and meta.licence == "CC-BY-4.0"
    assert d[PRE]["heading"] == "Need for an Australian financial services licence"
    assert d[PRE + "(1)"]["text"].startswith("Subject to this section, a person who carries on")
    assert d[PRE + "(2)(a)(ii)"]["path"] == ["section/911A", "(2)", "(a)", "(ii)"]
    assert d[PRE + "(1)[note:2]"]["kind"] == "guidance"
    assert d[PRE + "(6)[def:information-service]"]["kind"] == "definition"
    assert d[PRE + "(6)[def:information-service](d)"]["text"].startswith("any other service")


def test_continuations_and_notes_attach_to_their_unit(s911a):
    d, _ = s911a
    # "provided that ..." after (2)(b)(ii) continues (2)(b), not (ii)
    assert "provided that the offer" in d[PRE + "(2)(b)"]["text"]
    assert "provided that" not in d[PRE + "(2)(b)(ii)"]["text"]
    # a note after the last paragraph of (2) belongs to (2); a note to a paragraph to it
    assert d[PRE + "(2)[note:1]"]["text"].startswith("Note 1: A defendant bears")
    assert PRE + "(2)(a)[note:1]" in d


def test_references_and_markers(s911a):
    d, _ = s911a
    assert d[PRE + "(2)(ba)"]["refs"] == [PRE + "(2)(b)"]
    assert d[PRE + "(1)[note:2]"]["refs"] == ["legislation-au:C2004A00818/section/1311(1)"]
    assert [m["kind"] for m in d[PRE + "(1)"]["exception_markers"]] == ["subject_to"]
    assert any(m["kind"] == "exemption" for m in d[PRE + "(2)"]["exception_markers"])


def test_parse_doc_names_and_attribution():
    assert legislation_au.parse_doc("C2004A00818/section/911A") == ("C2004A00818", "911A")
    with pytest.raises(ValueError):
        legislation_au.parse_doc("Corporations Act s 911A")
    assert doc_name("legislation-au", "C2004A00818/section/911A") == "C2004A00818_s911A"
    text = attribution("legislation-au", [{"retrieved_at": "2026-12-04T10:00:00Z"}])
    assert text.startswith("Sourced from the Federal Register of Legislation at 4 December 2026.")
