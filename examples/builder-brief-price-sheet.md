# Builder brief: weekly supplier price sheet (sample)

Sample data. A small bakery wants one page each Monday comparing this week's flour, butter and sugar prices from three suppliers.

## Goal

The owner opens one page on Monday morning and sees which supplier is cheapest for each of three staples this week, with last week's price beside it. It serves the goal of keeping ingredient costs down without the owner checking three sites.

## Inputs

- Last week's sheet: `record/price-sheet-last-week.csv`
- Supplier price pages, opened live (the three links are in the record's Sources tab)
- Rulebook: `rules.md` (read first)

## Output

- `outputs/price-sheet-this-week.md`, one table: item, supplier, price this week, price last week, change
- Owner while building: builder-prices. No other agent edits it until handoff.

## Done means

- The file opens and has all nine rows (three items, three suppliers).
- Every price links to the page it came from, opened this week.
- Changes are this week minus last week, and they add up.
- One Runs row and one Outputs row with the path and the time the file was read back.

## Guardrails

- Read only. Don't log in to any supplier site, don't add to a cart, don't place an order.
- A price that can't be found is written as unknown, never estimated.
- Budget: 40 points. Stop and report if the one-supplier trial run uses more than 10.

## Model

- Start at: script. Prices come from public pages and a script can read them.
- On a failed check, move up one tier and say why in the Runs row.

## Review

- Pass 1: general model, using `templates/review-brief.md`.
- Pass 2: senior model, same brief, sees pass 1's notes.
- Neither reviewer built this work.

## Save state

- After every step, save state to `state/builder-prices.json` with the step number and the next step in one line.
