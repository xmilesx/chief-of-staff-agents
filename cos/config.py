"""Load cos.toml. Falls back to the defaults below when no file is found."""

from __future__ import annotations

import tomllib
from pathlib import Path

DEFAULTS = {
    "routing": {"tiers": ["script", "small-model", "general-model", "senior-model"]},
    "usage": {"low_power_at": 90, "no_new_builds_at": 95, "hard_stop_at": 99},
    "approvals": {
        "safe": ["read", "open", "list", "search", "find", "check", "compare", "draft", "write", "save", "log"],
        "irreversible": ["submit", "send", "sent", "pay", "paid", "payment", "delete", "remove",
                         "publish", "post", "push", "buy", "bought", "sign"],
        "never": ["password", "passcode", "one-time code"],
    },
    "evals": {"max_error_rate": 0.05, "min_sample": 20},
    "briefs": {
        "builder": ["Goal", "Inputs", "Output", "Done means", "Guardrails", "Model", "Review"],
        "review": ["What to review", "Source of truth", "Checks", "Verdict"],
        "rulebook": ["Writing", "Sources", "Approvals", "Records", "Usage"],
    },
}


def find_config(start: Path | None = None) -> Path | None:
    here = (start or Path.cwd()).resolve()
    for folder in [here, *here.parents]:
        candidate = folder / "cos.toml"
        if candidate.is_file():
            return candidate
    return None


def load(path: Path | None = None) -> dict:
    cfg = {k: dict(v) for k, v in DEFAULTS.items()}
    path = path or find_config()
    if path:
        with open(path, "rb") as fh:
            for section, values in tomllib.load(fh).items():
                cfg.setdefault(section, {}).update(values)
    return cfg
