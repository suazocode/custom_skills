# dbt failure patterns

Read the sections that match the diff. Each pattern says what to look for, why
it hurts and what to suggest. Platform-specific behaviour is marked; check it
against the project's dbt version and warehouse.

## Contents

1. Grain and joins
2. Incremental models
3. Types and nulls
4. Tests
5. Contracts and removals
6. Deployment

## 1. Grain and joins

**Join on a key coarser than either side.** Two detail tables joined only on a
shared parent key (policy, order, account) give every row on one side paired
with every row on the other. It looks like duplicates but is a cartesian product
within the parent. Ask what links one detail row to the other. If nothing does,
that is a modelling decision for the data owner.

**Dedupe used to hide fan-out.** Be suspicious when a PR fixes duplicates with
`distinct`, `qualify row_number() = 1` or `group by`. First establish whether
the rows are exact copies or distinct records sharing a key. Deduping distinct
records deletes real data. Look for the evidence in the PR; if there is none,
profile the colliding keys.

**Non-deterministic dedupe.** `row_number()` needs an `order by` that breaks
every tie, or the surviving row changes between runs. Check how sentinel values
such as `'(unknown)'` sort, since they can win over real values.

**Changed partition or key columns.** Adding a column to a `partition by`,
`group by` or join changes the grain, even as a one-word diff. Check every
consumer that assumes the old grain, especially those that sum measures.

**Measures repeated at a finer grain.** A parent-level amount copied to each
child row overstates totals when summed. When moving a model to a coarser grain,
check each measure is constant within the new key. If not, it needs an agreed
aggregation rule rather than `max()` or `any_value()`.

**Surrogate key collisions.** Don't assume NULL handling is the cause:
`dbt_utils.generate_surrogate_key` replaces NULLs with a sentinel (the older
`surrogate_key` treated them as empty strings). More often the natural key isn't
unique. Adding columns blindly just moves the collision, so profile first. Also
check whether a key hashes in attributes that change, such as an address, because
then it can't match across sources or over time.

**Left join turned into an inner join.** A `where` filter on a right-hand column
drops unmatched rows. It belongs in the `on` clause if they should be kept.

**New equality join on a nullable column.** NULL never equals NULL, so those rows
drop out. If none reach the join today it is latent: suggest a `not_null` test.

**Duplicated entities across a category.** The same records loaded under two
categories pass a uniqueness test when the category is part of the key. Compare
totals with and without it.

## 2. Incremental models

**Watermark poisoned by bad dates.** With `where ts > (select max(ts) from
{{ this }})`, a single far-future date stops the model loading, with no error.
Check the maximum in the target, and suggest capping it or using a load timestamp.

**Business date used as a watermark.** Late or backdated rows fall behind the
maximum and are never loaded. Rows whose date is NULL or unparseable never pass
the filter at all. Look for a lookback window or an ingestion timestamp.

**Source is dropped and recreated.** Table-level "last altered" metadata is then
useless as a change signal, and source-generated ids may change on every load.
Ask how changed and deleted rows are detected.

**Deletes are not propagated.** `merge` and `delete+insert` only touch keys in
the new batch. Rows deleted at source stay in the target. Fine if intended;
otherwise it needs a delete step or a periodic full rebuild.

**Missing or nullable `unique_key`.** Without one, re-runs append duplicates.
With NULLs in it, those rows never match and duplicate on each run. Check the
key equals the model's grain.

**Batch narrower than the dedupe window.** If a dedupe needs all rows for a key
but the filter brings only new ones, the wrong row can win. The batch should
include every row for each affected key.

**`full_refresh` config overrides the command-line flag.** Setting it to `false`
makes `--full-refresh` do nothing. An expression such as
`full_refresh=(target.name == 'ci')` evaluates to `false` everywhere else, so it
silently disables full refreshes in production. Use `... or none`.

**Schema changes.** `on_schema_change` defaults to `ignore`, so a new column
won't appear in the existing table. Even `append_new_columns` doesn't fill in old
rows. A logic change also leaves history on the old logic. Does the PR call for a
full refresh?

**First run and empty table.** `max()` over an empty table is NULL, and
`ts > NULL` matches nothing. Look for a `coalesce` to an early date.

## 3. Types and nulls

