import shutil

from lexcore.checks import check
from lexcore.cli import main

from .conftest import REPO

S21 = "Lexcore/Corpus/LegislationUK/Ukpga_2000_8_s21.lean"


def copy_lean(tmp_path):
    shutil.copytree(REPO / "Lexcore", tmp_path / "Lexcore")
    shutil.copy(REPO / "Lexcore.lean", tmp_path / "Lexcore.lean")
    return tmp_path


def test_main_passes(capsys):
    assert check(REPO) == []
    assert main(["check-imports"]) == 0
    assert capsys.readouterr().out.startswith("OK:")


def test_unimported_module_is_named(tmp_path):
    root = copy_lean(tmp_path)
    (root / "Lexcore" / "Foo.lean").write_text("def foo := 1\n", encoding="utf-8")
    assert check(root) == [
        "Lexcore/Foo.lean: not imported from Lexcore.lean (never built or audited)"
    ]


def test_missing_hash_line_is_named(tmp_path):
    root = copy_lean(tmp_path)
    f = root / S21
    lines = f.read_text(encoding="utf-8").splitlines(keepends=True)
    i = next(i for i, ln in enumerate(lines) if ln.startswith("  sha256 := "))
    f.write_text("".join(lines[:i] + lines[i + 1 :]), encoding="utf-8")
    errs = check(root)
    assert len(errs) == 1 and errs[0].startswith(S21) and "no sha256 hash" in errs[0]


def test_missing_header_is_named(tmp_path):
    root = copy_lean(tmp_path)
    f = root / S21
    f.write_text(f.read_text(encoding="utf-8").replace("content digest", "digest"), "utf-8")
    assert check(root) == [f"{S21}: module docstring has no content digest hash"]
