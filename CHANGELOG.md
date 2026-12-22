# Changelog

## 2.0.0 (2026-12-21)

The system as it runs now, kept generic.

- One Chief of Staff that writes briefs and starts builders in parallel, instead of one build run doing everything.
- Builder and reviewer roles (`roles/builder.md`, `roles/reviewer.md`).
- Two independent review passes before anything reaches the person: a strong general model, then a senior model.
- One rulebook (`rules.md`) with sections for writing, sources, approvals, records, usage, reviews and shared work.
- Model routing written down: script first, cheapest model that passes, one tier up on a failed check.
- Never type passwords, added to the rulebook and the approval gate.
- Low power at 90%, no new builds at 95%, hard stop at 99%, auto-resume after the reset.
- Recovery after a restart from saved agent state.
- Rules for several agents publishing to the same artifact.
- Templates: builder brief, review brief, rulebook skeleton, changes log, miss log.
- Record tabs: Changes, Evals, Reviews.
- `cos/`: small dependency-free checks (brief, gate, route, power, evals, resume, check) with tests.
- `make check`: one-command rebuild with regression tests. Says plainly when pytest is missing.
- The CLI reports an unknown tier name or a missing state folder instead of guessing.
- The gate also holds payment and checkout for a yes.
- The gate fails closed: an action is ok only when every step leads with a verb on the safe list in `cos.toml`. Anything it doesn't recognise waits for a yes. Word endings (deleting, removing, purchasing) and listed irregular forms (paid, sent, bought) are caught.
- Every CLI command reports a missing file, a bad date, a bad sheet or broken saved state in one line instead of a traceback.
- Saved state rejects agent names that are paths.
- `LESSONS.md` says plainly that its rows are observations from one system, and links the two Anthropic articles it draws on.
- Spot-check evals with error rates and a 95% range.
- `docs/claude-agents.md` and a skill wrapper.
- Full MIT license text and a Disclaimer section in the README.
- Links to the companion repos agent-team-board and agent-token-manager.

## 1.0.0

- First version: roles, house rules, record schema, change list and exit review templates, lessons.
