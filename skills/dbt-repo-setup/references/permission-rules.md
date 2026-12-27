# Permission rules

`scripts/dbt_permissions.py` writes these. Claude Code checks `deny`, then `ask`,
then `allow`, and the first match wins. So a narrow `allow` can't undo a `deny`.

## What each group does

| Group | Commands or files | Why |
|---|---|---|
| Allow | `parse`, `ls`, `list` | They read project files and don't connect to the warehouse |
| Ask | `run`, `build`, `test`, `seed`, `snapshot`, `clone`, `retry`, `run-operation` | They query or change the warehouse |
| Ask | `--full-refresh`, `-f` | Rebuilds incremental tables, and can lose history the source no longer has |
| Ask | `--profile`, `--profiles-dir` | Can point a harmless-looking command at another connection |
| Deny | Any dbt command naming a production target | Production builds belong in CI or the scheduler |
| Deny | Reading or editing `profiles.yml`, `~/.dbt/`, `.env*`, `*.p8`, `*.pem` | Credentials would end up in the conversation |

`compile`, `show`, `debug`, `deps`, `clean`, `source` and `docs` get no rule, so the
normal prompt applies. `compile` looks harmless but connects to the warehouse.
`debug` prints the host, user and database.

`.env.example` stays readable.

With `--allow-dev-builds`, `run`, `build` and `test` move from ask to allow. The
script refuses this if the default target is a production one.

Every command rule is written for both Bash and PowerShell, because on Windows
Claude Code can use either.

## What the rules can't stop

Tell the user about the ones that apply:

- **The default target.** Rules see the command, not the profile. If the default is
  production, a plain `dbt run` builds production and only the ask prompt stands in
  the way. Best fix: make a dev target the default in `profiles.yml`.
- **Commands inside other commands.** `make build`, `sh -c "dbt run"` or a Python
  script that calls dbt won't match a dbt rule. Check any allowed script first.
- **Programs that open files themselves.** The file rules cover Claude's file tools
  and common commands such as `cat`. A script can still open the file.
- **Similar names.** Blocking `prod` also blocks targets that start with `prod`, such
  as `production` or `product_dev`.
- **Existing wide rules.** `Bash(dbt *)` in `allow` still lets through commands that
  no ask or deny rule matches, such as `dbt --no-use-colors run`. The script warns
  about these. Suggest removing them.

Rules reduce accidents. They aren't a security boundary. The real protection is a
dev login that has no write access to production, so recommend that if the user's
login has it.

## Where the file goes

Project settings load from the folder where Claude Code starts. If dbt is in a
subfolder and the user starts Claude there, put `.claude/` there. Ask if unsure.
