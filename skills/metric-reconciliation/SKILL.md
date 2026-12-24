---
name: metric-reconciliation
description: Find out why two sources show different numbers for the same metric, trace both back through dbt lineage and SQL to where they split, and explain the gap to the penny. Use whenever two dashboards, reports, tables, spreadsheets or teams disagree, someone asks "which number is right?" or "why doesn't this match finance?", or a new model or migration has to be proved against an old one, even if the totals already match. Not for why one metric changed over time.
---

# Metric reconciliation

"The dashboard says 412k and finance says 398k" usually has more than one cause, and
some pull in opposite directions. Stopping at the first believable cause is the common
mistake. The job is done when the causes **add up to the whole gap**, and someone knows
which number to use for what.

## Ground rules

- **Read-only.** Don't change models, reports or data. Suggest the fix.
- **Reproduce before explaining.** If you can't get each reported number yourself, you
  may be explaining a different one.
- **Every cause needs an amount and rows behind it.** "Probably time zones" isn't a
  finding. "3 orders, 1,240.00, fall on 1 July in London time" is.
- **Treat a suggested cause as a guess to test,** including the user's own.
- **Show what is left over.** Never spread, round away or rename an unexplained amount.
- **You find the difference; the business picks the definition.** Only call a number
  wrong if it doesn't do what its own definition says.

## Workflow

### 1. Pin down both numbers

For each side, record the exact value, where it was seen, the period, any report filters
and when the data was last refreshed. Ask for what is missing in one message. Screenshots
and rounded figures are fine to start, but say that they limit the precision.

### 2. Reproduce each one

Run the query behind each number. In a dbt repo, find the model that feeds each report,
then read the **compiled** SQL. If a result doesn't match what was reported, look at
report-level filters, a measure defined in the BI tool, or a stale extract first.

With no database access, work from the code and any exports. Give the queries to run, and
don't present a cause as confirmed.

### 3. Compare the definitions

| | A | B |
|---|---|---|
| One row is | | |
| Amount used | | |
| Included statuses and filters | | |
| Date column, time zone and boundaries | | |
| Joins that add or drop rows | | |
| Refunds, tax, shipping, currency | | |
| Data as of | | |

Take this from the SQL, not from descriptions or column names. Each difference is a
suspect. It may turn out to be worth nothing.

### 4. Find where they split

Trace both back to the last model they share. Commands are in section 1 of
[references/queries.md](references/queries.md). Anything before that point affects both
equally and can be ignored. If they share nothing, compare the sources first.

### 5. Compare row by row

Choose the lowest level both sides can be reduced to, usually an order, invoice or
customer. Add each side up to that key, **then** full join, using section 2 of
[references/queries.md](references/queries.md). This puts every key in one bucket:

- only in A
- only in B
- in both, with different amounts
- the same

The first three add up to the gap exactly. If they don't, the reproduction in step 2 or
the key is wrong, so go back. For exported files, run:

```bash
python scripts/compare_extracts.py a.csv b.csv --key-a order_id --key-b "Order No" --amount-a amount --amount-b Total
```

If there is no shared row-level key, compare by the finest thing both have, such as day
by region, and say what that can't show.

### 6. Explain each bucket

Use [references/causes.md](references/causes.md) to match the pattern in the rows to a
cause, then prove it with a query that returns those rows. Give each row to one cause
only. If two apply, choose an order, state it, and keep to it.

Build the bridge from A to B. Every line has an amount and a row count, and the last line
is what remains unexplained.

### 7. Try to break the answer

- Do the causes explain **another period** too? A cause that fits only one month may be a
  coincidence.
- Do large opposite amounts cancel out? Report them separately, because next month they
  may not.
- If the totals match, do the parts? Check by day, region and product before saying that
  two sources agree.

### 8. Say what to do

Put each cause into one type, because each needs a different response:

| Type | Meaning | Response |
|---|---|---|
| **Bug** | It doesn't do what its own definition says | Fix, and say which past figures were wrong |
| **Definition** | Both work as designed, but measure different things | The metric owner chooses. Rename one if both are needed |
| **Timing** | Same logic, different data dates | Align the refresh, or show the date on the report |
| **Manual change** | Someone edited or adjusted a figure | Find out who and why. Record it somewhere both can see |

Then suggest one check that would catch it next time: a dbt test, or both reports reading
from the same model.

## Output

```markdown
## <A> vs <B>: <metric>, <period>
**In short:** <Two sentences: why they differ, and which to use for what.>

| | Value | Data as of | Reproduced? |
|---|---|---|---|
| A: <name> | | | |
| B: <name> | | | |
| **Gap (B - A)** | | | |

### Bridge from A to B
| Cause | Amount | Rows | Type | Where |
|---|---|---|---|---|
| Start: A | | | | |
| <cause in plain words> | +/- | | Bug / Definition / Timing / Manual change | `path/model.sql:12` |
| Not explained | | | | |
| **End: B** | | | | |

### Evidence
<For each cause: two or three example rows, and the query that finds them all.>

### What to do
<Fix, decision needed and from whom, and the check to add.>

### Not checked
<What you couldn't verify, and how to.>
```

Lead with the answer for someone who doesn't read SQL. Leave out definition differences
that turned out to be worth nothing, apart from one line saying they were checked.

**How close is close enough?** Ask what the number is used for. Statutory or board
figures should match exactly, or have every difference listed. For a trend chart a small
stable gap may be fine. The metric owner sets the tolerance, not you, and a small gap can
still hide large causes that cancel out.
