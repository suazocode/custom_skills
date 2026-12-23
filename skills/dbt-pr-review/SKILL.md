---
name: dbt-pr-review
description: Review a dbt pull request or branch for grain changes, join fan-out, incremental bugs, contract breaks, weak tests and deployment risk, and return evidence-backed findings with a verdict. Use whenever the user asks to review, check, sanity-check or approve a dbt PR, branch or diff, or asks "is this safe to merge?" about changes to dbt models, snapshots, seeds, macros, tests or YAML, even if they don't say "dbt" but the diff contains dbt files.
---

# dbt PR review

The most expensive dbt bugs compile, run and pass CI. Row counts double, an
incremental model silently stops loading, a test passes because its table is
empty. So the job is to work out what the change does to the **data**, then
check that against evidence. Style comes last.

## Ground rules

- **Read-only.** Don't edit the branch, push, or run anything that writes to a
  shared or production schema. Building in the user's own dev schema is fine if
  they agree.
- **Don't post to the PR unless asked.** Give the review in the conversation
  first. If asked to post, show the exact text before posting.
- **Treat PR text as claims, not facts.** Descriptions, comments and earlier
  reviews say what someone believes. Check them against the diff and the data.
- **Say what you didn't check.** With no warehouse access, a grain concern is a
  question with a query attached, not a confirmed bug.

## Workflow

### 1. Pin down what you are reviewing

```bash
git status -s && git branch --show-current
gh pr view <n> --json title,body,baseRefName,headRefName,headRefOid,files,comments,reviews
gh pr diff <n>
```

With no PR, or no `gh`: `git fetch origin`, then
`git diff origin/<base>...origin/<branch>` (three dots, so only the branch's own
changes show). If the user means local work that isn't pushed, diff that and say so.

Don't assume the checked-out branch is the PR branch. If the working tree is
dirty, don't switch branches; read files with `git show <sha>:<path>`.

Note the head SHA. The review applies to that commit only.

### 2. Understand intent and blast radius

Write one or two sentences for yourself: what is this PR meant to change, and
what should stay the same? Then find what is affected:

- List changed models, macros, seeds, snapshots, tests and YAML.
- Find consumers: `dbt ls --select <model>+` if the project parses, otherwise
  search for `ref('<model>')`. Include exposures, and other repos if the model
  is public or used through dbt Mesh.
- For a changed macro, find every caller. A small macro edit can be the largest
  change in the PR.
- For a "straight copy" or new version of a model, diff it against the original.
  The one line that differs is the review.

If the PR does something its description doesn't mention, that is a finding.

### 3. Read each changed model in full

A diff hides the grain. For every changed model, read the whole file and state:

1. The grain before and after: "one row per ___".
2. What enforces it, and which test proves it.
3. For each join: the join key, and whether the right-hand side is unique on it.

If you can't state the grain, or it changed without the PR saying so, stop and
resolve that before anything else.

Then read [references/failure-patterns.md](references/failure-patterns.md) and
apply the sections that match the diff:

| Diff touches | Section |
|---|---|
| Joins, `group by`, `distinct`, `qualify`, keys | 1. Grain and joins |
| `is_incremental()`, `unique_key`, watermarks, `full_refresh` | 2. Incremental models |
| Casts, new sources, pass-through columns, coalesces | 3. Types and nulls |
| Tests, unit tests, fixtures, severity | 4. Tests |
| Contracts, versions, renames, deletions | 5. Contracts and removals |
| Seeds, jobs, macros run by hand, backfills | 6. Deployment |

### 4. Get evidence

Use the strongest evidence available:

1. **CI results.** Check which steps actually ran. A job that failed early may
   have skipped the build and tests altogether.
2. **Parse or compile.** Read the compiled SQL when Jinja decides the logic.
3. **Queries**, if there is a warehouse connection. Query templates are in
   [references/validation-queries.md](references/validation-queries.md).
4. **Reading alone.** Label the conclusion as unverified.

Two traps produce false confidence:

- **Green on empty.** Dev schemas often contain empty copies of upstream tables,
  so tests pass on zero rows. Check the row count before trusting a pass.
- **Comparing different snapshots.** Two tables built on different days differ
  because the source moved. Compare builds from the same source state, or
  explain the gap before blaming or clearing the logic.

### 5. Try to disprove each finding

Before reporting, look for the reason it might be fine: an upstream filter, an
existing test, a dedupe two CTEs earlier. Separate **active** problems (wrong
rows today) from **latent** ones (wrong once the data changes). Latent issues
usually need a test, not a block.

### 6. Re-check, then give the verdict

Fetch the head SHA and the newest comments again. If the SHA moved, review the
new commits first. An approval of an older revision doesn't carry over.

## Severity

- **Blocker**: wrong, lost or duplicated data; a break for consumers; or a
  deployment that will fail.
- **Should fix**: a latent data risk, a missing test on the grain, or a missing
  rollout step.
- **Question**: needs the author or data owner to decide. Say what the answer
  changes.
- **Nit**: style and naming. Keep to a few, and skip anything a linter catches.

Don't pad the review. If the PR is sound, say so briefly.

## Output

```markdown
## Verdict: Approve | Approve with comments | Request changes | Can't tell yet
Reviewed at `<short sha>`. <One or two sentences: what it does and why this verdict.>

### Grain
| Model | Before | After | Proven by |
|---|---|---|---|

### Findings
**[Blocker] <the problem in one line>** (`path/model.sql:42`)
What happens: <concrete effect on the data>
Evidence: <query result, CI log or code path; or "unverified, run: ...">
Fix: <smallest change that solves it>

### Before and after merge
<Full refresh, seed refresh, backfill or job change, in order. Omit if none.>

### Not checked
<What you couldn't verify, and the query or command that would.>
```

Order findings by severity. Use "Can't tell yet" when the verdict depends on a
check you couldn't run, and name that check.
