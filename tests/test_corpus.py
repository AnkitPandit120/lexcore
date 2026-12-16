from typing import get_args

import pytest

from lexcore.corpus import (
    Corpus,
    CorpusError,
    MarkerKind,
    default_corpus_dir,
    read_jsonl,
    split_marker_ref,
    write_jsonl,
)
from lexcore.hashing import normalise_text, text_sha256

from .conftest import CORPUS, provision


def test_normalise_and_hash():
    assert normalise_text("  a\n\tb   c  d ") == "a b c d"
    assert normalise_text("a b") == "a b"  # Unicode whitespace collapses too
    assert text_sha256("a  b") == text_sha256(" a\nb ")
    assert text_sha256("a b") != text_sha256("ab")
    assert text_sha256("") == "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"


def test_roundtrip(tmp_path):
    p = provision("t:1", "Do X unless Y.", markers=[("m1", "unless", "unless Y")], extra="kept")
    write_jsonl(tmp_path / "src" / "doc.jsonl", [p])
    (back,) = read_jsonl(tmp_path / "src" / "doc.jsonl")
    assert back == p and back.model_extra["extra"] == "kept"
    assert back.marker("m1").span == (5, 13) and back.marker("m9") is None
    assert back.marker_refs() == ["t:1#m1"]
    c = Corpus.load(["src/doc", "src/missing"], [tmp_path / "nope", tmp_path])
    assert "t:1" in c and c.sha256_of("t:1") == p.sha256 and c.doc_of("t:1") == "src/doc"
    assert c.missing_docs == ["src/missing"] and c.sha256_of("t:2") is None


def test_bad_jsonl(tmp_path):
    f = tmp_path / "bad.jsonl"
    f.write_text('{"id": "x"}\n')
    with pytest.raises(CorpusError, match=r"bad\.jsonl:1"):
        read_jsonl(f)


def test_withheld_text_has_no_computed_hash():
    assert provision("t:1", "", store_text=False).computed_sha256() is None
    c = Corpus.from_provisions([provision("t:1"), provision("t:1")])
    assert c.duplicates == ["t:1"]


def test_split_marker_ref():
    assert split_marker_ref("fca:COBS 4.12A.13R#m1") == ("fca:COBS 4.12A.13R", "m1")
    for bad in ("nohash", "#m1", "x#"):
        with pytest.raises(ValueError):
            split_marker_ref(bad)


def test_marker_kinds_match_the_detector():
    from lexcore.ingest.markers import MARKER_KINDS

    assert get_args(MarkerKind) == MARKER_KINDS


def test_default_corpus_dir(monkeypatch, tmp_path):
    assert default_corpus_dir().resolve() == CORPUS.resolve()
    monkeypatch.setenv("LEXCORE_CORPUS", str(tmp_path))
    assert default_corpus_dir() == tmp_path
