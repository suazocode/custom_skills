# custom_skills

Custom skills for [Claude](https://claude.ai). A skill is a folder of
instructions that Claude loads when a task matches it, so the same job gets done
the same way each time.

| Skill | What it does |
|---|---|
| [dbt-pr-review](skills/dbt-pr-review/SKILL.md) | Reviews a dbt pull request and returns a verdict backed by evidence |
| [dbt-unit-tests](skills/dbt-unit-tests/SKILL.md) | Builds dbt unit tests from a ticket's acceptance criteria |
| [dbt-repo-setup](skills/dbt-repo-setup/SKILL.md) | Sets up a dbt repo so Claude Code can't casually read credentials or build production |
| [metric-reconciliation](skills/metric-reconciliation/SKILL.md) | Finds why two reports show different numbers, and explains the gap to the penny |
| [data-leader-first-90-days](skills/data-leader-first-90-days/SKILL.md) | Plans the first 90 days in a head of data role, with a costed 12-month roadmap |

Also here: a [`REVIEW.md` for dbt repos](templates/REVIEW.md), and
test sets for [dbt-pr-review](evals/dbt-pr-review/README.md) and
[metric-reconciliation](evals/metric-reconciliation/README.md).

## Install

**Claude Code, on Windows.** From the root of this repo, in PowerShell:

```powershell
New-Item -ItemType Directory -Force "$env:USERPROFILE\.claude\skills" | Out-Null
Copy-Item -Recurse -Force .\skills\* "$env:USERPROFILE\.claude\skills\"
```

**Claude Code, on macOS or Linux:**

```bash
mkdir -p ~/.claude/skills
cp -R skills/* ~/.claude/skills/
```

Start a new session afterwards. Run the copy again whenever a skill changes.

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

## dbt-unit-tests

Give it a ticket link. It reads the acceptance criteria, works out which ones a
unit test can prove, writes the tests with mock data, runs them, and reports
coverage for each criterion.

Expected values come from the ticket, never from the model's own output. If the
model disagrees with the ticket, the test is left failing and reported.

### Use

```text
build unit tests for https://yourcompany.atlassian.net/browse/SHOP-123
/dbt-unit-tests SHOP-123
```

It needs:

- **dbt 1.8 or later**, and a dev schema where the parent models exist
- **A way to read the ticket**: a connected tool such as Jira, Linear, GitHub or
  monday.com, or a signed-in command-line tool. Otherwise, paste the criteria

### What it does with each criterion

| Criterion | Action |
|---|---|
| A rule about how rows are transformed | Writes a unit test, including boundaries and nulls |
| A rule about real data, such as "never null" | Suggests a data test |
| Something dbt can't check, such as load time | Lists it as not covered |
| Unclear wording that changes the expected result | Asks you |

It only adds tests. It doesn't change model SQL or update the ticket.

## dbt-repo-setup

Run it once in a dbt repo. It looks at the project, asks a few questions, shows a plan,
and writes nothing until you approve it.

```text
set this dbt repo up for Claude Code
stop Claude reading profiles.yml or running against prod
/dbt-repo-setup
```

It writes:

- **Permission rules**: `dbt parse` and `dbt ls` run freely, builds and full refreshes ask
  first, and production targets and credential files are blocked
- **A short `CLAUDE.md`**: the commands, targets and traps Claude can't work out alone
- **`.claude/dbt-conventions.md`**: this repo's naming and layering rules, which
  `dbt-pr-review` then uses

The rules work in Bash and PowerShell, and come from a small Python script that merges into
existing settings. They reduce accidents, but aren't a security boundary: a dev login with
no write access to production is the real protection.

[check_rules.py](evals/dbt-repo-setup/check_rules.py) tests which commands the rules allow.
The idea came from [claude-ready](https://github.com/shifulegend/claude-ready), a general
repo setup skill. This version is written from scratch for dbt.

## metric-reconciliation

For when two dashboards, reports or spreadsheets disagree. It gets both numbers itself,
follows them back through dbt to where they split, then compares them row by row. The answer
is a bridge from one number to the other, where the causes add up to the whole gap.

Each cause is marked as a bug, a different definition, timing or a manual change. It leaves
the choice of definition to whoever owns the metric.

```text
why does the sales dashboard say 412k when finance says 398k?
prove the new revenue model matches the old one before we switch
/metric-reconciliation
```

It works best with a dbt project and a warehouse connection. With only two CSV exports, it
uses a small Python script to compare them. It never changes data or models.

[evals/metric-reconciliation](evals/metric-reconciliation/README.md) has five disagreements
with known answers.

The idea came from the skill of the same name in
[data-analytics-skills](https://github.com/nimrodfisher/data-analytics-skills) by Nimrod
Fisher. This version is written from scratch around dbt.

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
  dbt-unit-tests/
    SKILL.md                    the workflow, from ticket to tested YAML
    references/
      reading-tickets.md        how to open tickets and settle vague wording
      patterns-and-traps.md     test templates and dbt behaviours to know
  dbt-repo-setup/
    SKILL.md                    the workflow and plan format
    references/
      permission-rules.md       what each rule does, and what it can't stop
      claude-md.md              what to put in a dbt repo's CLAUDE.md
    scripts/
      dbt_permissions.py        merges the rules into settings.json
  metric-reconciliation/
    SKILL.md                    the workflow and report format
    references/
      causes.md                 what each pattern in the rows points to
      queries.md                lineage commands and SQL templates
    scripts/
      compare_extracts.py       row by row comparison of two CSV files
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
  dbt-repo-setup/               check of what the permission rules decide
  metric-reconciliation/        test questions, answer key and scorecard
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
