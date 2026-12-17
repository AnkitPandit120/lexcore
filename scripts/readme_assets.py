# ruff: noqa: E501  (SVG templates are easier to read unwrapped)
"""Regenerate the README images in docs/assets/readme/.

Run from the repository root:

    uv run python scripts/readme_assets.py

It writes hand-built SVGs in the Esploro palette:

- banner-light.svg, banner-dark.svg: the header banner;
- coverage.svg: documents, provisions and formalised modules per jurisdiction, counted from
  corpus/MANIFEST.json and index/registry.json;
- terminal.svg: the real output of `lexcore verify` and `lexcore show`, run now;
- session.svg: a recorded `claude -p` session with the lexcore plugin (session.json). The
  excerpt shown must be verbatim substrings of the recorded answer; the script checks this.

Only the standard library is used, so the script runs wherever lexcore does.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
import textwrap
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "assets" / "readme"

INK = "#14324f"
INK_900 = "#0d2338"
GOLD = "#b79b52"
GOLD_600 = "#9c8340"
PAPER = "#fbfaf7"
MUTED = "#5b6b7b"
RULE = "#e4dfd2"

SERIF = "Georgia, 'Times New Roman', serif"
SANS = "-apple-system, 'Segoe UI', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace"

# Jurisdiction of each corpus source, in the order the README lists them.
JURISDICTIONS = {
    "UK": ("United Kingdom", ["legislation-uk"]),
    "EU": ("European Union", ["eurlex"]),
    "US": ("United States", ["ecfr", "uscode"]),
    "CA": ("Canada", ["justice-ca"]),
    "AU": ("Australia", ["legislation-au"]),
    "HK": ("Hong Kong", ["hkel"]),
    "JP": ("Japan", ["egov"]),
}


def x(s: str) -> str:
    return escape(s, quote=True)


def logo(tx: float, ty: float, size: float) -> str:
    """The Esploro mark (esploro-group/.github profile/assets/logo.svg), scaled."""
    k = size / 512
    return f"""<g transform="translate({tx} {ty}) scale({k:.4f})">
  <rect width="512" height="512" rx="104" fill="url(#mark)"/>
  <path d="M104 392 H408" stroke="#ffffff" stroke-opacity="0.22" stroke-width="16"
    stroke-linecap="round"/>
  <path d="M104 352 L208 272 L288 304 L404 150" fill="none" stroke="{GOLD}" stroke-width="32"
    stroke-linecap="round" stroke-linejoin="round"/>
  <circle cx="208" cy="272" r="17" fill="{INK_900}" stroke="{GOLD}" stroke-width="12"/>
  <circle cx="288" cy="304" r="17" fill="{INK_900}" stroke="{GOLD}" stroke-width="12"/>
  <circle cx="404" cy="150" r="38" fill="{GOLD}"/>
</g>"""


MARK_DEFS = (
    '<linearGradient id="mark" x1="0" y1="0" x2="1" y2="1">'
    '<stop offset="0" stop-color="#1e4468"/><stop offset="1" stop-color="#0d2338"/>'
    "</linearGradient>"
)


def banner(dark: bool) -> str:
    bg, fg, sub, edge = (
        (INK_900, PAPER, "#c9d2dc", "#24405c") if dark else (PAPER, INK, MUTED, RULE)
    )
    codes = "  ·  ".join(JURISDICTIONS)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="240"
  viewBox="0 0 1200 240" role="img"
  aria-label="lexcore: financial regulation, word for word. Pinned to the official text, watched for changes, modelled in Lean.">
<defs>{MARK_DEFS}</defs>
<rect x="0.5" y="0.5" width="1199" height="239" rx="18" fill="{bg}" stroke="{edge}"/>
<rect x="56" y="196" width="72" height="4" rx="2" fill="{GOLD}"/>
{logo(56, 52, 120)}
<text x="208" y="118" font-family="{SERIF}" font-size="76" font-weight="700" fill="{fg}"
  letter-spacing="-1">lexcore</text>
<text x="210" y="160" font-family="{SERIF}" font-size="26" fill="{fg}">Financial regulation, word for word.</text>
<text x="210" y="196" font-family="{SANS}" font-size="17" fill="{sub}">Pinned to the official text · watched for changes · modelled in Lean</text>
<text x="1144" y="70" text-anchor="end" font-family="{SANS}" font-size="15" font-weight="600"
  fill="{GOLD_600 if not dark else GOLD}" letter-spacing="2">{x(codes)}</text>
<text x="1144" y="196" text-anchor="end" font-family="{SERIF}" font-size="16"
  fill="{sub}">Esploro Group</text>
</svg>
"""


