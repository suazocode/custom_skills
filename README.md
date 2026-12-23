# custom_skills

Custom skills for [Claude](https://claude.ai). A skill is a folder of
instructions that Claude loads when a task matches it, so the same job gets done
the same way each time.

| Skill | What it does |
|---|---|
| [dbt-pr-review](skills/dbt-pr-review/SKILL.md) | Reviews a dbt pull request and returns a verdict backed by evidence |
| [dbt-unit-tests](skills/dbt-unit-tests/SKILL.md) | Builds dbt unit tests from a ticket's acceptance criteria |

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
```

## Add a skill

1. Create `skills/<skill-name>/SKILL.md` with a `name` and `description` at the
   top. Claude uses the description to decide when to load the skill.
2. Put longer material in `references/`, and link to it from `SKILL.md`.
3. Add a row to the table at the top of this page.

Keep employer and client details out of this repo: no table names, ticket
numbers, people or figures.
