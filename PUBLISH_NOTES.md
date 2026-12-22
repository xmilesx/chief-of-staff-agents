# Publish notes

Local only. Nothing has been pushed.

## What's ready

- README rewritten for how the system works now, same layout and voice as v1: Chief of Staff, parallel builders with briefs, one rulebook, model routing, two review passes, approvals and no passwords, the record with change and miss logs, scheduled runs and the morning brief, low power and auto-resume, recovery after a restart, shared-artifact rules, one-command rebuild, spot-check evals.
- `rules.md` is now the single rulebook, in sections.
- New roles: `roles/builder.md`, `roles/reviewer.md`. Updated: `roles/chief-of-staff.md`, `roles/grader.md`.
- New templates: builder brief, review brief, rulebook skeleton, changes log, miss log.
- `cos/`: small Python checks, standard library only (Python 3.11+). 49 tests pass. `make check` runs everything.
- `examples/`: sample bakery price-sheet briefs, a spot-check sheet, saved states and a walkthrough. All sample data.
- `docs/claude-agents.md`, `skill/chief-of-staff/SKILL.md`, `CHANGELOG.md`, `LESSONS.md` additions.

## What to check before pushing

1. The two companion links point to `github.com/xmilesx/agent-team-board` and `github.com/xmilesx/agent-token-manager`. Both must be public first, or the links 404. Check that the one-line descriptions in the README match what those repos do.
2. The intro line changed from v1. It no longer mentions a young child or an education business. Put either back if you want them.
3. The FAQ answer on models says small, general and senior tiers without product names. Name the Claude models if you want to.
4. The schedule times and the 90 / 95 / 99 thresholds are your current ones. Change them if they've moved.

## Push later

```bash
cd /home/claude/oss/chief-of-staff-agents
git log --oneline -3
git push origin main
```

If the default branch is `master`, push that instead (`git branch --show-current` shows which).
