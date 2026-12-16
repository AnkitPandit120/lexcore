import re

from lexcore import leangen
from lexcore.corpus import read_jsonl
from lexcore.ingest.manifest import load_manifest

from .conftest import CORPUS, REPO


def test_generated_lean_is_fresh():
    assert leangen.stale_files(REPO) == [], "run `lexcore gen-lean` and commit"


def test_names_are_unique_valid_identifiers():
    ident = re.compile(r"^[A-Za-z][A-Za-z0-9_]*$")
    for entry in load_manifest(CORPUS)["docs"]:
        provs = read_jsonl(CORPUS / entry["path"])
        names = leangen.names_for(provs)
        assert len(set(names.values())) == len(provs)
        assert all(ident.match(n) for n in names.values())
        mod, rel = leangen.module_path(entry["source"], entry["doc"])
        assert rel == mod.replace(".", "/") + ".lean"


def test_known_names():
    def name(path):
        entry = next(e for e in load_manifest(CORPUS)["docs"] if e["path"] == path)
        provs = {p.id: p for p in read_jsonl(CORPUS / path)}
        return entry, leangen.names_for(list(provs.values()))

    e, n = name("legislation-uk/ukpga-2000-8-section-21.jsonl")
    assert leangen.module_path(e["source"], e["doc"])[0] == (
        "Lexcore.Corpus.LegislationUK.Ukpga_2000_8_s21"
    )
    assert n["legislation-uk:ukpga/2000/8/section/21(2A)"] == "s21_2A"
    assert n["legislation-uk:ukpga/2000/8/section/21(1)(a)"] == "s21_1_a"
    e, n = name("ecfr/17-CFR-230.144.jsonl")
    assert leangen.module_path(e["source"], e["doc"])[0] == "Lexcore.Corpus.Ecfr.CFR17_230_144"
    assert n["ecfr:17-CFR-230.144(d)(1)(ii)"] == "s230_144_d_1_ii"
    e, n = name("uscode/15-USC-77q.jsonl")
    assert leangen.module_path(e["source"], e["doc"])[0] == "Lexcore.Corpus.Uscode.USC15_77q"
    assert n["uscode:15-USC-77q(b)"] == "s77q_b"
    e, n = name("eurlex/32023R1114.jsonl")
    assert n["eurlex:32023R1114:art63(5)(a)"] == "art63_5_a"


def test_generated_pins_match_corpus():
    text = (REPO / "Lexcore/Corpus/LegislationUK/Ukpga_2000_8_s21.lean").read_text()
    for p in read_jsonl(CORPUS / "legislation-uk/ukpga-2000-8-section-21.jsonl"):
        assert f'id := "{p.id}"' in text and f'sha256 := "{p.sha256}"' in text
