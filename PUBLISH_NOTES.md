# Publish notes

Local only. Nothing has been pushed. This file is for you, not for readers: the last step of the checklist removes it from the public repo (or keep it if you want it there).

## What's ready

- README for how the system works now, same layout and voice as v1: Chief of Staff, parallel builders with briefs, one rulebook, model routing, two review passes, approvals and no passwords, the record with change and miss logs, scheduled runs and the morning brief, low power and auto-resume, recovery after a restart, shared-artifact rules, one-command rebuild, spot-check evals.
- `rules.md` is the single rulebook, in sections.
- Roles: `roles/builder.md`, `roles/reviewer.md`, `roles/chief-of-staff.md`, `roles/grader.md` and the scheduled jobs.
- Templates: builder brief, review brief, rulebook skeleton, changes log, miss log.
- `cos/`: small Python checks, standard library only (Python 3.11+). 68 tests pass. `make check` runs everything.
- The approval gate fails closed: ok only for actions that lead with a safe verb, a yes for anything irreversible or unrecognised, never for credentials.
- `examples/`: sample bakery price-sheet briefs, a spot-check sheet, saved states and a walkthrough. All sample data.
- `docs/claude-agents.md`, `skill/chief-of-staff/SKILL.md`, `CHANGELOG.md`, `LESSONS.md`.
- `LICENSE` is the full standard MIT text, and the README ends with a Disclaimer (as is, you answer for your agents, the gate is not a security control, no affiliation with Anthropic or any model provider).
- Two reviews ran on it: an Opus pass (commit 28c5aaf) and a Fable pass (the commit after it).

## Ready-to-push checklist

Do these in order. Stop at the first one that fails.

1. **Companion repos exist and are public.** Open both links in a private browser window. Each must load, not 404:
   - `https://github.com/xmilesx/agent-team-board`
   - `https://github.com/xmilesx/agent-token-manager`
   As of this review neither was finished, so this step is not done. If you push this repo first, remove the Companions section from the README until they're live.
2. **Companion descriptions match.** The README says the board is where agents post finished work and what's waiting on you, and the token manager tracks usage by job, splits overhead from production and runs low-power mode. Read each companion's README and fix the two lines here if they differ. Check that each companion links back to this repo.
3. **Lessons are yours.** Read `LESSONS.md` top to bottom. Every row should be something that happened in your system. Cut any row you don't recognise. The rows added in v2 that no reviewer could check against your records: one review let mistakes through, rules drifted across files, builders guessed, a restart lost work, two agents overwrote each other, work stalled at the reset, a role change broke something, output looked right and wasn't.
4. **Reading list.** Two links were opened and checked (Anthropic's evals article and its long-running harness article). Three lines say "link not kept" (Warp, the process reading, the chief of staff read-back). Add the links if you have them, or leave the lines as they are.
5. **Intro line.** It no longer mentions a young child or an education business. That's on purpose. Leave it unless you want either back.
6. **Model names.** The FAQ says small, general and senior tiers without product names. Name the Claude models only if you want to.
7. **Numbers.** The schedule times and the 90 / 95 / 99 limits are your current ones. Change them in `cos.toml` and `rules.md` if they've moved.
8. **Fresh-clone check passes.**
   ```bash
   rm -rf /tmp/cos-check && git clone /home/claude/oss/chief-of-staff-agents /tmp/cos-check
   cd /tmp/cos-check && python3 -m pip install pytest && make check && python3 examples/walkthrough.py
   ```
   Expect `check: pass (0 problems)` and 68 tests passed.
9. **Nothing private.** This returns nothing:
   ```bash
   git grep -niE "@gmail|/Users/|password *=|api[_-]?key|token *=" -- . ':!PUBLISH_NOTES.md'
   ```
10. **Version and date.** In `CHANGELOG.md`, change `2.0.0 (unreleased)` to `2.0.0` with the day you push.
11. **This file.** Decide whether it goes public. To leave it out: `git rm PUBLISH_NOTES.md && git commit -m "Remove publish notes"`.
12. **Push.**
    ```bash
    cd /home/claude/oss/chief-of-staff-agents
    git status            # clean
    git log --oneline -4
    git push origin main  # git branch --show-current shows the branch if it isn't main
    ```
13. **After the push.** Open the repo page. Check the diagram draws, the two companion links load, and the two article links in `LESSONS.md` load.

## Optional, not done

- A GitHub Actions workflow that runs `make check` on every push. It needs a token with the workflow scope to push, so it was left out.
