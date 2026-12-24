"""Build the project and prove every figure in the answer key.

Needs dbt-duckdb. Usage: python check_cases.py
"""
import csv
import shutil
import subprocess
import sys
import tempfile
from decimal import Decimal as D
from pathlib import Path

import duckdb

HERE = Path(__file__).resolve().parent
JUNE = "ordered_at >= '2026-06-01' and ordered_at < '2026-07-01'"
SALES = f"stg_shop__orders where order_status = 'completed' and {JUNE}"
LONDON = "date_trunc('month', {} at time zone 'UTC' at time zone 'Europe/London') = '2026-06-01'"

# case: (value A, value B, {cause: amount}). The causes must add up to B - A.
# Case 3 is checked on the North region, because its overall totals match.
KEY = {
    "case-01": ("6817.91", "6636.57", {"refunds": "-71.59", "in from May": "84.00", "out to July": "-193.75"}),
    "case-02": ("6817.91", "6076.28", {"no campaign": "-1207.76", "counted twice": "466.13"}),
    "case-03": ("2693.41", "2725.53", {"moved in from South": "52.29", "moved out to South": "-20.17"}),
    "case-04": ("6228.06", "6817.91", {"loaded later": "746.91", "cancelled later": "-157.06"}),
    "case-05": ("6817.91", "6690.79", {"repeated row": "13.88", "changed amount": "9.00", "adjustment": "-150.00"}),
}


def main():
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp) / "project"
        shutil.copytree(HERE / "project", work)
        for step in ("seed", "run"):
            cmd = [sys.executable, "-c", "from dbt.cli.main import cli; cli()", step]
            run = subprocess.run(cmd, cwd=work, capture_output=True, text=True)
            if run.returncode:
                sys.exit(run.stdout)
        with duckdb.connect(str(work / "garden_shop.duckdb"), read_only=True) as db:
            found = measure(db, work)
    ok = True
    for case, (a, b, causes) in KEY.items():
        want = (D(a), D(b), {k: D(v) for k, v in causes.items()})
        got = found[case]
        adds_up = sum(got[2].values()) == got[1] - got[0]
        right = got == want and adds_up
        ok = ok and right
        print(f"{'ok  ' if right else 'FAIL'} {case}: {got[0]} -> {got[1]}, causes add up: {adds_up}")
        for cause, amount in got[2].items():
            print(f"       {amount:>10} {cause}")
    sys.exit(0 if ok else 1)


def measure(db, work):
    def one(sql):
        return db.execute(f"select coalesce(({sql}), 0)").fetchone()[0]

    def report(name):
        return one(f"select sum(sales_amount) from {name} where sales_month = '2026-06-01'")

    trading = report("rpt_trading_sales")
    done = "from stg_shop__orders where order_status = 'completed'"
    touches = "(select count(*) from stg_shop__campaign_touches t where t.order_id = o.order_id)"
    campaign = f"from (select o.*, {touches} as n from stg_shop__orders o where order_status = 'completed' and {JUNE})"
    region = f"""from {SALES.replace('where', 'join stg_shop__customers using (customer_id) where')}
        and region_at_order = '{{}}' and region_name = '{{}}'"""
    copied = "(select order_id from main_raw.raw_board_pack_sales)"
    cancelled = "(select order_id from stg_shop__orders where order_status = 'cancelled')"

    moves = {
        "moved in from South": one("select sum(order_amount) " + region.format("South", "North")),
        "moved out to South": -one("select sum(order_amount) " + region.format("North", "South")),
    }
    if report("rpt_region_sales_v1") != report("rpt_region_sales_v2"):
        sys.exit("case-03: the overall totals should match")

    def north(name):
        return one(f"select sales_amount from {name} where sales_month = '2026-06-01' and region_name = 'North'")

    with open(work / "files" / "finance_june.csv", newline="") as f:
        rows = [(r["Order No"], r["Total"]) for r in csv.DictReader(f)]
    amounts = dict(db.execute(f"select order_id, order_amount from {SALES}").fetchall())
    repeated = changed = adjustment = file_total = D(0)
    seen = set()
    for order, text in rows:
        value = D(text.strip("()").replace(",", "")) * (-1 if text.startswith("(") else 1)
        file_total += value
        if not order:
            adjustment += value
        elif int(order) in seen:
            repeated += value
        else:
            seen.add(int(order))
            changed += value - amounts[int(order)]

    return {
        "case-01": (trading, report("rpt_finance_sales"), {
            "refunds": -one(f"select sum(refund_amount) from stg_shop__refunds where {LONDON.format('refunded_at')}"),
            "in from May": one(f"select sum(order_amount) {done} and ordered_at < '2026-06-01' and {LONDON.format('ordered_at')}"),
            "out to July": -one(f"select sum(order_amount) {done} and {JUNE} and not {LONDON.format('ordered_at')}"),
        }),
        "case-02": (trading, report("rpt_campaign_sales"), {
            "no campaign": -one(f"select sum(order_amount) {campaign} where n = 0"),
            "counted twice": one(f"select sum(order_amount * (n - 1)) {campaign} where n > 1"),
        }),
        "case-03": (north("rpt_region_sales_v1"), north("rpt_region_sales_v2"), moves),
        "case-04": (report("rpt_board_pack_sales"), trading, {
            "loaded later": one(f"select sum(order_amount) from {SALES} and order_id not in {copied}"),
            "cancelled later": -one(f"select sum(cast(amount as decimal(18, 2))) from main_raw.raw_board_pack_sales where order_id in {cancelled}"),
        }),
        "case-05": (trading, file_total, {
            "repeated row": repeated, "changed amount": changed, "adjustment": adjustment,
        }),
    }


if __name__ == "__main__":
    main()