**Types inferred from data.** Pass-through columns take whatever type the source
had when the table was created. A code column that happened to be all numeric can
be created as a number and fail on the first `AB12`. Cast explicitly in staging.

**Strict casts on messy sources.** One value like `'UNLIMITED'` in an amount
column fails the run. `try_cast` avoids that but turns bad values into NULL
quietly, so pair it with a test or count of failed casts.

**Proxy fields hiding gaps.** `coalesce(a, b)` where `b` means something else
makes data look complete when it isn't. When a new version shows more NULLs than
the old one, check whether the old one was masking a source gap before calling it
a regression.

**Sentinels.** Values like `'(unknown)'` or `-1` pass `not_null` tests and join
to each other. Check that filters and counts treat them properly.

**`not in` with NULLs.** If the subquery returns a NULL, no rows match. Prefer
`not exists`.

## 4. Tests

**Grain not tested.** Every changed or new model should have a uniqueness test on
its grain (`unique` or `dbt_utils.unique_combination_of_columns`), plus
`not_null` on the key columns.

**Test severity lowered.** `warn`, a raised `error_if`, a new `where`, or a
removed test needs a reason. If it is temporary, ask what restores it.

**Fixture misses the scenario.** A unit test that doesn't include the case the PR
exists for proves nothing. For a change about two owners per account, the fixture
needs an account with two owners.

**Test and model disagree on the rule.** If a completeness test counts rows that
the model excludes by design, it fails on valid data. Work out which definition
is right before changing either. Don't bend the model to satisfy a wrong test.

**Vacuous passes.** Tests pass on an empty table. Confirm row counts, and that
upstream refs resolved to populated tables. When building in dev,
`dbt build --select <model> --defer --state <path> --favor-state` takes
unselected upstreams from the deferred environment. Avoid `dbt test --select
<model> --favor-state` for re-testing: the model isn't being built in that run,
so its ref can resolve to the production version.

## 5. Contracts and removals

**Contract break.** Removing or renaming a column, or changing its type, breaks
consumers of a contracted model. It usually calls for a new model version.

**Deleting a contracted, versioned model.** dbt's state comparison can fail the
CI job even when nothing uses the model. The clean route is two PRs: add
`deprecation_date` and let it deploy, then delete once that date has passed.
Deleting in one step means accepting a red check, and that job may skip its build
and tests, so other evidence is needed. Give the user the trade-off.

**Orphaned tables.** Deleting a model doesn't drop its table. Ask who removes it.
Production drops should come after the removal is deployed, run by someone with
the authority to do it.

**YAML out of step with SQL.** Compare columns, `data_type` and descriptions with
the final `select`. Check that a stated grain in the docs is still true.

**`ref` without a version.** An unpinned `ref` to a versioned model follows
`latest_version`. Changing that value changes every unpinned consumer.

## 6. Deployment

**Full refresh needed but not mentioned.** Needed after changed types, keys or
logic on an incremental model. Truncating and reloading keeps the old column
types; only recreating the table picks up new ones. Every environment needs it,
not just staging.

**Full refresh won't finish.** Check table size against the timeout. On
Snowflake, the lower non-zero value of the warehouse and session statement
timeouts applies, so a session-level `alter session` can't raise a lower
warehouse limit.

**Seed columns changed.** An existing seed table keeps its old columns, giving
errors like `invalid identifier`. Run `dbt seed --select <seed> --full-refresh`
in each environment before editing code to chase it.

**CI clones production.** If CI clones existing incremental tables, it inherits
their column types, so it can fail on, or hide, a type change.

**One-off jobs affecting deferral (dbt Cloud).** Jobs using
`source_status:fresher+` need source freshness results from the environment's
latest successful run. A one-off job that succeeds without them can break the
next scheduled run. Prefer a one-time step override on the existing job, or turn
on the job-level source freshness setting.

**Hand-run steps.** Backfills, `run-operation` macros and grants should be
written in the PR in order, with who runs them. Destructive macros should have a
dry-run option, and should use fully qualified names, since a `run-operation`
session may have no current database.

**Hardcoded references.** Look for literal database or schema names instead of
`ref()` or `source()`, and for leftover `limit`, date filters or debug code.

**Duplicate `{% set %}` blocks.** After Jinja is moved, a leftover second block
silently overrides the first. If an edit seems to have no effect, retry with
`--no-partial-parse`.
