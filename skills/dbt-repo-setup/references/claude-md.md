# Writing CLAUDE.md for a dbt repo

It loads in every session, so include only what Claude would get wrong without it.
Leave out what dbt is, anything `dbt_project.yml` already says, and lists of models.

If a `CLAUDE.md` exists, add to it. Point out lines that are out of date or repeat
the code, but don't remove them without a yes.

## Shape

Replace every example value. Drop any line that doesn't apply.

```markdown
# <repo>

## Commands
Run from `<dbt folder>`.
- Check the project: `dbt parse`
- See what a change affects: `dbt ls --select model_name+`
- Build one model and its tests: `dbt build --select model_name --target dev`
- Lint: `sqlfluff lint path/to/model.sql`

## Targets
- Always pass `--target dev`. The default target is `<name>`.
- Production is built by <CI or scheduler>. Never build it from here.
- Always pass `--select`. A full build takes <time or cost, if the user gave it>.

## Conventions
Read `.claude/dbt-conventions.md` before adding or renaming a model.

## Watch out for
- <model>: <what goes wrong, and what to do instead>
```

## What belongs under "Watch out for"

Ask the user, and look for evidence in comments and recent commits:

- Models that must not be full refreshed, because the source has dropped old rows
- Old folders whose style shouldn't be copied
- Sources that arrive late, or are empty in dev
- Models used outside dbt, by a dashboard or another repo, with no exposure
- Macros that override built-in behaviour, such as `generate_schema_name`

Leave the section out if there is nothing real to say. Don't invent a warning.

A rule that must never be broken belongs in the permission rules too. `CLAUDE.md` is
guidance, and guidance can be missed.
