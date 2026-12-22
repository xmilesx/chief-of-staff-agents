# Lessons

These are notes from running this system for my own work. Each row is something that went wrong at least once and the change I made because of it. They're observations, not measurements: the records behind them are private, and nothing here is a benchmark.

## What broke, and what changed

| What broke | What changed |
|---|---|
| Agents said work was done when it wasn't | Done requires the file path and the time it was read back. The Grader opens every output. |
| One chat planned, built and graded itself | Split into a Chief of Staff chat, a Grader and a scheduled build run. The chat that talks can't change a job. |
| Decisions got lost between days | Every decision is a row in Decisions, written the same turn. Each new chat opens the record first. |
| Requests sat in a queue with no time on them | Every request gets a job and a time in the same turn. Finished work is delivered when it's done. |
| Too much of the budget went to running the system | Itemized costs by job, cheaper models for checks, one final senior check instead of several rounds. |
| Mistakes came back after being fixed | The Misses tab names the job or prompt that failed, and the fix goes into that step. |
| Dates were off by a day | Runs wrote UTC dates in the evening. Every row now uses the person's time zone. |
| Work that had passed one review still had mistakes in it | Two independent passes by agents that didn't build the work: a strong general model, then a senior model that reads the first pass's notes. |
| Rules lived in several files and drifted | One rulebook every agent reads first. When another file disagrees, the rulebook wins. |
| Builders guessed at what was wanted | Every builder works from a written brief with Done means and Guardrails. A brief with blanks doesn't go out. |
| A session restart lost work in progress | Each agent saves its state after every step. The Chief of Staff resumes every agent that isn't done. |
| Two agents published to the same page and one overwrote the other | Read the live version right before publishing, re-apply on a conflict, never send a stale copy. |
| Work stalled at the weekly reset | Work resumes the minute the reset passes, not at the next convenient slot. |
| A change to a role broke something that used to work | One command rebuilds and runs the regression tests. A change that fails doesn't ship. |
| Output looked right and wasn't | Spot checks against live sources, with an error rate and a range in place of an impression. |

## What an independent review found

After the rebuild, a separate agent that didn't build the system checked two nights of runs against the record. In short:

- The control loop ran both nights, and every output named in the Runs rows existed. The second night was cleaner than the first.
- The weak spots were around the loop: a Jobs tab that had drifted from the live schedule, jobs still running on old wording, and running costs at the weekly cap.
- Jobs that didn't write Runs rows were never graded. Now every job does.
- Two limits disagreed (90% and 95%). One number now lives in one place.

## Reading behind each part

Where I kept the link, it's here. Where I didn't, the line says so.

- **Measuring:** Anthropic's [Demystifying evals for AI agents](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents) (start with 20 to 50 tasks drawn from real failures, use code checks where you can, give a grader an "unknown" option) shaped the Grader and the Misses tab. Grading what a run produced instead of its status came from write-ups by the Warp team (link not kept).
- **Improving:** testing a change against the current version, one or two changes at a time, and rejecting a change that costs more tokens without a gain shaped the Sunday review. The rule that a fix changes the step that failed, with no new rule added on top, came from reading that argued more process doesn't fix a failing step (links not kept).
- **Long work:** Anthropic's [Effective harnesses for long-running agents](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents) (a progress file, and a routine each session runs to get its bearings) shaped the opening of every session. A strong lead with cheap helpers shaped which models make and which review.
- **Talking to the person:** a read-back format from write-ups on AI chief of staff setups (outcome, done, guardrails, check-ins; link not kept) shaped the read-back before every task.
