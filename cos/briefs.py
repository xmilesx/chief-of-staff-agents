"""Check that a builder brief, review brief or rulebook has every section it needs.

A brief is a Markdown file. Its first heading says what it is
("# Builder brief: ...", "# Review brief: ...", "# Rulebook"), and each
required section is a "## " heading with something written under it.
"""

from __future__ import annotations

import re
from pathlib import Path

PLACEHOLDER = re.compile(r"<[^>\n]+>")


def kind_of(text: str) -> str | None:
    first = next((ln for ln in text.splitlines() if ln.startswith("# ")), "").lower()
    for kind in ("builder", "review", "rulebook"):
        if first.startswith(f"# {kind}"):
            return kind
    return None


def sections(text: str) -> dict[str, str]:
    out: dict[str, str] = {}
    current = None
    for line in text.splitlines():
        if line.startswith("## "):
            current = line[3:].strip()
            out[current] = ""
        elif current is not None:
            out[current] += line + "\n"
    return out


def check(text: str, required: dict, template: bool = False) -> list[str]:
    """Return a list of problems. An empty list means the brief passes.

    template=True allows <placeholders>; a real brief handed to an agent
    may not have any left.
    """
    kind = kind_of(text)
    if kind is None:
        return ["first heading must start with '# Builder brief', '# Review brief' or '# Rulebook'"]
    problems = []
    found = {name.lower(): body for name, body in sections(text).items()}
    for name in required[kind]:
        body = found.get(name.lower())
        if body is None:
            problems.append(f"missing section: {name}")
        elif not body.strip():
            problems.append(f"empty section: {name}")
    if not template:
        left = sorted(set(PLACEHOLDER.findall(text)))
        if left:
            problems.append("unfilled placeholders: " + ", ".join(left))
    return problems


def check_file(path: Path, required: dict, template: bool = False) -> list[str]:
    return check(path.read_text(encoding="utf-8"), required, template)
