from __future__ import annotations

from pathlib import Path
from typing import Any

from lexcore.corpus import ExceptionMarker, Provision
from lexcore.hashing import text_sha256

REPO = Path(__file__).resolve().parents[1]
CORPUS = REPO / "corpus"


def provision(
    pid: str, text: str = "Some provision text.", markers: list[tuple] = (), **kw: Any
) -> Provision:
    ms = []
    for mid, kind, mtext in markers:
        start = text.index(mtext) if mtext in text else 0
        ms.append(
            ExceptionMarker(marker_id=mid, kind=kind, span=(start, start + len(mtext)), text=mtext)
        )
    fields = dict(
        id=pid,
        source="test",
        doc="T",
        kind="rule",
        text=text,
        sha256=text_sha256(text),
        exception_markers=ms,
        licence="test",
    )
    fields.update(kw)
    return Provision(**fields)
