"""Model routing: script first, the cheapest model that passes, escalate on failure."""

from __future__ import annotations


def next_tier(tiers: list[str], failed: list[str], floor: str | None = None) -> str:
    """Return the tier the next attempt should use.

    tiers  -- cheapest first, from cos.toml
    failed -- tiers whose output already failed a check on this task
    floor  -- the cheapest tier allowed for this task (a brief can say a
              script can't do it, for example)

    Returns "person" when every tier has failed: the task goes to To Review
    instead of being retried forever.
    """
    unknown = [t for t in [*failed, *([floor] if floor else [])] if t not in tiers]
    if unknown:
        raise ValueError(f"unknown tier {unknown[0]!r}; tiers are: {', '.join(tiers)}")
    start = tiers.index(floor) if floor else 0
    for tier in tiers[start:]:
        if tier not in failed:
            return tier
    return "person"
