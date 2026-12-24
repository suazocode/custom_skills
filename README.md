# custom_skills

Custom skills for [Claude](https://claude.ai). A skill is a folder of
instructions that Claude loads when a task matches it, so the same job gets done
the same way each time.

| Skill | What it does |
|---|---|
| [dbt-pr-review](skills/dbt-pr-review/SKILL.md) | Reviews a dbt pull request and returns a verdict backed by evidence |
| [data-leader-first-90-days](skills/data-leader-first-90-days/SKILL.md) | Plans the first 90 days in a head of data role, with a costed 12-month roadmap |

Also here: a [`REVIEW.md` for dbt repos](templates/REVIEW.md), and
[ten test pull requests](evals/dbt-pr-review/README.md) for checking a dbt reviewer.

## dbt-pr-review

The costliest dbt bugs compile, run and pass CI: row counts double, an
incremental model quietly stops loading, or a test passes because its table is
empty. This skill works out what a change does to the **data**, then checks that
against evidence.

### What it checks

| Area | Examples |
|---|---|
| Grain and joins | Joins that multiply rows, dedupes that delete real data, key collisions |
| Incremental models | Bad watermarks, late or deleted rows, `unique_key`, full-refresh settings |
| Types and nulls | Types inferred from data, casts that hide bad values, placeholder values |
| Downstream impact | Which models and dashboards break, or change without an error |
| Test coverage | Missing grain, key and relationship tests, and unit tests on changed logic |
| Naming and layering | Model and column names, marts that read straight from sources |
| Contracts and removals | Breaking column changes, model versions, deleted models |
| Deployment | Missing full refreshes, backfills, changed seeds, timeouts |

It is read-only, and doesn't post to the pull request unless you ask.

### Install

**Claude Code, on Windows.** From the root of this repo, in PowerShell:

```powershell
New-Item -ItemType Directory -Force "$env:USERPROFILE\.claude\skills" | Out-Null
Copy-Item -Recurse -Force .\skills\dbt-pr-review "$env:USERPROFILE\.claude\skills\"
```

**Claude Code, on macOS or Linux:**

```bash
mkdir -p ~/.claude/skills
cp -R skills/dbt-pr-review ~/.claude/skills/
```

Start a new session afterwards. Run the copy again whenever the skill changes.

### Use

Open Claude Code in a dbt repo and ask in plain words, or call the skill by name:

```text
review PR 42
is this branch safe to merge?
/dbt-pr-review
```

It works from the code alone, and does more when it has:

- **[GitHub CLI](https://cli.github.com) (`gh`)**, to read the PR, its comments and CI results
- **A dbt project that parses**, to trace lineage and list tests
- **A warehouse connection**, to confirm findings with queries

Anything it can't verify is listed under "Not checked", with the query to run.

### What you get back

1. A verdict: approve, approve with comments, request changes, or can't tell yet
2. The grain of each changed model, before and after
3. Downstream impact and test coverage tables
4. Naming and layering problems
5. Findings, ordered by severity, each with evidence and a fix
6. Steps needed before and after merging

### Change the rules

The naming, layering and test rules are samples, meant to be edited. They are all in
[project-conventions.md](skills/dbt-pr-review/references/project-conventions.md).

1. Edit the tables, and set each rule to `should-fix`, `nit` or `off`.
2. Change the status at the top from `SAMPLE` to `ADOPTED`.

While the status is `SAMPLE`, the reviewer prefers any clear pattern the dbt repo
already follows.

To give one pipeline its own rules, copy the file into that dbt repo as
`.claude/dbt-conventions.md` and edit it there. It takes priority for that repo.

### Test it

[evals/dbt-pr-review](evals/dbt-pr-review/README.md) has ten small pull requests, five
with a planted bug and five clean. Run them before and after changing the skill, to see
whether it catches more or just complains more. They use DuckDB, so no warehouse is needed.

### REVIEW.md for the built-in reviewer

Claude Code's own `/code-review` command follows a `REVIEW.md` at the root of a repo.
[templates/REVIEW.md](templates/REVIEW.md) is one for dbt repos. Copy it in, edit it, and
merge it to the default branch, which is where the command reads it from.

## data-leader-first-90-days

For someone starting, or interviewing for, a head of data role. It works from the
decisions the business can't make well today, and marks what is known, told or assumed.

It covers who to meet and what to ask, a maturity assessment, quick wins, team model and
hiring order, and a costed roadmap. Ask for the full plan or one part:

```text
I start as head of data in January, help me plan my first 90 days
I have a head of data interview on Tuesday, here's the advert
score our data maturity from these notes
```

It won't make up salaries, savings or company facts. It leaves a named gap instead. For
interviews it writes a one-page plan that is open about its assumptions.

The roadmap totals come from a small Python script with nothing extra to install. It also
shows any month where the team has more work than time.

To install, use the commands above with `data-leader-first-90-days` as the folder name.

## Repo layout

```text
skills/
  dbt-pr-review/
    SKILL.md                    the review workflow and output format
    references/
      failure-patterns.md       known dbt problems and how to spot them
      lineage-and-coverage.md   how to check impact, naming and tests
      project-conventions.md    the rules to edit for each pipeline
      validation-queries.md     read-only SQL templates
  data-leader-first-90-days/
    SKILL.md                    the workflow and plan format
    references/
      assessment.md             interviews, evidence and maturity scoring
      team-model.md             team structure, hiring order and sizing
      roadmap-and-costs.md      choosing, costing and tracking the work
      interview-mode.md         how the plan changes for a job interview
    scripts/
      roadmap_cost.py           roadmap costs, payback and team capacity
evals/
  dbt-pr-review/                test pull requests, answer key and scorecard
templates/
  REVIEW.md                     review rules to copy into a dbt repo
```

## Add a skill

1. Create `skills/<skill-name>/SKILL.md` with a `name` and `description` at the
   top. Claude uses the description to decide when to load the skill.
2. Put longer material in `references/`, and link to it from `SKILL.md`.
3. Add a row to the table at the top of this page.

Keep employer and client details out of this repo: no table names, ticket
numbers, people or figures.
