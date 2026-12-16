"""Hong Kong e-Legislation connector on a saved HKLM XML excerpt (no network)."""

import io
import zipfile
from datetime import date
from pathlib import Path
from types import SimpleNamespace

import pytest

lxml = pytest.importorskip("lxml")  # the source parsers need the ingest extra

from lexcore.ingest.sources import hkel  # noqa: E402
from lexcore.leangen import doc_name  # noqa: E402

RAW = Path(__file__).parent / "fixtures" / "raw"
PRE = "hkel:en/cap571/section/114"


def _xml() -> bytes:
    return (RAW / "hkel-en-cap571-s114-excerpt.xml").read_bytes()


@pytest.fixture(scope="module")
def s114():
    provs, meta = hkel.parse_chapter_xml(_xml(), "en/cap571/section/114", "2026-11-16")
    return {p["id"]: p for p in provs}, meta


def test_ids_paths_and_as_of(s114):
    d, meta = s114
    assert meta.as_of == "2026-11-16" and meta.licence == "DATA.GOV.HK-terms"
    assert d[PRE + "(1)"]["text"] == "Subject to subsections (2), (5) and (6), no person shall—"
    assert d[PRE + "(4)(b)(ii)"]["path"] == ["section/114", "(4)", "(b)", "(ii)"]
    assert len(d) == 28
    # numbering and editorial notes are not part of the text
    assert not any(p["text"].startswith("(") for p in d.values())


def test_references_and_markers(s114):
    d, _ = s114
    assert d[PRE + "(1)"]["refs"] == [PRE + "(2)", PRE + "(5)", PRE + "(6)"]
    assert d[PRE + "(2)(a)"]["refs"] == ["hkel:en/cap571/section/116"]
    assert d[PRE + "(2)(c)"]["refs"] == ["hkel:en/cap571/section/95(2)"]
    assert PRE + "(6)(a)" in d[PRE + "(7)"]["refs"] and PRE + "(6)(b)" in d[PRE + "(7)"]["refs"]
    assert [m["kind"] for m in d[PRE + "(1)"]["exception_markers"]] == ["subject_to"]


def test_pending_versions_are_skipped():
    xml = _xml().decode("utf-8")
    start = xml.index("<section ")
    end = xml.index("</section>") + len("</section>")
    pending = xml[start:end].replace('status="operational"', 'status="pending"', 1)
    both = (xml[:end] + pending + xml[end:]).encode("utf-8")
    provs, _ = hkel.parse_chapter_xml(both, "en/cap571/section/114", "2026-11-16")
    assert len(provs) == 28
    only_pending = (xml[:start] + pending + xml[end:]).encode("utf-8")
    with pytest.raises(LookupError):
        hkel.parse_chapter_xml(only_pending, "en/cap571/section/114", "2026-11-16")


def test_parse_doc_zip_url_and_names():
    assert hkel.parse_doc("en/cap571/section/114") == ("en", "571", "114")
    with pytest.raises(ValueError):
        hkel.parse_doc("SFO s 114")
    assert hkel.zip_url("en", "571").endswith("hkel_c_leg_cap_301_cap_600_en.zip")
    assert hkel.zip_url("zh-Hant", "32").endswith("hkel_c_leg_cap_1_cap_300_zh-Hant.zip")
    assert hkel.member_pattern("en", "571").match("cap_571_en_c/cap_571_20261116000000_en_c.xml")
    assert doc_name("hkel", "en/cap571/section/114") == "Cap571_s114_en"
    assert doc_name("hkel", "zh-Hant/cap571/section/114") == "Cap571_s114_zh"


class _ZipFetcher:
    """Serves byte ranges of an in-memory ZIP, as the DATA.GOV.HK host does."""

    def __init__(self, blob: bytes):
        self.blob, self.ranges = blob, []

    def get(self, url, accept=None, headers=None):
        spec = headers["Range"].removeprefix("bytes=")
        self.ranges.append(spec)
        if spec.startswith("-"):
            part = self.blob[int(spec) :]
        else:
            a, b = (int(x) for x in spec.split("-"))
            part = self.blob[a : b + 1]
        return SimpleNamespace(content=part, retrieved_at="2026-12-16T00:00:00Z")


def test_ingest_reads_the_latest_member_by_range():
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("cap_1_en_c/cap_1_20260101000000_en_c.xml", b"<other/>")
        z.writestr("cap_571_en_c/cap_571_20250101000000_en_c.xml", b"<stale/>")
        z.writestr("cap_571_en_c/cap_571_20261116000000_en_c.xml", _xml())
    fetcher = _ZipFetcher(buf.getvalue())
    provs, meta = hkel.ingest("en/cap571/section/114", fetcher=fetcher)
    assert meta.as_of == "2026-11-16" and meta.retrieved_at == "2026-12-16T00:00:00Z"
    assert len(provs) == 28 and len(fetcher.ranges) == 3
    assert provs[0]["source_url"] == "https://www.elegislation.gov.hk/hk/cap571!en"
    with pytest.raises(LookupError):
        hkel.ingest("en/cap571/section/114", as_of=date(2026, 1, 1), fetcher=fetcher)


def test_fetcher_accepts_partial_content_only_for_range_requests(tmp_path):
    httpx = pytest.importorskip("httpx")
    from lexcore.ingest.http import Fetcher, FetchError

    def handler(request):
        if request.url.path == "/robots.txt":
            return httpx.Response(404)
        return httpx.Response(206, content=b"PART", headers={"content-type": "application/zip"})

    f = Fetcher(tmp_path, min_interval=0, retries=1)
    f._client = httpx.Client(transport=httpx.MockTransport(handler))
    url = "https://example.test/x.zip"
    resp = f.get(url, accept="application/zip", headers={"Range": "bytes=0-3"})
    assert resp.status == 206 and resp.content == b"PART"
    cached = f.get(url, accept="application/zip", headers={"Range": "bytes=0-3"})
    assert cached.from_cache and cached.status == 206
    with pytest.raises(FetchError):
        f.get(url, accept="application/zip")
