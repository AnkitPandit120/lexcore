import json
import shutil
from datetime import date

import pytest

from lexcore import drift, registry
from lexcore.hashing import text_sha256
from lexcore.ingest import core
from lexcore.ingest.core import read_corpus
from lexcore.ingest.http import FetchBlocked, FetchError, FetchRateLimited

from .conftest import CORPUS, REPO

S21 = "legislation-uk/ukpga-2000-8-section-21.jsonl"


def entry():
    return drift.resolve_doc(CORPUS, "ukpga/2000/8/section/21")


def test_resolve_doc_by_name_path_or_stem():
    for name in ("ukpga/2000/8/section/21", S21, S21[:-6], "ukpga-2000-8-section-21"):
        assert drift.resolve_doc(CORPUS, name)["path"] == S21
    with pytest.raises(KeyError):
        drift.resolve_doc(CORPUS, "nope")


def test_unchanged_text_is_not_drift():
    pinned = read_corpus(CORPUS / S21)
    d = drift.compare(entry(), pinned, json.loads(json.dumps(pinned)))
    assert d.status == "unchanged" and not d.changed


def amended():
    pinned = read_corpus(CORPUS / S21)
    fresh = json.loads(json.dumps(pinned))
    p = next(x for x in fresh if x["id"].endswith("21(3)"))
    p["text"] = p["text"].replace("capable of having", "likely to have")
    p["sha256"] = text_sha256(p["text"])
    fresh.append({**fresh[-1], "id": fresh[-1]["id"] + "(new)"})
    return pinned, fresh


def test_changed_provision_is_drift_with_diff_and_citers():
    pinned, fresh = amended()
    d = drift.compare(entry(), pinned, fresh)
    assert d.status == "drift"
    assert [c["id"] for c in d.changed] == ["legislation-uk:ukpga/2000/8/section/21(3)"]
    assert any(ln.startswith("+") and "likely to have" in ln for ln in d.changed[0]["diff"])
    assert d.added and not d.removed
    body = drift.issue_body(d, registry.citers(REPO), "https://example.invalid/run")
    assert body.startswith(drift.issue_marker(d))
    assert "Nothing has been re-pinned" in body
    assert "uk.fsma.s21.territorial-limit" in body and "Lexcore.UK.FSMA.S21" in body
    assert "```diff" in body
    assert drift.issue_title(d) == "Source drift: legislation-uk ukpga/2000/8/section/21"


def test_withheld_text_is_never_put_in_an_issue():
    pinned, fresh = amended()
    e = {**entry(), "store_text": False}
    d = drift.compare(e, pinned, fresh)
    assert "diff" not in d.changed[0]
    assert "likely to have" not in drift.issue_body(d, {})


@pytest.mark.parametrize(
    "exc,status",
    [
        (FetchBlocked("HTTP 403 from x"), "check_by_hand"),
        (FetchRateLimited("HTTP 429 (rate limited) for x"), "check_by_hand"),
        (FetchError("giving up on x"), "error"),
    ],
)
def test_refusals_are_not_drift(monkeypatch, exc, status):
    def boom(*a, **k):
        raise exc

    monkeypatch.setattr(core, "ingest", boom)
    d = drift.check_doc(CORPUS, entry(), fetcher=object())
    assert d.status == status and not d.changed


def test_record_and_stale(tmp_path):
    root = tmp_path / "corpus"
    shutil.copytree(CORPUS, root)
    data = json.loads((root / "MANIFEST.json").read_text())
    for d in data["docs"]:
        d["checked_at"] = None
    (root / "MANIFEST.json").write_text(json.dumps(data))
    ok = drift.DocDrift(S21, "legislation-uk", "ukpga/2000/8/section/21", "unchanged")
    bad = drift.DocDrift("eurlex/32023R1114.jsonl", "eurlex", "32023R1114", "check_by_hand")
    assert drift.record(root, [ok, bad], date(2026, 12, 1)) == [S21]
    m = {d["path"]: d for d in json.loads((root / "MANIFEST.json").read_text())["docs"]}
    assert m[S21]["checked_at"] == "2026-12-01"
    assert m["eurlex/32023R1114.jsonl"]["checked_at"] is None
    stale = {d["path"] for d in drift.stale(root, 30, date(2026, 12, 16))}
    assert S21 not in stale and "eurlex/32023R1114.jsonl" in stale
    assert S21 in {d["path"] for d in drift.stale(root, 10, date(2026, 12, 16))}