def coverage() -> str:
    manifest = json.loads((ROOT / "corpus" / "MANIFEST.json").read_text())
    registry = json.loads((ROOT / "index" / "registry.json").read_text())
    by_source = {s: j for j, (_, srcs) in JURISDICTIONS.items() for s in srcs}
    rows = {j: {"docs": 0, "provs": 0, "mods": 0, "obs": 0} for j in JURISDICTIONS}
    for d in manifest["docs"]:
        if d["source"] not in by_source:
            raise SystemExit(f"readme_assets: no jurisdiction for source {d['source']!r}")
        r = rows[by_source[d["source"]]]
        r["docs"] += 1
        r["provs"] += d["provisions"]
    for m in registry["modules"]:
        j = m["module"].split(".")[1]
        if j not in rows:
            raise SystemExit(f"readme_assets: no jurisdiction for module {m['module']!r}")
        rows[j]["mods"] += 1
        rows[j]["obs"] += len(m["observations"])
    tot = {k: sum(r[k] for r in rows.values()) for k in ("docs", "provs", "mods", "obs")}

    w, tile_w, tile_h, gap, left, top = 1200, 152, 176, 12, 40, 112
    tiles = []
    for i, (j, (name, _)) in enumerate(JURISDICTIONS.items()):
        r = rows[j]
        tx = left + i * (tile_w + gap)
        tiles.append(f"""<g transform="translate({tx} {top})">
  <rect width="{tile_w}" height="{tile_h}" rx="12" fill="#ffffff" stroke="{RULE}"/>
  <rect width="{tile_w}" height="6" rx="3" fill="{GOLD}"/>
  <text x="16" y="46" font-family="{SERIF}" font-size="30" font-weight="700" fill="{INK}">{j}</text>
  <text x="16" y="68" font-family="{SANS}" font-size="12.5" fill="{MUTED}">{x(name)}</text>
  <text x="16" y="102" font-family="{SANS}" font-size="14" fill="{INK}"><tspan font-weight="700">{r["docs"]}</tspan> document{"s" if r["docs"] != 1 else ""}</text>
  <text x="16" y="124" font-family="{SANS}" font-size="14" fill="{INK}"><tspan font-weight="700">{r["provs"]:,}</tspan> provisions</text>
  <text x="16" y="146" font-family="{SANS}" font-size="14" fill="{INK}"><tspan font-weight="700">{r["mods"]}</tspan> Lean module{"s" if r["mods"] != 1 else ""}</text>
  <text x="16" y="164" font-family="{SANS}" font-size="12" fill="{MUTED}">{r["obs"]} observations</text>
</g>""")
    h = top + tile_h + 56
    summary = (
        f"{tot['docs']} documents · {tot['provs']:,} provisions, each hash-checked · "
        f"{tot['mods']} Lean modules · {tot['obs']} written observations"
    )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}"
  role="img" aria-label="Coverage by jurisdiction. {x(summary)}.">
