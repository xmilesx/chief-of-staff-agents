# chief-of-staff-agents

A template for running a business with a staff of AI agents, built inside Claude. You talk to one chat, the Chief of Staff. Behind it, builder agents work in parallel from written briefs, two reviewers who didn't build the work check it, and anything irreversible is set up to wait for your yes.

I built this to run a small online business and my daily operations from home, without sitting at the computer approving things all day. This repo is the system with everything personal removed: the roles, the rulebook, the record, the daily schedule, the brief templates and a few small checks in Python that the agents run on themselves.

## Quickstart (under 2 minutes)

You need Python 3.11 or newer. The walkthrough needs nothing else. `make check` also runs the tests, which need pytest (`python3 -m pip install pytest`).

```bash
git clone https://github.com/xmilesx/chief-of-staff-agents
cd chief-of-staff-agents
python3 examples/walkthrough.py   # one piece of work, start to finish, sample data
make check                        # the one-command rebuild: lint, briefs, tests
```

The walkthrough checks a brief, picks a model tier, sorts actions into allowed, needs-a-yes and never, settles two agents editing one page, scores a review's spot checks, and lists which agents to resume after a restart. No model or network calls.

## The shape

```mermaid
flowchart TD
    P[You] <--> C[Chief of Staff<br/>the only chat you talk to]
    C --> BR[Written briefs<br/>one per piece of work]
    BR --> B1[Builder 1]
    BR --> B2[Builder 2]
    BR --> B3[Builder 3]
    B1 & B2 & B3 --> R1[Review pass 1<br/>strong general model]
    R1 --> R2[Review pass 2<br/>senior model]
    R2 --> G{Irreversible?<br/>send, pay, delete, publish}
    G -- no --> T[Team Board and record]
    G -- yes --> A[Waits for your yes<br/>on the exact action]
    A --> T
    T --> P
    RB[(rules.md<br/>one rulebook)] -.read first.-> C & B1 & B2 & B3 & R1 & R2
```

The Chief of Staff doesn't build. It breaks a goal into pieces that don't share a file, writes a brief for each, starts the builders in parallel and brings back only what has passed both reviews. Every agent reads the same rulebook first.

## Seven rules that made it trustworthy

The first version was one big chat that planned, built and checked its own work. It reported work as done when it wasn't, and it forgot decisions overnight. These rules came out of an exit review of that chat and from running the system since.

1. **Done means the file exists and someone opened it.** An agent reports done only with the path and the time it read the file back.
2. **The chat that talks doesn't build.** The Chief of Staff writes briefs, builders build and reviewers review, so nobody grades their own work.
3. **Two reviews before you see anything.** A strong general model checks first, then a senior model checks again with the first pass's notes. The builder's self-check doesn't count.
4. **Files over memory.** Every answer starts from the record. If the record doesn't say, the answer is "I don't know", and the agent goes and looks.
5. **Only real decisions reach you.** Anything irreversible (submit, send, pay, delete, publish) is prepared and then waits for your yes on the exact action. Agents never type passwords.
6. **Fix the step that failed.** Every miss you catch goes in the miss log with its first cause, and the fix goes into the job that failed. No new rule just to show the miss was heard.
7. **One number in one place.** Limits and thresholds live in `cos.toml` and `rules.md`, nowhere else.

## How it works

### One orchestrator, parallel builders

You give the Chief of Staff a goal. It reads the record, then writes one builder brief per piece of work from `templates/builder-brief.md`: goal, inputs, output, what done means, guardrails, starting model tier and who reviews. `python3 -m cos brief FILE` checks a brief has every section filled in before a builder gets it. Builders run at once, and each one owns its output file until handoff.

### One rulebook

`rules.md` is the only rulebook, and it covers writing, sources, approvals, records, usage, reviews and shared work. Every agent reads it before it works, and when another file disagrees, the rulebook wins and the conflict goes on the change list. `templates/rulebook-skeleton.md` is an empty one to start from.

### Model routing

Usage is a weekly allowance, so it gets run like a crew's budget. Work goes to the cheapest worker that passes: a script first, then the cheapest model that does the job, and one tier up each time the output fails a check. If every tier fails, it goes to you instead of retrying forever.

