#!/usr/bin/env python3
"""Compare two CSV extracts row by row and show which rows make up the gap.

Usage:
  python compare_extracts.py a.csv b.csv --key-a order_id --key-b "Order No" \
      --amount-a amount --amount-b Total [--strip-zeros] [--show 10]

Amounts are added up per key first, then compared. The buckets always add up to the
gap. Rows with no key are listed separately, as they are often manual adjustments or
subtotals. Standard library only.
"""
import argparse
import csv
import re
import sys
from collections import defaultdict
from decimal import Decimal

PLAIN = re.compile(r"\d*\.?\d+|\d+\.")
THOUSANDS = re.compile(r"\d{1,3}(,\d{3})+(\.\d+)?")


def parse_amount(text, where):
    """Read 1234.5, 1,234.50, -5, (5.00) and £5. Refuse anything ambiguous."""
    s = text.strip()
    negative = s.startswith("(") and s.endswith(")")
    s = s[1:-1] if negative else s
    s = re.sub(r"[£$€\s]", "", s)
    if s[:1] in "+-" and s:
        negative ^= s[0] == "-"
        s = s[1:]
    if not (PLAIN.fullmatch(s) or THOUSANDS.fullmatch(s)):
        sys.exit(f"{where}: can't read the amount {text!r}. Clean it first, so nothing is guessed.")
    value = Decimal(s.replace(",", ""))
    return -value if negative else value


def load(path, key_col, amount_col, strip_zeros):
    totals, counts, no_key = defaultdict(Decimal), defaultdict(int), []
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for col in (key_col, amount_col):
            if col not in (reader.fieldnames or []):
                sys.exit(f"{path}: no column {col!r}. Found: {', '.join(reader.fieldnames or [])}")
        for row in reader:
            if not any((v or "").strip() for v in row.values() if not isinstance(v, list)):
                continue
            where = f"{path} line {reader.line_num}"
            amount = parse_amount(row[amount_col] or "", where)
            key = (row[key_col] or "").strip()
            if strip_zeros and key:
                key = key.lstrip("0") or "0"
            if key:
                totals[key] += amount
                counts[key] += 1
            else:
                label = " | ".join(v.strip() for v in row.values() if isinstance(v, str) and v.strip())
                no_key.append((where, amount, label))
    return totals, counts, no_key


def main():
    # Windows consoles may not default to UTF-8.
    sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("a")
    p.add_argument("b")
    p.add_argument("--key-a", required=True)
    p.add_argument("--key-b", required=True)
    p.add_argument("--amount-a", required=True)
    p.add_argument("--amount-b", required=True)
    p.add_argument("--strip-zeros", action="store_true", help="treat 00123 and 123 as the same key")
    p.add_argument("--show", type=int, default=10, help="rows to list per bucket")
    args = p.parse_args()

    a, count_a, blank_a = load(args.a, args.key_a, args.amount_a, args.strip_zeros)
    b, count_b, blank_b = load(args.b, args.key_b, args.amount_b, args.strip_zeros)
    total_a = sum(a.values(), Decimal()) + sum((x[1] for x in blank_a), Decimal())
    total_b = sum(b.values(), Decimal()) + sum((x[1] for x in blank_b), Decimal())

    buckets = {"Only in A": [], "Only in B": [], "Amount differs": []}
    same = 0
    for k in a.keys() | b.keys():
        if k not in b:
            buckets["Only in A"].append((k, -a[k]))
        elif k not in a:
            buckets["Only in B"].append((k, b[k]))
        elif a[k] != b[k]:
            buckets["Amount differs"].append((k, b[k] - a[k]))
        else:
            same += 1

    print(f"A: {total_a:,}\nB: {total_b:,}\nGap (B - A): {total_b - total_a:,}\n")
    print("| Bucket | Keys or rows | B - A |\n|---|---|---|")
    check = Decimal()
    for name, rows in buckets.items():
        amount = sum((d for _, d in rows), Decimal())
        check += amount
        print(f"| {name} | {len(rows)} | {amount:,} |")
    for name, rows, sign in (("No key in A", blank_a, -1), ("No key in B", blank_b, 1)):
        amount = sum((sign * x[1] for x in rows), Decimal())
        check += amount
        print(f"| {name} | {len(rows)} | {amount:,} |")
    print(f"| Same | {same} | 0 |\n| **Total** | | **{check:,}** |")
    assert check == total_b - total_a

    for name, rows in buckets.items():
        if rows:
            print(f"\n{name}, largest first:")
            for k, d in sorted(rows, key=lambda r: (-abs(r[1]), r[0]))[: args.show]:
                print(f"  {k}: A {a.get(k, 0):,} ({count_a.get(k, 0)} rows), "
                      f"B {b.get(k, 0):,} ({count_b.get(k, 0)} rows), difference {d:,}")
            if len(rows) > args.show:
                print(f"  ... and {len(rows) - args.show} more")
    for name, rows in (("A", blank_a), ("B", blank_b)):
        for where, _, label in rows[: args.show]:
            print(f"\nNo key in {name}: {where}: {label}")
        if len(rows) > args.show:
            print(f"  ... and {len(rows) - args.show} more")
    for name, counts in (("A", count_a), ("B", count_b)):
        repeated = sorted(k for k, n in counts.items() if n > 1)
        if repeated:
            print(f"\nKeys on more than one row in {name}: {len(repeated)} ({', '.join(repeated[: args.show])})")


if __name__ == "__main__":
    main()
