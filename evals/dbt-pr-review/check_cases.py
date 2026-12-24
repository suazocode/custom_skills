"""Prove the answer key: build main and every case, then compare the data.

Each case must pass its own dbt tests. Clean cases must not change any existing
column; planted bugs must. Needs dbt-duckdb. Usage: python check_cases.py
"""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import duckdb

HERE = Path(__file__).resolve().parent
BUGS = {"case-02", "case-03", "case-05", "case-07", "case-09"}
MODELS = {
    "fct_orders": "order_id, customer_id, order_status, ordered_at, order_total_amount, loaded_at",
    "fct_order_balances": "order_id, items_amount, paid_amount",
    "fct_daily_sales": "order_date, order_count, sales_amount",
    "dim_customers": "customer_id, customer_name, country_code, is_active, created_at, order_count",
}


def dbt(folder, *args):
    cmd = [sys.executable, "-c", "from dbt.cli.main import cli; cli()", *args]
    run = subprocess.run(cmd, cwd=folder, capture_output=True, text=True)
    if run.returncode:
        sys.exit(f"dbt {' '.join(args)} failed in {folder.name}:\n{run.stdout}")


def build(folder):
    """Two nightly runs. The second brings a late order and a status change."""
    dbt(folder, "seed")
    dbt(folder, "run")  # a unit test on an incremental model needs its table to exist
    dbt(folder, "build", "--exclude-resource-type", "seed")
    with duckdb.connect(str(folder / "shop.duckdb")) as db:
        db.execute("""insert into main_raw.raw_orders values
            (107, 4, 'completed', 5.00, '2026-03-01 12:00:00', '2026-03-06 23:00:00')""")
        db.execute("insert into main_raw.raw_order_items values (1010, 107, 'Tea', 2, 6.00)")
        db.execute("""update main_raw.raw_orders
            set status = 'completed', loaded_at = '2026-03-06 23:00:00' where id = 106""")
    dbt(folder, "build", "--exclude-resource-type", "seed")
    with duckdb.connect(str(folder / "shop.duckdb"), read_only=True) as db:
        return {m: db.execute(f"select {c} from {m} order by 1").fetchall() for m, c in MODELS.items()}


def main():
    ok = True
    with tempfile.TemporaryDirectory() as tmp:
        base_dir = Path(tmp) / "main"
        shutil.copytree(HERE / "project", base_dir)
        base = build(base_dir)
        for case in sorted((HERE / "cases").iterdir()):
            folder = Path(tmp) / case.name
            shutil.copytree(HERE / "project", folder)
            shutil.copytree(case / "files", folder, dirs_exist_ok=True)
            result = build(folder)
            changed = [m for m in MODELS if result[m] != base[m]]
            right = bool(changed) == (case.name in BUGS)
            ok = ok and right
            kind = "bug  " if case.name in BUGS else "clean"
            print(f"{'ok  ' if right else 'FAIL'} {case.name} {kind} tests pass; changed: {', '.join(changed) or 'nothing'}")
            if "-v" in sys.argv:
                for m in changed:
                    print("   ", m, "\n      main:", [r for r in base[m] if r not in result[m]], "\n      case:", [r for r in result[m] if r not in base[m]])
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
