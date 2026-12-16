"""Justice Canada connector on saved excerpts of the laws-lois-xml files (no network)."""

from pathlib import Path

import pytest

lxml = pytest.importorskip("lxml")  # the source parsers need the ingest extra

from lexcore.ingest.sources import justice_ca  # noqa: E402
from lexcore.leangen import doc_name  # noqa: E402

RAW = Path(__file__).parent / "fixtures" / "raw"
EN = "eng/acts/B-1.01/section/413"
FR = "fra/lois/B-1.01/article/413"


def parse(name, doc):
    provs, meta = justice_ca.parse_act_xml((RAW / name).read_bytes(), doc, "https://example/x")
    return {p["id"]: p for p in provs}, meta


@pytest.fixture(scope="module")
def en():
    return parse("justice-ca-eng-B-1.01-s413-excerpt.xml", EN)


@pytest.fixture(scope="module")
def fr():
    return parse("justice-ca-fra-B-1.01-a413-excerpt.xml", FR)


def test_ids_paths_headings_and_as_of(en):
    d, meta = en
    assert meta.as_of == "2026-10-16" and meta.doc == EN and meta.licence == "OGL-Canada-2.0"
    pre = "justice-ca:" + EN
    assert list(d)[:5] == [pre, pre + "(1)", pre + "(1)(a)", pre + "(1)(b)", pre + "(1)(c)"]
    assert d[pre]["heading"] == "Restriction on deposit taking"
    assert d[pre + "(1)"]["text"] == "A bank shall not accept deposits in Canada unless"
    assert d[pre + "(1)(a)"]["path"] == ["section/413", "(1)", "(a)"]
    assert d[pre + "(2)"]["text"] == "[Repealed, 2001, c. 9, s. 102]"
    assert d[pre + "(3)"]["heading"] == "Deposits that fall below $150,000"
    assert "lang" not in d[pre]


def test_formula_parts_are_separated(en):
    d, _ = en
    t = d["justice-ca:" + EN + "(3)"]["text"]
    assert "A/B ≤ 0.01 where A is the sum" in t


def test_in_section_references_resolve(en):
    d, _ = en
    pre = "justice-ca:" + EN
    assert d[pre + "(3)"]["refs"] == [pre + "(1)(b)", pre + "(1)(c)"]
    assert d[pre + "(1)(c)"]["refs"] == [pre + "(3)"]
    assert d[pre + "(1)(b)"]["refs"] == []  # "subsection 26.03(1) of that Act" is another Act
    assert [m["kind"] for m in d[pre + "(1)"]["exception_markers"]] == ["unless"]


def test_french_labels_language_and_ids(fr):
    d, meta = fr
    pre = "justice-ca:" + FR
    assert meta.doc == FR
    p = d[pre + "(1)(b)"]
    assert p["path"] == ["article/413", "(1)", "(b)"] and p["lang"] == "fr"
    assert p["text"].startswith("si, n’étant pas une institution membre")


def test_parse_doc_and_lean_names():
    assert justice_ca.parse_doc(EN) == ("eng", "acts", "B-1.01", "section", "413")
    with pytest.raises(ValueError):
        justice_ca.parse_doc("eng/acts/B-1.01/article/413")
    with pytest.raises(ValueError):
        justice_ca.parse_doc("B-1.01 s 413")
    assert doc_name("justice-ca", EN) == "B_1_01_s413_en"
    assert doc_name("justice-ca", FR) == "B_1_01_art413_fr"
    assert justice_ca.norm_label("a)") == "(a)"