```bash
python3 -m cos route --failed script,small-model   # -> general-model
```

### Two review passes

Each finished output goes through `roles/reviewer.md` twice. Pass 1 runs on a strong general model. Pass 2 runs on a senior model and reads pass 1's notes, looking hardest at what pass 1 let through. Each pass spot-checks facts against live sources, fixes what it can, lists every change and sends back what needs a rebuild. Only work that passed both reaches you.

### Approvals and credentials

`python3 -m cos gate "ACTION"` sorts a planned action into ok, needs-approval or never. It fails closed:

1. **never** if it mentions a credential. If a step needs a password, the agent stops and you enter it.
2. **needs-approval** if it mentions anything on the irreversible list (send, pay, delete, publish and so on).
3. **ok** only if every step leads with a verb on the safe list (read, open, compare, draft, write and so on).
4. **needs-approval** for everything else. An action the gate doesn't recognise waits for a yes.

```bash
python3 -m cos gate "read the supplier price pages"    # -> ok
python3 -m cos gate "wire the deposit to Supplier B"   # -> needs-approval
python3 -m cos gate "tidy up the old folder"           # -> needs-approval (not on the safe list)
```

It's a backstop that agents run on their own plans, not the safety itself: the rule is in the rulebook and your yes is the control.

### The record

One Sheet (or one folder of files) is the system's memory: Runs, Outputs, Decisions, Misses, Changes, Evals, Reviews, Open items, To Review, Scoreboard and Jobs. See `record/schema.md`. The change list (`templates/change-list.md`), the changes log (`templates/changes-log.md`) and the miss log (`templates/miss-log.md`) are the three you'll read most.

### Scheduled runs and the morning brief

| When | Job | What it does |
|---|---|---|
| 4:00 AM | Build run, morning | Applies approved changes and writes the block the brief reads |
| 4:30 AM | Morning brief | One pinned page with the day, ready by 5:00 |
| All day | Chief of Staff chat | Takes questions and decisions, answers from the record |
| 6:30 PM | Comptroller | Reads usage, prices each job, splits overhead from production |
| 7:00 PM | Grader | Grades each run by whether its output exists and matches its source |
| 8:30 PM | Build run, evening | Second pass on the change list, writes tomorrow's handoff |
| Sunday | Senior review | A senior model reviews the week and the system itself |

Repeating jobs get fixed slots on the hour or half hour. One-time jobs only go in the gaps. Anything that feeds the brief finishes before it.

### Low power and auto-resume

Near the weekly limit the system cuts back on its own, like a phone in low power mode. At 90% optional production jobs wait. At 95% no new build work starts. At 99% everything stops except the jobs that keep the system alive. The minute the weekly reset passes, work resumes. Any batch job runs a small trial first and gets checked before it runs at full size.

```bash
python3 -m cos power 96                                                    # -> no-new-builds
python3 -m cos power 96 --now 2026-01-05T08:01 --reset 2026-01-05T08:00    # -> normal
```

### Recovery after a restart

Sessions end without warning, so every builder and reviewer saves its state after each step to one small JSON file: status, step, the next step in one line, its brief and its outputs. When a session restarts, the Chief of Staff's opening reads the state folder and resumes every agent that isn't done from its next step, instead of starting over.

```bash
python3 -m cos resume examples/state
```

### Several agents, one artifact

When agents publish to the same page or doc: read the live version right before publishing, publish against that version, and on a conflict read again and re-apply your change to the new text. Never send a stale copy over someone else's work. After a few tries, stop and report. `cos/coord.py` has the pattern in about 40 lines.

### Rebuilds and regression tests

`make check` (or `python3 -m cos check . --tests`) is the one command. It lints every Markdown file for em dashes and broken links, checks the rulebook, the templates and the example briefs, parses the eval sheets and runs the tests. Run it after any change to a role, a rule or a template. A change that breaks it doesn't ship.

### Spot-check evals

Reviewers and the Grader check a sample of facts against live sources and write each one as match, mismatch or unknown. Unknown is allowed and guessing isn't. `python3 -m cos evals FILE.csv` gives the error rate with a 95% range, and fails above the limit in `cos.toml` (5% by default). Fewer than 20 checked facts is reported as too small to judge.

