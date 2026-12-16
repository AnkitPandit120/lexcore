"""e-Gov law API v2 connector on a saved JSON answer (no network)."""

import json
from datetime import date
from pathlib import Path
from types import SimpleNamespace

import pytest

from lexcore.ingest.manifest import attribution
from lexcore.ingest.sources import egov
from lexcore.leangen import doc_name

RAW = Path(__file__).parent / "fixtures" / "raw"
PRE = "egov:323AC0000000025/article/33-2"
DOC = "323AC0000000025/article/33_2"


def _data() -> dict:
    return json.loads((RAW / "egov-323AC0000000025-art33_2.json").read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def a33_2():
    provs, meta = egov.parse_law_json(_data(), DOC)
    return {p["id"]: p for p in provs}, meta


def test_ids_paths_text_and_as_of(a33_2):
    d, meta = a33_2
    assert meta.as_of == "2026-11-30" and meta.licence == "PDL-1.0"
    assert list(d) == [
        PRE,
        PRE + "(1)",
        *(PRE + f"(1)({r})" for r in ["i", "ii", "iii", "iv", "v"]),
    ]
    assert d[PRE]["heading"] == "（金融機関の登録）"
    assert d[PRE + "(1)(iv)"]["path"] == ["article/33-2", "(1)", "(iv)"]
    assert d[PRE + "(1)(i)"]["text"] == "書面取次ぎ行為"
    assert d[PRE + "(1)"]["text"].startswith("金融機関は、")
    assert all(p["lang"] == "ja" and p["exception_markers"] == [] for p in d.values())
    assert d[PRE + "(1)"]["source_url"] == "https://laws.e-gov.go.jp/law/323AC0000000025#Mp-At_33_2"


def test_labels():
    assert egov._label("Paragraph", "2") == "(2)"
    assert egov._label("Item", "14") == "(xiv)"
    assert egov._label("Item", "3_2") == "(iii-2)"
    assert egov._label("Subitem1", "2") == "(b)"


def test_wrong_article_or_repealed_is_refused():
    with pytest.raises(LookupError):
        egov.parse_law_json(_data(), "323AC0000000025/article/29")
    data = _data()
    data["revision_info"]["repeal_status"] = "Repeal"
    with pytest.raises(LookupError):
        egov.parse_law_json(data, DOC)


def test_ingest_asks_for_one_article_and_the_as_of_version():
    seen = []

    class F:
        def get(self, url, accept=None, headers=None):
            seen.append(url)
            raw = (RAW / "egov-323AC0000000025-art33_2.json").read_bytes()
            return SimpleNamespace(content=raw, retrieved_at="2026-12-16T00:00:00Z")

    provs, meta = egov.ingest(DOC, as_of=date(2026, 12, 1), fetcher=F())
    assert seen == [
        "https://laws.e-gov.go.jp/api/2/law_data/323AC0000000025"
        "?law_full_text_format=json&elm=MainProvision-Article_33_2&asof=2026-12-01"
    ]
    assert meta.retrieved_at == "2026-12-16T00:00:00Z" and len(provs) == 7


def test_parse_doc_names_and_attribution():
    assert egov.parse_doc("323AC0000000025/article/33_2") == ("323AC0000000025", "33_2")
    with pytest.raises(ValueError):
        egov.parse_doc("FIEA Art. 29")
    assert doc_name("egov", "323AC0000000025/article/29") == "Fiea_art29"
    assert doc_name("egov", "419M60000002052/article/117") == "Law419M60000002052_art117"
    text = attribution("egov", [{"retrieved_at": "2026-12-16T10:00:00Z"}])
    assert text.startswith("出典：e-Gov法令検索") and "used on 16 December 2026" in text
