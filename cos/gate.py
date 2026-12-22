"""Approval gate: what an agent may do alone, what needs a yes, what it never does."""

from __future__ import annotations

import re

OK = "ok"
NEEDS_APPROVAL = "needs-approval"
NEVER = "never"


def _has_word(text: str, word: str) -> bool:
    return re.search(r"\b" + re.escape(word.lower()) + r"(?:s|es|d|ed|ing|[a-z](?:ed|ing))?\b", text) is not None


def check(action: str, approvals: dict) -> tuple[str, str]:
    """Classify a planned action, written in plain words.

    Returns (verdict, reason). Credentials win over everything: an agent
    never types a password, even with a yes. The person enters it.
    """
    text = action.lower()
    for word in approvals["never"]:
        if _has_word(text, word):
            return NEVER, f"mentions {word!r}: the person enters credentials themselves"
    for word in approvals["irreversible"]:
        if _has_word(text, word):
            return NEEDS_APPROVAL, f"{word!r} can't be undone: prepare it, then wait for a yes on the exact action"
    return OK, "reversible: go ahead and log it"