<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="18" fill="{PAPER}" stroke="{RULE}"/>
<text x="{left}" y="56" font-family="{SERIF}" font-size="28" font-weight="700" fill="{INK}">What the corpus covers today</text>
<text x="{left}" y="86" font-family="{SANS}" font-size="15" fill="{MUTED}">{x(summary)}</text>
{chr(10).join(tiles)}
<text x="{left}" y="{h - 22}" font-family="{SANS}" font-size="12.5" fill="{MUTED}">Counted from corpus/MANIFEST.json and index/registry.json by scripts/readme_assets.py. More G20 sources are planned in register/.</text>
</svg>
"""


def run_lexcore(*args: str) -> str:
    exe = Path(sys.executable).parent / "lexcore"
    cmd = [str(exe) if exe.exists() else "lexcore", *args]
    res = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, check=True)
    return res.stdout.rstrip("\n")


def terminal() -> str:
    show_id = "legislation-uk:ukpga/2000/8/section/21(3)"
    sessions = [
        ("lexcore verify", run_lexcore("verify")),
        (f'lexcore show "{show_id}"', run_lexcore("show", show_id)),
    ]
    cols, cw, lh, pad = 112, 8.1, 21, 28
    lines: list[tuple[str, str]] = []
    for cmd, out in sessions:
        lines.append(("cmd", cmd))
        for raw in out.splitlines():
            indent = len(raw) - len(raw.lstrip(" "))
            wrapped = textwrap.wrap(
                raw,
                cols,
                subsequent_indent=" " * (indent + 2 if indent else 0),
                break_on_hyphens=False,
                break_long_words=True,
            ) or [""]
            lines.extend(("out", w) for w in wrapped)
        lines.append(("out", ""))
    lines.pop()
    w = int(cols * cw + 2 * pad)
    top = 52
    h = top + len(lines) * lh + pad
    body = []
    for i, (kind, text) in enumerate(lines):
        y = top + 16 + i * lh
        if kind == "cmd":
            body.append(
                f'<text x="{pad}" y="{y}" fill="{GOLD}" xml:space="preserve">$ '
                f'<tspan fill="{PAPER}" font-weight="700">{x(text)}</tspan></text>'
            )
        elif text:
            body.append(
                f'<text x="{pad}" y="{y}" fill="#d3dbe4" xml:space="preserve">{x(text)}</text>'
            )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}"
  role="img" aria-label="Real terminal output: lexcore verify re-hashes the corpus; lexcore show prints FSMA 2000 s21(3) with its sha256, source, Lean name and the observation that cites it.">
<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="14" fill="{INK_900}" stroke="#2a4663"/>
<circle cx="24" cy="22" r="6" fill="#3b5672"/><circle cx="44" cy="22" r="6" fill="#3b5672"/><circle cx="64" cy="22" r="6" fill="#3b5672"/>
<text x="{w - pad}" y="27" text-anchor="end" font-family="{SANS}" font-size="12.5" fill="#8fa1b3">real output, generated by scripts/readme_assets.py</text>
<g font-family="{MONO}" font-size="13.5">
{chr(10).join(body)}
</g>
</svg>
"""


# ---- session card ---------------------------------------------------------------------------

TOKEN = re.compile(r"(\*\*.+?\*\*|`[^`]+`)")


Chunk = list[tuple[str, str]]  # one visual word: (text, style) runs with no space between


def styled_words(text: str) -> list[Chunk]:
    """Split markdown-ish text into words, each a list of (text, style) runs.

    Style is plain, bold or code. Runs not separated by a space stay in one word, so the
    rendered text keeps the answer's exact spacing.
    """
    chunks: list[Chunk] = []
    glue = False
    for part in TOKEN.split(text):
        if not part:
            continue
        if part.startswith("**") and part.endswith("**"):
            style, part = "bold", part[2:-2]
        elif part.startswith("`") and part.endswith("`"):
            style, part = "code", part[1:-1]
        else:
            style = "plain"
        for i, word in enumerate(part.split(" ")):
            if i == 0 and glue and word and chunks:
                chunks[-1].append((word, style))
            elif word:
                chunks.append([(word, style)])
        glue = not part.endswith(" ")
    return chunks


def wrap_styled(words: list[Chunk], width: int) -> list[list[Chunk]]:
    lines: list[list[Chunk]] = [[]]
    n = 0
    for chunk in words:
        size = sum(len(t) for t, _ in chunk)
        if lines[-1] and n + 1 + size > width:
            lines.append([])
            n = 0
        n += size + (1 if lines[-1] else 0)
        lines[-1].append(chunk)
    return lines


def tspans(line: list[Chunk]) -> str:
    out = []
    for i, chunk in enumerate(line):
        if i:
            out.append(" ")
        for text, style in chunk:
            if style == "bold":
                out.append(f'<tspan font-weight="700" fill="{INK_900}">{x(text)}</tspan>')
            elif style == "code":
                out.append(f'<tspan font-family="{MONO}" fill="{GOLD_600}">{x(text)}</tspan>')
            else:
                out.append(x(text))
    return "".join(out)


