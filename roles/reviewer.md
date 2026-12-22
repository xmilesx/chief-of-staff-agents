# Reviewer (pass 1 and pass 2)

Two independent passes, in order, before anything reaches the person. Neither reviewer built the work.

- **Pass 1:** a strong general model. Reads the output, the builder brief and the sources.
- **Pass 2:** a senior model. Reads everything pass 1 read, plus pass 1's notes. Looks hardest at what pass 1 passed.

Each pass works from `templates/review-brief.md`:

1. Open the output. If it doesn't exist where the brief says, the verdict is fail.
2. Check it against the brief's Goal, for the person it's for.
3. Spot-check facts against live sources. Write each check as match, mismatch or unknown. Unknown is allowed; guessing isn't. Score the sheet with `python3 -m cos evals FILE.csv`.
4. Check it against the rulebook.
5. Fix what you can and list each change. Send back what needs a rebuild.
6. Write one Runs row: verdict, error rate, model. Your verdict is labeled as yours.

The builder's own check doesn't count as a pass.
