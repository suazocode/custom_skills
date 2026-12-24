"""Copy the test project somewhere the answer key can't be found, and build it.

Needs dbt-duckdb. Usage: python setup_eval.py <new-folder>
"""
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[1]


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    target = Path(sys.argv[1]).resolve()
    if target.exists():
        sys.exit(f"{target} already exists. Choose a new folder.")
    if target.is_relative_to(REPO_ROOT):
        sys.exit("Choose a folder outside this repo, so the answer key stays hidden.")
    shutil.copytree(HERE / "project", target)
    for step in ("seed", "run"):
        cmd = [sys.executable, "-c", "from dbt.cli.main import cli; cli()", step]
        run = subprocess.run(cmd, cwd=target, capture_output=True, text=True)
        if run.returncode:
            sys.exit(f"dbt {step} failed:\n{run.stdout}")
    print(f"Ready: {target}")


if __name__ == "__main__":
    main()
