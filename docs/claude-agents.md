# How a Claude agent uses this

There are three ways in. Most setups use all three.

## 1. As files the agent reads

This is the main one. The rulebook and role pages are plain Markdown, so any Claude chat, project or scheduled task can read them.

- **Chief of Staff chat:** put this in your preferences or project instructions: read `roles/chief-of-staff.md`, then `rules.md`, then the record, before answering anything. The role page's opening lines tell it what to check every session, including which agents to resume.
- **Builders:** when the Chief of Staff starts a subagent, the subagent's prompt is the filled-in builder brief plus one line: read `rules.md` first. The brief is the whole job. If it isn't in the brief or the rulebook, the builder asks.
- **Reviewers:** the prompt is the filled-in review brief and the path to the output. Pass 1 and pass 2 get the same brief; pass 2 also gets pass 1's notes. Pick a different model for each pass, and never the builder's own session.
- **Scheduled jobs:** each file in `roles/` is the prompt for one scheduled task. Write each one as a standalone instruction, since every run starts fresh with no memory of the chat.

## 2. As a skill

`skill/chief-of-staff/SKILL.md` wraps the role page as a Claude skill, so a chat loads it whenever you ask what to do next or hand it new work. Copy the folder into your skills and edit the paths to point at your copy of this repo.

## 3. From a shell

When the agent has a shell (Claude Code, or a code tool in a chat), it runs the checks itself:

| Moment | Command | What the agent does with the answer |
|---|---|---|
| Before handing over a brief | `python3 -m cos brief FILE` | Fixes every listed problem first |
| Before each attempt | `python3 -m cos route --failed T1,T2` | Runs the work on that tier, or puts it on To Review if the answer is person |
| Before any action it isn't sure of | `python3 -m cos gate "ACTION"` | Exit 0 go, exit 2 prepare and wait for a yes (irreversible, or not on the safe list), exit 3 stop and ask the person to do it |
| Before starting production work | `python3 -m cos power PERCENT` | Waits if production jobs may not start |
| After spot checks | `python3 -m cos evals FILE.csv` | Sends the work back if the verdict isn't pass |
| First thing after a restart | `python3 -m cos resume state/` | Restarts each listed agent from its next step |
| After changing a role, rule or template | `make check` | Doesn't ship the change until it passes |

The agent reads usage from your plan's usage page, never from memory, and passes the percent to `power`.

## Saving state from an agent

A builder with a shell can save its state in one line after each step:

```bash
python3 -c "from pathlib import Path; from cos import state; state.save(Path('state'), 'builder-prices', status='running', step=3, next='write the table', brief='briefs/price-sheet.md')"
```

Without a shell, it writes the same fields as a JSON file with its file tool. The format is in `cos/state.py`.

## Publishing to a shared page

Most doc and artifact tools take a base version when you publish and refuse if it's stale. That's the pattern in `cos/coord.py`: read the live version right before publishing, send your change against it, and on a refusal read again and re-apply your change. Never paste a copy you read at the start of the job.
