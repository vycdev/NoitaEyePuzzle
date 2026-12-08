#!/usr/bin/env python3
"""Compare a replayed pair table with the two printed receipt targets.

The replay program returns a count; this helper reads the pair table it wrote,
counts the data rows, and compares that count with the targets printed in the
two frozen receipts.  It embeds no target: every number comes from the receipt
JSONs, so the same command works for any receipts of this shape.

Exit 0 only when the table's row count equals both targets and the targets equal
each other.  Any other outcome exits 2 with a named error and names all three
numbers, so a wrong count cannot be mistaken for a pass.
"""
from __future__ import annotations

import argparse
import json
import sys


def load_target(path: str, key: str) -> int:
    with open(path, "r", encoding="utf-8") as handle:
        obj = json.load(handle)
    if key not in obj:
        print(f"TARGET ERROR: key {key!r} is not in {path}")
        raise SystemExit(2)
    value = obj[key]
    if isinstance(value, bool) or not isinstance(value, int):
        print(f"TARGET ERROR: {path} key {key!r} is not an integer: {value!r}")
        raise SystemExit(2)
    return value


def count_rows(path: str) -> tuple[int, int]:
    with open(path, "r", encoding="utf-8") as handle:
        lines = [line for line in handle.read().splitlines() if line.strip()]
    if not lines:
        print(f"TARGET ERROR: {path} is empty")
        raise SystemExit(2)
    return len(lines) - 1, len(lines[0].split("\t"))


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Check a replayed pair table against two receipt targets.")
    parser.add_argument("--pairs", required=True, help="the table the replay program wrote")
    parser.add_argument("--target-a", required=True, help="receipt JSON carrying the first printed target")
    parser.add_argument("--target-a-key", required=True)
    parser.add_argument("--target-b", required=True, help="receipt JSON carrying the second printed target")
    parser.add_argument("--target-b-key", required=True)
    args = parser.parse_args(argv)

    rows, columns = count_rows(args.pairs)
    a = load_target(args.target_a, args.target_a_key)
    b = load_target(args.target_b, args.target_b_key)

    print(f"table\t{args.pairs}")
    print(f"rows\t{rows}")
    print(f"columns\t{columns}")
    print(f"target_a\t{a}")
    print(f"target_b\t{b}")

    problems = []
    if a != b:
        problems.append(f"the two receipts disagree ({a} versus {b})")
    if rows != a:
        problems.append(f"table has {rows} rows, target A is {a}")
    if rows != b:
        problems.append(f"table has {rows} rows, target B is {b}")
    if problems:
        print("TARGET ERROR: " + "; ".join(problems) + "; no receipt, protocol or stream is touched")
        return 2
    print("TARGET OK: table, receipt A and receipt B agree")
    return 0


if __name__ == "__main__":
    sys.exit(main())
