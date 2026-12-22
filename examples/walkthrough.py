"""Walk one piece of work through the system, start to finish, with sample data.

Run from the repo root:  python3 examples/walkthrough.py
Nothing here calls a model or the network. Each step prints what the
Chief of Staff would see.
"""

from __future__ import annotations

import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from cos import briefs, config, coord, evals, gate, routing, state, usage  # noqa: E402

cfg = config.load(ROOT / "cos.toml")


def step(title: str) -> None:
    print(f"\n== {title}")


step("1. Check the builder brief before handing it over")
problems = briefs.check_file(ROOT / "examples/builder-brief-price-sheet.md", cfg["briefs"])
print("pass" if not problems else problems)

step("2. Is there room in the budget?")
m = usage.mode(72, cfg["usage"])
print(f"usage 72%: {m}, production may start: {usage.may_start('production', m)}")
m = usage.mode(96, cfg["usage"])
print(f"usage 96%: {m}, production may start: {usage.may_start('production', m)}")
m = usage.mode(96, cfg["usage"], now=datetime(2026, 1, 5, 8, 1), reset_at=datetime(2026, 1, 5, 8, 0))
print(f"usage 96% but the reset passed a minute ago: {m}")

step("3. Route: script first, escalate on failure")
tiers = cfg["routing"]["tiers"]
failed: list[str] = []
for attempt_passes in (False, True):
    tier = routing.next_tier(tiers, failed)
    print(f"try {tier}: {'pass' if attempt_passes else 'fail'}")
    if not attempt_passes:
        failed.append(tier)

step("4. The builder plans its actions; the gate sorts them")
for action in [
    "read the supplier price pages",
    "write outputs/price-sheet-this-week.md",
    "tidy up last month's supplier folder",
    "place an order with Supplier B",
    "log in with the bakery's password",
]:
    verdict, reason = gate.check(action, cfg["approvals"])
    print(f"{verdict:15} {action}  ({reason})")

step("5. Two agents publish to the same page")
page = coord.Store("# Monday page\n")
builder_change = lambda live: live + "- price sheet: ready\n"
board_change = lambda live: live + "- board: 3 items waiting\n"
version, stale = page.read()               # both agents read version 1
page.publish(version, board_change(stale))  # the board agent publishes first
try:
    page.publish(version, builder_change(stale))  # the builder's stale copy
except coord.Conflict as err:
    print(f"conflict: {err}. Re-read and re-apply, never overwrite.")
coord.publish_change(page, builder_change)  # reads live, re-applies, publishes
print(page.text.strip())

step("6. Review passes spot-check facts against sources")
report = evals.score_file(ROOT / "examples/spotcheck-sample.csv",
                          cfg["evals"]["max_error_rate"], cfg["evals"]["min_sample"])
print("\n".join(report.lines()))
print("-> back to the builder with the mismatched rows" if report.verdict != "pass" else "-> on to pass 2")

step("7. The session restarts. Who resumes?")
for a in state.to_resume(ROOT / "examples/state"):
    print(f"{a['agent']}: {a['status']}, next: {a['next']}")
