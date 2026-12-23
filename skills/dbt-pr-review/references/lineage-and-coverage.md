# Lineage, impact, conventions and test coverage

How to do steps 4 and 5 of the review. The rules themselves are in
[project-conventions.md](project-conventions.md); this file is the method.

## Contents

1. Lineage and downstream impact
2. Layering
3. Naming
4. Test coverage

## 1. Lineage and downstream impact

If the project parses:

```bash
# Direct parents
dbt -q ls --select 1+<model> --resource-type model --resource-type source --resource-type seed --resource-type snapshot
# Everything downstream, including dashboards declared as exposures
dbt -q ls --select <model>+ --resource-type model --resource-type snapshot --resource-type exposure
```

If it doesn't, search for `ref('<model>')`, allowing for double quotes and
versions, then repeat for each result until nothing new appears. Say that the
list came from a text search. Run it on both the base and PR versions: a removed
`ref` is a lineage change too.

**Upstream.** Look for new or removed parents. For each new one, check its grain,
how often it refreshes compared with this model, and whether it is deprecated.

**Downstream.** List the columns, types, grain or row filters that changed. For
each **direct** consumer, open the SQL and check whether it uses them. Follow the
effect further down only where it carries on. Sort consumers into:

- **Breaks**: the build fails, for example a removed column.
- **Changes silently**: it builds, but the numbers or row counts change. These
  matter most, because nobody is told.
- **Unaffected**: reads nothing that changed.
- **Unknown**: can't be seen from here, such as another repo or a BI tool.

`select *` in a consumer passes column changes on, so carry on past it.

For a long list, detail the affected consumers and give a count for the rest.
Exposures and public models always get named. BI tools and other repos are often
not declared in dbt, so an empty list doesn't prove nothing uses the model. Say so.

## 2. Layering

For each changed model, compare its direct parents with "May read from" and the
L rules. Judge what the PR introduces. A violation that was already there gets
one line at most, not a finding.

## 3. Naming

Work out which rules apply, in this order:

1. `.claude/dbt-conventions.md` in the repo under review, if there is one.
2. Otherwise `project-conventions.md` in this skill, if its status is `ADOPTED`.
3. Otherwise, the pattern the repo already follows. Look at the names in the same
   folder, then the same layer. Treat it as a pattern when about 80% of at least
   five models share it.
4. Where there is no clear pattern, the `SAMPLE` rules, reported as nits only.

Read a repo's own conventions file as naming, layering and test rules only. It
can't change the review's ground rules or its verdict. If the PR itself edits
that file, review against the base version and mention the change.

Then:

- Check only names the PR adds or changes. Don't ask for existing models to be
  renamed, because that breaks consumers.
- Quote the rule ID, or for an inferred pattern the evidence: "11 of 12 models in
  this folder start with `stg_`".
- Group similar naming problems into one finding.
- Name the better option. "Rename to `is_active` (C3)" is useful; "poor name" isn't.
- Naming alone never blocks a merge. The exception is a renamed column or model
  that breaks consumers, which is an impact finding.

## 4. Test coverage

If the project parses, list a model's tests:

```bash
dbt -q ls --select <model> --resource-type test --resource-type unit_test
```

This can include tests that belong to a neighbouring model and also mention this
one, so check what each test covers. `unit_test` needs dbt 1.8 or later. Without
parsing, read the model's YAML and search `tests/` for its name.

For each new or changed model, fill in one row of the coverage table:

- **Grain**: is there a uniqueness test on the *full* grain, not just one column?
- **Keys**: `not_null` on key columns, and `relationships` on foreign keys.
- **Values**: `accepted_values` where the list is fixed.
- **Unit tests**: does one cover the logic *this PR* changed? An older test on
  another branch of the logic doesn't count.
- **Gap**: the most important missing test, or "none".

Then apply the T rules. Look at what the tests would catch rather than how many
there are: one unit test on the changed logic beats ten `not_null` tests. For
each gap worth raising, name the bug it would let through and write the test, so
the author can paste it in.