def session() -> str:
    data = json.loads((OUT / "session.json").read_text())
    for part in data["excerpt"]:
        if part not in data["answer"]:
            raise SystemExit("readme_assets: session excerpt is not verbatim from the answer")
    w, pad = 960, 36
    inner = w - 2 * pad
    els: list[str] = []
    y = 40

    els.append(
        f'<text x="{pad}" y="{y}" font-family="{SANS}" font-size="13" fill="{MUTED}">'
        f"Real session · claude -p with the lexcore plugin · {x(data['date'])} · "
        f"answer trimmed only where marked …</text>"
    )
    y += 26
    # the prompt
    p_lines = wrap_styled(styled_words(data["prompt"]), 98)
    box_h = 22 * len(p_lines) + 26
    els.append(f'<rect x="{pad}" y="{y}" width="{inner}" height="{box_h}" rx="12" fill="{INK}"/>')
    els.append(
        f'<text x="{pad + 18}" y="{y + 29}" font-family="{SANS}" font-size="12" '
        f'font-weight="700" fill="{GOLD}" letter-spacing="1">YOU</text>'
    )
    for i, line in enumerate(p_lines):
        els.append(
            f'<text x="{pad + 64}" y="{y + 30 + i * 22}" font-family="{SANS}" font-size="16" '
            f'fill="{PAPER}">{tspans(line)}</text>'
        )
    y += box_h + 26
    # the tool calls the agent made
    calls = []
    for c in data["tool_calls"]:
        name = c["name"].rsplit("__", 1)[-1]
        arg = c["input"].get("skill") or c["input"].get("id") or c["input"].get("provision") or ""
        arg = arg.replace("legislation-uk:ukpga/2000/8/section/", "s")
        calls.append(f"{name}({arg})")
    els.append(
        f'<text x="{pad}" y="{y}" font-family="{SANS}" font-size="12" font-weight="700" '
        f'fill="{GOLD_600}" letter-spacing="1">CLAUDE, USING THE PLUGIN</text>'
    )
    y += 20
    for line in textwrap.wrap("  →  ".join(calls), 112):
        els.append(
            f'<text x="{pad}" y="{y}" font-family="{MONO}" font-size="12.5" fill="{MUTED}">'
            f"{x(line)}</text>"
        )
        y += 18
    y += 14
    # the answer excerpt
    for k, part in enumerate(data["excerpt"]):
        for para in part.split("\n\n"):
            if para.startswith("> "):
                q_lines = wrap_styled(styled_words(para[2:]), 96)
                qh = 26 * len(q_lines) + 12
                els.append(f'<rect x="{pad}" y="{y - 18}" width="4" height="{qh}" fill="{GOLD}"/>')
                for line in q_lines:
                    els.append(
                        f'<text x="{pad + 20}" y="{y}" font-family="{SERIF}" font-size="17" '
                        f'font-style="italic" fill="{INK_900}">{tspans(line)}</text>'
                    )
                    y += 26
                y += 14
            elif para.startswith("legislation-") or "\nsha256 " in para:
                for raw in para.split("\n"):
                    for line in textwrap.wrap(raw, 116, subsequent_indent="  "):
                        els.append(
                            f'<text x="{pad}" y="{y}" font-family="{MONO}" font-size="12.5" '
                            f'fill="{INK}" xml:space="preserve">{x(line)}</text>'
                        )
                        y += 18
                y += 14
            else:
                for line in wrap_styled(styled_words(para), 120):
                    els.append(
                        f'<text x="{pad}" y="{y}" font-family="{SANS}" font-size="15" '
                        f'fill="{INK}">{tspans(line)}</text>'
                    )
                    y += 22
                y += 12
        els.append(
            f'<text x="{pad}" y="{y + 2}" font-family="{SANS}" font-size="18" '
            f'fill="{MUTED}">…</text>'
        )
        y += 34 if k < len(data["excerpt"]) - 1 else 12
    h = y + 16
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}"
  role="img" aria-label="A real Claude Code session with the lexcore plugin. Asked whether the UK ban on financial promotions applies to an ad from outside the UK, Claude quotes FSMA 2000 section 21(3) verbatim with its id, verified sha256, version date and source, and gives lexcore's recorded reading, noting it has had no legal review.">
<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="18" fill="{PAPER}" stroke="{RULE}"/>
{chr(10).join(els)}
</svg>
"""


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    files = {
        "banner-light.svg": banner(dark=False),
        "banner-dark.svg": banner(dark=True),
        "coverage.svg": coverage(),
        "terminal.svg": terminal(),
        "session.svg": session(),
    }
    for name, svg in files.items():
        (OUT / name).write_text(svg)
        print(f"wrote {(OUT / name).relative_to(ROOT)} ({len(svg.encode()):,} bytes)")


if __name__ == "__main__":
    main()
