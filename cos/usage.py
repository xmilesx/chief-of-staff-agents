"""Low-power mode near the usage cap, and auto-resume after the weekly reset."""

from __future__ import annotations

from datetime import datetime

NORMAL = "normal"
LOW_POWER = "low-power"          # skip optional production jobs
NO_NEW_BUILDS = "no-new-builds"  # finish what's running, start nothing new
STOPPED = "stopped"              # only the jobs that keep the system alive


def mode(percent: float, limits: dict, now: datetime | None = None,
         reset_at: datetime | None = None) -> str:
    """Return the mode the system runs in.

    percent is a reading taken before the reset. reset_at is the next reset
    as of that reading. Once now passes it, the reading is stale, usage is
    back to zero and work resumes straight away, not at the next convenient
    slot. Pass a fresh percent and the new reset time after that.
    """
    if now is not None and reset_at is not None and now >= reset_at:
        return NORMAL
    if percent >= limits["hard_stop_at"]:
        return STOPPED
    if percent >= limits["no_new_builds_at"]:
        return NO_NEW_BUILDS
    if percent >= limits["low_power_at"]:
        return LOW_POWER
    return NORMAL


def may_start(job_kind: str, current_mode: str) -> bool:
    """job_kind is "system" (keeps the system running) or "production"."""
    if job_kind == "system":
        return True
    return current_mode == NORMAL
