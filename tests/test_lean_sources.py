"""No escape hatches in the Lean library (comments and docstrings stripped first)."""

import re

from .conftest import REPO

BANNED = ("sorry", "admit", "native_decide", "ofReduceBool")


def code_of(path):
    text = path.read_text(encoding="utf-8")
    text = re.sub(r"/-.*?-/", "", text, flags=re.S)  # block comments and docstrings
    text = re.sub(r'"(?:[^"\\]|\\.)*"', '""', text)  # string literals (legal text, quotes)
    return re.sub(r"--.*", "", text)


def test_no_escape_hatches():
    files = sorted((REPO / "Lexcore").rglob("*.lean")) + sorted((REPO / "scripts").glob("*.lean"))
    assert files
    for f in files:
        code = code_of(f)
        for bad in BANNED:
            assert not re.search(rf"\b{bad}\b", code), f"{f.relative_to(REPO)} uses {bad}"
        assert not re.search(r"^\s*axiom\s", code, flags=re.M), f"{f} declares an axiom"
