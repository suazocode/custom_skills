#!/usr/bin/env python3
"""Cost a 12-month data roadmap and check the team has time to deliver it.

Usage: python roadmap_cost.py roadmap.csv --capacity 45 [--currency £]
Columns are described in references/roadmap-and-costs.md. Standard library only.
"""
import argparse
import csv
import sys

NUMBERS = [
    "start_month", "duration_months", "team_days", "new_people_cost", "one_off_cost",
    "monthly_run_cost", "annual_benefit", "uncertainty_pct",
]
WHOLE = {"start_month", "duration_months"}
MONTHS = 12


def load(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        missing = [c for c in ["initiative", *NUMBERS] if c not in (reader.fieldnames or [])]
        if missing:
            sys.exit(f"Missing columns: {', '.join(missing)}")
        rows = []
        for line, raw in enumerate(reader, start=2):
            row = {"initiative": (raw["initiative"] or "").strip()}
            for col in NUMBERS:
                text = (raw[col] or "").strip().replace(",", "")
                if not text:
                    sys.exit(f"Line {line}: {col} is blank. Use 0 only if it really is zero.")
                try:
                    row[col] = int(text) if col in WHOLE else float(text)
                except ValueError:
                    sys.exit(f"Line {line}: {col} is not a valid number: {text}")
                if not 0 <= row[col] < float("inf"):
                    sys.exit(f"Line {line}: {col} must be zero or more")
            if not 1 <= row["start_month"] <= MONTHS or row["duration_months"] < 1:
                sys.exit(f"Line {line}: start_month must be 1-12 and duration_months at least 1")
            if row["uncertainty_pct"] > 100:
                sys.exit(f"Line {line}: uncertainty_pct must be 100 or less")
            rows.append(row)
    if not rows:
        sys.exit("No initiatives found")
    return rows


def cost(row):
    """Year-one figures. New people are spread evenly; one-off costs fall at the start."""
    end = row["start_month"] + row["duration_months"] - 1
    share = (min(end, MONTHS) - row["start_month"] + 1) / row["duration_months"]
    live = max(0, MONTHS - end)
    build = row["one_off_cost"] + row["new_people_cost"]
    year_one = row["one_off_cost"] + row["new_people_cost"] * share + row["monthly_run_cost"] * live
    net = row["annual_benefit"] / 12 - row["monthly_run_cost"]
    u = row["uncertainty_pct"] / 100
    return {
        "end": end,
        "year_one": year_one,
        "year_one_high": year_one * (1 + u),
        "ongoing": row["monthly_run_cost"] * 12,
        "benefit": row["annual_benefit"] / 12 * live,
        "benefit_low": row["annual_benefit"] / 12 * live * (1 - u),
        "payback": build / net if row["annual_benefit"] and net > 0 else None,
    }


def main():
    # Windows consoles may not default to UTF-8, which would break the pound sign.
    sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("csv")
    p.add_argument("--capacity", type=float, required=True, help="team days free for the roadmap each month")
    p.add_argument("--currency", default="£")
    a = p.parse_args()
    rows = load(a.csv)

    def money(x):
        return f"{a.currency}{x:,.0f}"

    print("| Initiative | Months | Team days | Year-one cost | High case | Yearly run cost | Payback once live |")
    print("|---|---|---|---|---|---|---|")
    total = dict.fromkeys(["year_one", "year_one_high", "ongoing", "benefit", "benefit_low"], 0.0)
    load_by_month = [0.0] * MONTHS
    late = []
    for r in rows:
        c = cost(r)
        for k in total:
            total[k] += c[k]
        for m in range(r["start_month"], min(c["end"], MONTHS) + 1):
            load_by_month[m - 1] += r["team_days"] / r["duration_months"]
        if c["end"] > MONTHS:
            late.append(r["initiative"])
        if c["payback"] is not None:
            payback = f"{c['payback']:.0f} months"
        else:
            payback = "never" if r["annual_benefit"] else "not a money case"
        print(f"| {r['initiative']} | {r['start_month']}-{c['end']} | {r['team_days']:g} | {money(c['year_one'])} "
              f"| {money(c['year_one_high'])} | {money(c['ongoing'])} | {payback} |")

    print(f"\nNew money in year one: {money(total['year_one'])} expected, {money(total['year_one_high'])} high case")
    print(f"Added yearly run cost once all are live: {money(total['ongoing'])}")
    print(f"Benefit within year one: {money(total['benefit_low'])} low case, {money(total['benefit'])} expected")
    print("Team days are existing staff, so they are not in the cost.")

    print("\n| Month | Team days needed | Available | |\n|---|---|---|---|")
    for m, need in enumerate(load_by_month, start=1):
        print(f"| {m} | {need:.0f} | {a.capacity:g} | {'OVERBOOKED' if need > a.capacity + 1e-9 else ''} |")
    if late:
        print(f"\nNot finished within 12 months: {', '.join(late)}")


if __name__ == "__main__":
    main()
