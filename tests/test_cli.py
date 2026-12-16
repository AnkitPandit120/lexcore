import json

from lexcore.cli import main


def test_verify(capsys):
    assert main(["verify"]) == 0
    assert capsys.readouterr().out.startswith("OK:")


def test_list_and_stale(capsys):
    assert main(["list", "--json"]) == 0
    docs = json.loads(capsys.readouterr().out)
    assert {d["source"] for d in docs} >= {"legislation-uk", "ecfr", "eurlex"}
    assert main(["list", "--stale", "--days", "36500"]) == 0


def test_show(capsys):
    pid = "legislation-uk:ukpga/2000/8/section/21(2)(a)"
    assert main(["show", pid, "--json"]) == 0
    out = json.loads(capsys.readouterr().out)
    assert out["sha256_verified"] is True and out["text"] == "A is an authorised person; or"
    assert out["lean"] == "Lexcore.Corpus.LegislationUK.Ukpga_2000_8_s21.s21_2_a"
    assert any(c["module"] == "Lexcore.UK.FSMA.S21" for c in out["cited_by"])
    assert main(["show", "no:such"]) == 1


def test_gen_lean_check_registry_and_observations(capsys):
    assert main(["gen-lean", "--check"]) == 0
    assert main(["registry", "--check"]) == 0
    assert main(["observations", "Lexcore.UK.FSMA.S21"]) == 0
    assert "[carve-out] uk.fsma.s21.authorised-person" in capsys.readouterr().out


def test_guide(capsys):
    assert main(["guide", "--json"]) == 0
    g = json.loads(capsys.readouterr().out)
    assert g["guide_version"] == 1 and {c["name"] for c in g["commands"]} >= {
        "verify",
        "list",
        "show",
        "fetch",
    }


def test_fetch_needs_a_doc(capsys):
    assert main(["fetch"]) == 2
