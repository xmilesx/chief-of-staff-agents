"""Approval gate: what an agent may do alone, what needs a yes, what it never does.

The gate fails closed. An action is ok only when it leads with a verb on the
safe list and mentions nothing risky. Anything the gate doesn't recognise
waits for a yes, so a new way of describing a payment is held, not waved
through.
"""

from __future__ import annotations

import re

OK = "ok"
NEEDS_APPROVAL = "needs-approval"
NEVER = "never"

# "read the list; then order flour" is two steps. Each one is judged.
_STEPS = re.compile(r";|\bthen\b|\n")


def _pattern(word: str) -> str:
    """A word and its plain endings: pay/pays/paying, delete/deleted/deleting,
    submit/submitted. Irregular forms (paid, sent) go in the list themselves."""
    word = word.lower()
    if word.endswith("e") and word.isalpha():
        return re.escape(word[:-1]) + r"(?:e|es|ed|ing)"
    return re.escape(word) + r"(?:s|es|ed|ing|[a-z](?:ed|ing))?"


def _has_word(text: str, word: str) -> bool:
    return re.search(r"\b" + _pattern(word) + r"\b", text) is not None


def _leads_with(step: str, words: list[str]) -> bool:
    return any(re.match(_pattern(w) + r"\b", step) for w in words)


def check(action: str, approvals: dict) -> tuple[str, str]:
    """Classify a planned action, written in plain words.

    Returns (verdict, reason), checked in this order:
    1. never: it mentions a credential. No yes changes that.
    2. needs-approval: it mentions a word on the irreversible list.
    3. ok: every step leads with a verb on the safe list.
    4. needs-approval: anything else. Unknown is not the same as safe.
    """
    text = action.lower().strip()
    for word in approvals["never"]:
        if _has_word(text, word):
            return NEVER, f"mentions {word!r}: the person enters credentials themselves"
    for word in approvals["irreversible"]:
        if _has_word(text, word):
            return NEEDS_APPROVAL, f"{word!r} can't be undone: prepare it, then wait for a yes on the exact action"
    steps = [s.strip(" ,.:") for s in _STEPS.split(text)]
    steps = [s for s in steps if s]
    if not steps:
        return NEEDS_APPROVAL, "empty action: say what you plan to do"
    for s in steps:
        if not _leads_with(s, approvals["safe"]):
            first = s.split()[0]
            return NEEDS_APPROVAL, (f"{first!r} isn't on the safe list: wait for a yes, "
                                    "or start the action with the safe verb it really is")
    return OK, "safe verb, nothing irreversible: go ahead and log it"
