#!/usr/bin/env python3
"""Per-project airdrop ROI from two CSV files.

Costs (gas, bridge, swap fees) are added per project. Claims are valued at the
price you recorded on the day you received them. A claim with no price is
flagged and NOT counted. Records tool only: not tax, legal or investment advice.
"""
import argparse
import csv
import sys
from collections import defaultdict
from decimal import ROUND_HALF_UP, Decimal as D, InvalidOperation


class InputError(Exception):
    pass


def read_csv(path, required):
    try:
        f = open(path, newline="", encoding="utf-8-sig")
    except FileNotFoundError:
        raise InputError(f"file not found: {path}")
    with f:
        reader = csv.DictReader(f)
        names = [n.strip() for n in (reader.fieldnames or [])]
        missing = [c for c in required if c not in names]
        if missing:
            raise InputError(f"{path}: missing column(s): {', '.join(missing)}")
        rows = []
        for line, raw in enumerate(reader, start=2):
            row = {k.strip(): (v or "").strip() for k, v in raw.items() if k}
            if any(row.values()):
                rows.append((line, row))
        return rows


def number(text):
    """Decimal, or None when empty or not a finite number."""
    try:
        n = D(text)
    except (InvalidOperation, TypeError):
        return None
    return n if n.is_finite() else None


def calculate(costs, claims):
    """costs: [(line, row)], claims: [(line, row)]. Returns (table, problems)."""
    spent, received = defaultdict(D), defaultdict(D)
    problems = []
    for line, r in costs:
        usd = number(r["usd"])
        if usd is None or usd < 0:
            problems.append(f"costs line {line} ({r['project']}): usd '{r['usd']}' is not a valid amount, row not counted")
            continue
        spent[r["project"]] += usd
    for line, r in claims:
        qty, price = number(r["qty"]), number(r["price_at_receipt_usd"])
        if qty is None or qty < 0:
            problems.append(f"claims line {line} ({r['project']} {r['date']}): qty '{r['qty']}' is not valid, row not counted")
            continue
        if price is None or price < 0:
            problems.append(f"claims line {line} ({r['project']} {r['date']}): price at receipt is missing, value not counted")
            received[r["project"]] += D(0)
            continue
        received[r["project"]] += qty * price
    table = []
    for project in sorted(set(spent) | set(received)):
        s, rec = spent[project], received[project]
        net = rec - s
        roi = (net / s * 100).quantize(D("0.1"), ROUND_HALF_UP) if s > 0 else None
        table.append({"project": project, "spent": s, "received": rec, "net": net, "roi_pct": roi})
    return table, problems


def main(argv=None):
    ap = argparse.ArgumentParser(description="Per-project airdrop ROI (records tool, not tax advice).")
    ap.add_argument("costs", help="CSV: project,date,type,usd")
    ap.add_argument("claims", help="CSV: project,date,qty,price_at_receipt_usd")
    args = ap.parse_args(argv)
    try:
        costs = read_csv(args.costs, ["project", "date", "type", "usd"])
        claims = read_csv(args.claims, ["project", "date", "qty", "price_at_receipt_usd"])
    except InputError as e:
        sys.exit(f"ERROR: {e}")
    table, problems = calculate(costs, claims)
    for t in table:
        roi = f"{t['roi_pct']}%" if t["roi_pct"] is not None else "n/a (no costs recorded)"
        print(f"{t['project']}: spent {t['spent']:.2f}, received {t['received']:.2f}, net {t['net']:.2f}, ROI {roi}")
    for p in problems:
        print("CHECK:", p)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
