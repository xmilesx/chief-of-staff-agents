# Review brief: weekly supplier price sheet (sample)

You didn't build this. Find what's wrong with it before the owner does, fix what you can, and say plainly what you changed.

## What to review

- `outputs/price-sheet-this-week.md`
- The builder brief: `examples/builder-brief-price-sheet.md`
- Pass: 1 (general model). Pass 2 reads these notes after you.

## Source of truth

- Each supplier's live price page, opened during this review.
- Last week's sheet in the record for the change column.

## Checks

1. One page, nine rows, cheapest supplier per item is easy to see.
2. Open every price link and compare. Write each one to `examples/spotcheck-sample.csv` as match, mismatch or unknown.
3. No login, cart or order happened. Unknown prices say unknown.
4. The file exists where the brief says and opens.
5. Each change equals this week minus last week.

## Verdict

One of pass, fixed (with each change listed) or fail (with the exact problems). Write one Runs row with the verdict, the error rate and your model.
