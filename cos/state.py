"""Saved agent state, so work survives a session restart.

Each agent writes one JSON file after every step:
    {"agent": "...", "brief": "...", "status": "running|waiting|done|failed",
     "step": 3, "next": "what to do next, in one line", "outputs": [...],
     "updated": "ISO time"}
After a restart, the Chief of Staff reads the folder and resumes every agent
that isn't done, from its next step, instead of starting over.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

OPEN = {"running", "waiting", "failed"}


def save(folder: Path, agent: str, **fields) -> Path:
    if not agent or Path(agent).name != agent or agent.startswith("."):
        raise ValueError(f"agent name must be a plain file name, got {agent!r}")
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"{agent}.json"
    current = json.loads(path.read_text()) if path.exists() else {"agent": agent, "outputs": []}
    current.update(fields)
    current["updated"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    tmp = folder / f"{agent}.json.tmp"
    tmp.write_text(json.dumps(current, indent=2))
    tmp.replace(path)  # atomic: a crash never leaves half a file
    return path


def to_resume(folder: Path) -> list[dict]:
    """Every agent that isn't done, oldest update first."""
    agents = []
    for path in sorted(folder.glob("*.json")):
        try:
            data = json.loads(path.read_text())
        except ValueError as err:
            raise ValueError(f"{path.name} isn't valid JSON ({err}): fix or remove it, then resume") from None
        if data.get("status") in OPEN:
            agents.append(data)
    return sorted(agents, key=lambda a: a.get("updated", ""))
