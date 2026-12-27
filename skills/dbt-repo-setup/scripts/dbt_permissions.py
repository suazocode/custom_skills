"""Merge dbt safety rules into a Claude Code settings.json.

Prints the rules it would add. Nothing is changed unless --write is given.
Existing settings are kept. Needs only the Python standard library.

    python dbt_permissions.py --settings .claude/settings.json \
        --default-target dev --prod-target prod [--write]
"""
import argparse
import json
import re
import sys
from pathlib import Path

TOOLS = ("Bash", "PowerShell")
OFFLINE = ("parse", "ls", "list")
DEV_BUILDS = ("run", "build", "test")
OTHER_WRITES = ("seed", "snapshot", "clone", "retry", "run-operation")
SECRETS = ("**/profiles.yml", "~/.dbt/**", "**/.env", "**/.env.*", "**/*.p8", "**/*.pem")
NOT_SECRET = "!**/.env.example"


def build_rules(dbt_commands, prod_targets, secret_paths, allow_dev_builds):
    allow, ask, deny = [], [], []

    def add(group, pattern):
        group.extend(f"{tool}({pattern})" for tool in TOOLS)

    for dbt in dbt_commands:
        for sub in OFFLINE:
            add(allow, f"{dbt} {sub} *")
        for sub in DEV_BUILDS:
            add(allow if allow_dev_builds else ask, f"{dbt} {sub} *")
        for sub in OTHER_WRITES:
            add(ask, f"{dbt} {sub} *")
        for flag in ("--full-refresh", "-f", "-f *", "--profile*"):
            add(ask, f"{dbt} * {flag}")
        add(ask, f"{dbt} * --full-refresh *")
        for target in prod_targets:
            # The flag can come before or after the subcommand, so there is no
            # space before it here: "dbt --target prod run" has to match too.
            for flag in ("--target ", "--target=", "-t ", "-t"):
                for quote in ("", '"', "'"):
                    add(deny, f"{dbt} *{flag}{quote}{target}*")

    for action in ("Read", "Edit"):
        deny.extend(f"{action}({path})" for path in (*SECRETS, *secret_paths))
        # An exception only applies to rules listed before it.
        deny.append(f"{action}({NOT_SECRET})")
    return {"allow": allow, "ask": ask, "deny": deny}


def load(path):
    if not path.exists():
        return {}
    try:
        settings = json.loads(path.read_text(encoding="utf-8-sig") or "{}")
    except json.JSONDecodeError as error:
        sys.exit(f"{path} is not valid JSON ({error}). Fix it first; nothing was changed.")
    permissions = settings.get("permissions", {}) if isinstance(settings, dict) else None
    if not isinstance(permissions, dict) or not all(
        isinstance(permissions.get(group, []), list) for group in ("allow", "ask", "deny")
    ):
        sys.exit(f"{path} doesn't have the expected layout. Nothing was changed.")
    return settings


def matches(rule, command):
    """Whether a Bash or PowerShell rule covers a command. Used for warnings only."""
    if rule in TOOLS:
        return True
    found = re.fullmatch(r"(?:Bash|PowerShell)\((.*)\)", rule, re.S)
    if not found:
        return False
    pattern = re.sub(r":\*$", " *", found.group(1))
    if pattern.endswith(" *") and pattern.count("*") == 1 and command == pattern[:-2]:
        return True
    regex = ".*".join(re.escape(part) for part in pattern.split("*"))
    return re.fullmatch(regex, command, re.S) is not None


def warnings(existing, args):
    found = []
    for dbt in args.dbt:
        for rule in existing.get("allow", []):
            if matches(rule, f"{dbt} --no-use-colors run"):
                found.append(f"allow has {rule}, which lets some dbt builds run unasked. Consider removing it.")
        if args.allow_dev_builds:
            for rule in existing.get("ask", []) + existing.get("deny", []):
                if any(matches(rule, f"{dbt} {sub}") for sub in DEV_BUILDS):
                    found.append(f"{rule} is already set and still overrides --allow-dev-builds.")
    if args.default_target in args.prod_target:
        found.append(
            f"'{args.default_target}' is the default target and is production. A plain dbt run "
            "would build it. Make a dev target the default in profiles.yml."
        )
    if not args.prod_target:
        found.append("No production target was given, so none is blocked.")
    return list(dict.fromkeys(found))


def parse_args(argv):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--settings", type=Path, default=Path(".claude/settings.json"))
    parser.add_argument("--default-target", required=True, help="target used when none is given")
    parser.add_argument("--prod-target", action="append", default=[], help="repeat for each one")
    parser.add_argument("--dbt", action="append", help='how dbt is called, such as "uv run dbt"')
    parser.add_argument("--secret-path", action="append", default=[], help="extra file or glob to protect")
    parser.add_argument("--allow-dev-builds", action="store_true")
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args(argv)
    args.dbt = args.dbt or ["dbt"]
    for name in [args.default_target, *args.prod_target]:
        if not re.fullmatch(r"[\w.-]+", name):
            parser.error(f"unexpected target name: {name!r}")
    for command in args.dbt:
        if not re.fullmatch(r"[\w./-]+( [\w./-]+)*", command):
            parser.error(f"unexpected dbt command: {command!r}")
    if args.allow_dev_builds and args.default_target in args.prod_target:
        parser.error("--allow-dev-builds is refused: the default target is a production one")
    return args


def main(argv=None):
    args = parse_args(argv)
    settings = load(args.settings)
    permissions = settings.setdefault("permissions", {})
    notes = warnings(permissions, args)
    rules = build_rules(args.dbt, args.prod_target, args.secret_path, args.allow_dev_builds)

    added = 0
    for group, wanted in rules.items():
        current = permissions.setdefault(group, [])
        new = [rule for rule in dict.fromkeys(wanted) if rule not in current]
        current.extend(new)
        added += len(new)
        print(f"{group}: {len(new)} to add")
        for rule in new:
            print(f"  + {rule}")
    for note in notes:
        print(f"WARNING: {note}")

    if not args.write:
        print("Preview only. Nothing was changed.")
    elif added:
        args.settings.parent.mkdir(parents=True, exist_ok=True)
        text = json.dumps(settings, indent=2, ensure_ascii=False) + "\n"
        args.settings.write_text(text, encoding="utf-8")
        print(f"Wrote {args.settings}")
    else:
        print("Already up to date.")


if __name__ == "__main__":
    main()
