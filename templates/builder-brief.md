# Builder brief: <one-line name of the work>

A builder works from this brief and nothing else. If it isn't written here or in the rulebook, the builder asks the Chief of Staff before it guesses.

## Goal

<What the person will have when this is done, in their words. One or two sentences. Say which bigger goal it serves.>

## Inputs

- <File, record tab or page to read, with its path or link>
- <Source to check facts against>
- Rulebook: `rules.md` (read first)

## Output

- <The file, page or rows this makes, and exactly where it goes>
- Owner while building: <this builder's name>. No other agent edits it until handoff.

## Done means

- <A check anyone can run: the file opens, every fact links to its source, the numbers add up, the page loads>
- Builder writes one Runs row and one Outputs row with the path and the time it read the file back.

## Guardrails

- <What must not change, be spent or be sent>
- Anything irreversible is prepared, then stops for the person's yes.
- Budget: <points or tokens>. Stop and report if the trial run shows it will go over.

## Model

- Start at: <script | small-model | general-model | senior-model>, the cheapest tier that can plausibly pass.
- On a failed check, move up one tier and say why in the Runs row.

## Review

- Pass 1: <strong general model>, using `templates/review-brief.md`.
- Pass 2: <senior model>, same brief, sees pass 1's notes.
- Neither reviewer built this work.

## Save state

- After every step, save state with the step number and the next step in one line, so a restart resumes here instead of starting over.
