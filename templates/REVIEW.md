# Review instructions

This is a dbt repo. Its worst bugs compile, run and pass CI, then give someone a
wrong number. Review what the change does to the data first, and style last.

## What Important means here

Important means the merged change would do one of these:

- Change a model's grain, or multiply, drop or duplicate rows
- Change what an existing column means, or its value, without the PR saying so
- Stop an incremental model loading new, late or changed rows
- Break a consumer: a removed, renamed or retyped column, or a contract change
- Delete rows that are real records, not exact copies
- Fail on deployment, or need a full refresh or backfill the PR doesn't mention
- Expose personal data in a model, log or test output that didn't have it before

A missing test is Important only when it is the uniqueness test on a new or changed
grain. Everything else is a Nit at most, including naming, layering and layout.

## Always check

- State the grain of each changed model, before and after: "one row per ___".
- For each new or changed join, say whether the right-hand side is unique on the
  join key, and what proves it.
- A `where` on a right-hand column after a `left join` drops unmatched rows.
- A `distinct`, `qualify` or `group by` that removes duplicates needs proof that the
  rows are exact copies.
- An incremental filter must still pick up late rows and updates. Read the source
  description for how rows arrive.
- If a column's logic changed, open every direct consumer, including exposures.
- Compare the diff with the PR description. A change to the data that the
  description leaves out is a finding.
- Passing tests are not proof. Say which test would have caught the problem.

## Evidence

- Cite the file and line for every finding, and describe the rows that go wrong: "an
  order with two payments counts its items twice".
- If it depends on data you can't see, say so and give the query that would settle it.
- Before reporting, look for what makes it safe: an earlier dedupe, a pre-aggregated
  CTE, a filter upstream or an existing test. If you find it, don't report.
- Don't ask for a test that already exists.

## Do not report

- Anything the linter or formatter covers
- Files in `target/`, `dbt_packages/` or `logs/`
- Problems that were there before this change, unless it makes them worse
- Names of existing models and columns, because renaming them breaks consumers

## Conventions

Naming, layering and test rules are in `.claude/dbt-conventions.md`, if this repo has
that file. Report breaches as Nits, grouped into one comment, quoting the rule ID.

## Limits

- At most five Nits.
- Report each cause once, even when it affects several models.
- After the first review of a PR, check only new commits and open findings.
- Start the summary with the number of Important findings. If there are none, say so
  plainly and stop.