## Configuration

Everything tunable is in `cos.toml`:

| Section | What it sets |
|---|---|
| `routing.tiers` | Your worker tiers, cheapest first |
| `usage` | Low power, no new builds and hard stop percentages |
| `approvals` | The safe verbs an agent may act on alone, the words that mean irreversible, and the words that mean credentials |
| `evals` | Maximum error rate and minimum sample |
| `briefs` | Required sections for builder briefs, review briefs and the rulebook |

## What's in this repo

- `rules.md`: the rulebook every agent reads first.
- `roles/`: the Chief of Staff role page, the builder and reviewer roles, and the scheduled jobs (build run, Comptroller, Grader, senior review).
- `templates/`: builder brief, review brief, rulebook skeleton, change list, changes log, miss log and exit review.
- `record/schema.md`: the record's tabs and columns.
- `cos/`: the small checks in plain Python, no dependencies.
- `examples/`: a sample builder brief, review brief, spot-check sheet, saved agent states and the walkthrough.
- `docs/claude-agents.md`: how a Claude agent uses all this, as files, as a skill or from a shell.
- `LESSONS.md`: what broke in my own runs, what an independent review found, and the reading each part came from.

## Run it yourself

1. Make a Sheet with the tabs in `record/schema.md`, or a folder with the logs in `templates/`.
2. Copy `templates/rulebook-skeleton.md` to `rules.md` and make it yours, or keep the one here.
3. Set your Claude preferences or project instructions so every chat reads `roles/chief-of-staff.md` and `rules.md` first.
4. Create the scheduled tasks in `roles/`, each with its time from the table above.
5. Name one chat "Chief of Staff" and pin it. Talk only to it.

## Companions

- [agent-team-board](https://github.com/xmilesx/agent-team-board): the board where agents post finished work and what's waiting on you.
- [agent-token-manager](https://github.com/xmilesx/agent-token-manager): tracks usage by job, splits overhead from production and runs low-power mode.

This repo is the operating model, and those two are the surfaces you look at.

## FAQ

**Does this need a particular model?** No. The tiers in `cos.toml` are names. On Claude, I use a small model for checks that read tables, a strong general model for building and review pass 1, and the most senior model I have for review pass 2 and the Sunday review.

**Why two reviews instead of one strong one?** The second reviewer reads the first one's notes and goes after what it passed. When I ran one review, mistakes that had passed it still reached me. That's my experience running this, not a measured rate.

**Can the gate stop an agent from sending an email?** No. It's a check agents run on their own plan. The real control is that the tools that send, pay or publish ask you first. Keep those tool permissions on.

**Is this safe to run unattended?** It's built to run overnight without you, but only for reversible work, and everything irreversible waits for you in To Review. That holds only while your tools still ask before they send, pay or publish, so read the Disclaimer before you leave it alone.

## Limits

- It's an operating model, not a framework. The Python checks are small helpers; scheduling, chats and tools come from Claude.
- The approval gate matches words and can't judge intent. It holds anything it doesn't recognise, so it will ask for a yes on some harmless actions (`read the text of the page` trips on `text`). It can still be fooled by an action that leads with a safe verb and hides the risky part in words it doesn't know. Tune the lists in `cos.toml`, and keep the tool permissions on.
- Spot checks catch fact errors in a sample, not every error. Small samples get wide ranges, and the report says so.
- Saved state only helps if agents save after every step. An agent that skips it restarts from the top.
- The lessons come from one person's system. They're what I saw and changed, not a benchmark, and the records behind them aren't published.

## Disclaimer

This is provided as is, with no warranty of any kind. See `LICENSE` for the full terms.

- You are responsible for every action your agents take and for checking their work before you rely on it.
- The approval gate matches words. It is a helper for agents and is not a security control, so don't count on it to stop a payment, a message or a deletion.
- Nothing here is legal, financial or professional advice.
- This project is not affiliated with or endorsed by Anthropic or any other model provider. Product names and trademarks belong to their owners.

---

Built by [Miles Gray](https://github.com/xmilesx).
