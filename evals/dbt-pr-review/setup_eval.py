"""Create a throwaway dbt repo with main and one branch per case.

Usage: python setup_eval.py <new-folder>
The folder must be outside this repo, so a reviewer can't find the answer key.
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

    work, origin = target / "shop", target / "origin.git"

    def git(*args):
        subprocess.run(["git", *args], cwd=work, check=True, stdout=subprocess.DEVNULL)

    shutil.copytree(HERE / "project", work)
    shutil.copy(REPO_ROOT / "templates" / "REVIEW.md", work / "REVIEW.md")
    subprocess.run(["git", "init", "-q", "--bare", "-b", "main", str(origin)], check=True)
    git("init", "-q", "-b", "main")
    for key, value in {
        "user.name": "Shop Dev",
        "user.email": "dev@example.com",
        "commit.gpgsign": "false",
        "core.autocrlf": "false",
    }.items():
        git("config", key, value)
    git("add", "-A")
    git("commit", "-q", "-m", "Shop dbt project")
    git("remote", "add", "origin", str(origin))
    git("push", "-q", "-u", "origin", "main")
    git("remote", "set-head", "origin", "main")

    cases = sorted((HERE / "cases").iterdir())
    for case in cases:
        git("checkout", "-q", "-b", case.name, "main")
        shutil.copytree(case / "files", work, dirs_exist_ok=True)
        git("add", "-A")
        git("commit", "-q", "-F", str(case / "PR.md"))
        git("push", "-q", "-u", "origin", case.name)
    git("checkout", "-q", "main")
    print(f"Ready: {work} ({len(cases)} branches)")


if __name__ == "__main__":
    main()
