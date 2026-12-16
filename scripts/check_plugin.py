#!/usr/bin/env python3
"""Check the Claude Code / Codex plugin files without any third-party package.

    python3 scripts/check_plugin.py

Checks that the manifests parse and agree, that `.mcp.json` runs `lexcore mcp`, that every
skill has a SKILL.md whose `name` matches its folder and which has a `description`, and that
every command has a description. `claude plugin validate .` is the full check; this one runs in
CI without the claude CLI.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXPECTED_SKILLS = {"lexcore-cite", "lexcore-check-coverage", "lexcore-formalise"}


def load(rel: str, errors: list[str]) -> dict:
    try:
        return json.loads((ROOT / rel).read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        errors.append(f"{rel}: {e}")
        return {}


def frontmatter(rel: str, errors: list[str]) -> tuple[dict[str, str], str]:
    m = re.match(r"---\n(.*?)\n---\n(.*)", (ROOT / rel).read_text(encoding="utf-8"), re.S)
    if not m:
        errors.append(f"{rel}: no YAML frontmatter")
        return {}, ""
    fields = {}
    for line in m.group(1).splitlines():
        key, sep, value = line.partition(":")
        if sep and not line.startswith(" "):
            fields[key.strip()] = value.strip()
    return fields, m.group(2)


def check() -> tuple[list[str], str]:
    errors: list[str] = []
    plugin = load(".claude-plugin/plugin.json", errors)
    market = load(".claude-plugin/marketplace.json", errors)
    mcp = load(".mcp.json", errors)

    name = plugin.get("name")
    if name != "lexcore":
        errors.append(f"plugin.json: name {name!r}, expected 'lexcore' (id lexcore@lexcore)")
    if market.get("name") != name:
        errors.append("marketplace.json: the marketplace name should equal the plugin name")
    for field in ("name", "owner", "plugins"):
        if field not in market:
            errors.append(f"marketplace.json: missing {field}")
    entries = [p for p in market.get("plugins", []) if p.get("name") == name]
    if len(entries) != 1:
        errors.append(f"marketplace.json: expected one entry named {name!r}")
    elif entries[0].get("source") not in ("./", "."):
        errors.append('marketplace.json: the entry\'s source should be the repository root, "./"')

    server = mcp.get("mcpServers", {}).get("lexcore")
    if not server:
        errors.append(".mcp.json: no mcpServers.lexcore entry")
    else:
        line = " ".join([server.get("command", ""), *server.get("args", [])])
        if "mcp" not in line or "lexcore" not in line:
            errors.append(".mcp.json: the lexcore server does not run `lexcore mcp`")
        if "CLAUDE_PLUGIN_ROOT" in line:
            errors.append(".mcp.json: Codex does not expand ${CLAUDE_PLUGIN_ROOT}; check inline")

    skills_dir = ROOT / "skills"
    found = {p.name for p in skills_dir.iterdir() if p.is_dir()} if skills_dir.is_dir() else set()
    errors += [f"skills/{s}/SKILL.md is missing" for s in sorted(EXPECTED_SKILLS - found)]
    for skill in sorted(found):
        rel = f"skills/{skill}/SKILL.md"
        if not (ROOT / rel).is_file():
            errors.append(f"{rel} is missing")
            continue
        fields, body = frontmatter(rel, errors)
        if fields.get("name") != skill:
            errors.append(f"{rel}: name {fields.get('name')!r} does not match its folder")
        if not fields.get("description"):
            errors.append(f"{rel}: no description")
        if len(body.splitlines()) > 150:
            errors.append(f"{rel}: over 150 lines; link to the docs instead of copying them")

    commands = sorted((ROOT / "commands").glob("*.md")) if (ROOT / "commands").is_dir() else []
    for cmd in commands:
        if not frontmatter(f"commands/{cmd.name}", errors)[0].get("description"):
            errors.append(f"commands/{cmd.name}: no description")
    summary = f"plugin {name}: {len(found)} skills, {len(commands)} command(s), manifests parse"
    return errors, summary


def main() -> int:
    errors, summary = check()
    if errors:
        print("\n".join("FAIL " + e for e in errors))
        return 1
    print("ok   " + summary)
    return 0


if __name__ == "__main__":
    sys.exit(main())
