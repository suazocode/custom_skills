"""Check what the generated rules decide for real dbt commands.

Follows Claude Code's documented matching: deny, then ask, then allow. It imitates
the matcher, so a pass doesn't replace trying the rules in Claude Code.

    python evals/dbt-repo-setup/check_rules.py
"""
import contextlib
import io
import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "skills/dbt-repo-setup/scripts"))
import dbt_permissions as dp  # noqa: E402

DEFAULT = {
    "dbt parse": "allow",
    "dbt ls": "allow",
    "dbt ls --select fct_orders+": "allow",
    "dbt run": "ask",
    "dbt build --select fct_orders --target dev": "ask",
    "dbt run-operation drop_old_schemas": "ask",
    "dbt snapshot": "ask",
    "dbt retry": "ask",
    "dbt ls --profiles-dir /elsewhere": "ask",
    "dbt run --target prod": "deny",
    "dbt run --target=prod": "deny",
    'dbt run --target "prod"': "deny",
    "dbt run -t prod --select fct_orders": "deny",
    "dbt run -tprod": "deny",
    "dbt --target prod run": "deny",
    "dbt build --target production": "deny",
    "dbt run --target dev --select prod_sales": "ask",
    "dbt compile": "prompt",
    "dbt debug": "prompt",
    "dbt deps": "prompt",
    "dbt --no-use-colors run": "prompt",
    "uv run dbt parse": "allow",
    "uv run dbt run --target prod": "deny",
}
DEV_BUILDS = {
    "dbt run": "allow",
    "dbt build --select fct_orders --target dev": "allow",
    "dbt build --fail-fast": "allow",
    "dbt run --full-refresh": "ask",
    "dbt run --full-refresh --select fct_orders": "ask",
    "dbt run -f": "ask",
    "dbt run -f --select fct_orders": "ask",
    "dbt run --profile other": "ask",
    "dbt seed": "ask",
    "dbt run --target prod": "deny",
}


def decide(rules, tool, command):
    for group in ("deny", "ask", "allow"):
        if any(r.startswith(tool + "(") and dp.matches(r, command) for r in rules[group]):
            return group
    return "prompt"


def quiet(argv):
    output = io.StringIO()
    code = 0
    with contextlib.redirect_stdout(output), contextlib.redirect_stderr(output):
        try:
            dp.main(argv)
        except SystemExit as stop:
            code = stop.code
    return code, output.getvalue()


failures = []


def check(name, passed):
    if not passed:
        failures.append(name)


count = 0
for dev_builds, cases in ((False, DEFAULT), (True, DEV_BUILDS)):
    rules = dp.build_rules(["dbt", "uv run dbt"], ["prod"], [], dev_builds)
    for tool in dp.TOOLS:
        for command, expected in cases.items():
            count += 1
            actual = decide(rules, tool, command)
            check(f"{tool} {command!r}: expected {expected}, got {actual}", actual == expected)

with tempfile.TemporaryDirectory() as folder:
    path = Path(folder) / ".claude" / "settings.json"
    base = ["--settings", str(path), "--default-target", "dev", "--prod-target", "prod"]
    quiet(base)
    check("preview writes nothing", not path.exists())
    path.parent.mkdir()
    path.write_text(json.dumps({"model": "x", "permissions": {"allow": ["Bash(dbt *)"], "deny": ["Read(a)"]}}))
    _, output = quiet(base + ["--write"])
    saved = json.loads(path.read_text())
    check("keeps other settings", saved["model"] == "x" and saved["permissions"]["deny"][0] == "Read(a)")
    check("warns about a broad allow rule", "WARNING: allow has Bash(dbt *)" in output)
    before = path.read_text()
    quiet(base + ["--write"])
    check("running twice changes nothing", path.read_text() == before)
    path.write_text("{ broken")
    code, _ = quiet(base + ["--write"])
    check("leaves broken JSON alone", bool(code) and path.read_text() == "{ broken")
    code, _ = quiet(["--default-target", "prod", "--prod-target", "prod", "--allow-dev-builds"])
    check("refuses free builds on a prod default", bool(code))

for failure in failures:
    print("FAIL", failure)
print(f"{count} command checks and 6 file checks, {len(failures)} failed")
sys.exit(bool(failures))
