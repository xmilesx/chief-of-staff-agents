"""Repo checks that run on every rebuild: writing rules and broken links."""

from __future__ import annotations

import re
from pathlib import Path

EM_DASH = "\u2014"
LINK = re.compile(r"\]\(([^)#\s]+)(?:#[^)]*)?\)")
SKIP = {".git", ".pytest_cache", "__pycache__", "node_modules"}


def markdown_files(root: Path) -> list[Path]:
    return sorted(p for p in root.rglob("*.md") if not SKIP & set(p.parts))


def check_file(path: Path) -> list[str]:
    problems = []
    for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if EM_DASH in line:
            problems.append(f"{path}:{n}: em dash")
        for target in LINK.findall(line):
            if "://" in target or target.startswith("mailto:"):
                continue
            if not (path.parent / target).exists():
                problems.append(f"{path}:{n}: broken link {target}")
    return problems
