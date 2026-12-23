# custom_skills

My custom skills for Claude. Each folder in `skills/` is one skill.

| Skill | What it does |
|---|---|
| [dbt-pr-review](skills/dbt-pr-review/SKILL.md) | Reviews a dbt PR for grain, joins, incremental logic, tests, contracts and deployment risk |

## Install in Claude Code

From the root of this repo, in PowerShell:

```powershell
New-Item -ItemType Directory -Force "$env:USERPROFILE\.claude\skills" | Out-Null
Copy-Item -Recurse -Force .\skills\dbt-pr-review "$env:USERPROFILE\.claude\skills\"
```

Run the copy again after changing a skill. Then start a new session in a dbt repo
and ask "review PR 42", or type `/dbt-pr-review`.

## Add a skill

Create `skills/<skill-name>/SKILL.md` with `name` and `description` at the top.
Put longer material in `references/` and link to it from `SKILL.md`.

Keep employer and client details out of this repo: no table names, ticket
numbers, people or figures.
