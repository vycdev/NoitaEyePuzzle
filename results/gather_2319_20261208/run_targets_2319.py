#!/usr/bin/env python3
"""Cases for the target checker, on invented receipts and an invented table.

The checker reads its numbers from receipt files, so these cases use invented
receipts whose targets are 12 and 12 (agreeing) and 12 versus 11 (disagreeing);
the table is the twelve-row D0 output.  One extra run uses the two real receipts
with the rehearsal table from R1, which is a geometry rehearsal, not a new count.
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PLANTED = HERE / "planted"
GEN = HERE / "generated"
PROG = HERE / "pairreplay.py"
CHECK = HERE / "check_targets_2319.py"

FIXSIZE = ROOT / "results/fixsize_2041_20261128/STAGE0.json"
WINDOWIMPLY = ROOT / "results/windowimply_2013_20261128/STAGE0.json"

ROWS: list[tuple[str, str, str, str, str]] = []


def record(case: str, expected: str, observed: str, ok: bool, detail: str = "") -> None:
    ROWS.append((case, expected, observed, "PASS" if ok else "FAIL",
                 detail.replace("\t", " ").replace("\n", " ")[:200]))


def run(args: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable] + args, cwd=ROOT, capture_output=True, text=True, timeout=120)


def check(pairs: Path, a: Path, akey: str, b: Path, bkey: str) -> subprocess.CompletedProcess:
    return run([str(CHECK), "--pairs", str(pairs), "--target-a", str(a), "--target-a-key", akey,
                "--target-b", str(b), "--target-b-key", bkey])


def main() -> int:
    GEN.mkdir(parents=True, exist_ok=True)
    table = GEN / "targets_table.tsv"
    p = run([str(PROG), "--bodies", str(PLANTED / "bodies_p1.csv"), "--bodies-format", "csv",
             "--csv-id-col", "0", "--csv-name-col", "1", "--csv-value-cols", "2:", "--csv-skip-rows", "1",
             "--windows", str(PLANTED / "windows_p1.json"), "--removals", str(PLANTED / "removals_none.json"),
             "--base-mode", "given", "--out", str(table)])
    if p.returncode != 0:
        record("T0", "twelve-row invented table", f"exit={p.returncode}", False, p.stderr.strip())
    else:
        record("T0", "twelve-row invented table", "table written", True)

    agree_a = PLANTED / "receipt_fake_12.json"
    agree_b = PLANTED / "receipt_fake_12b.json"
    disagree_b = PLANTED / "receipt_fake_11.json"

    # T1: table and both invented receipts agree.
    p = check(table, agree_a, "unique_pairs", agree_b, "unique_aligned_pairs")
    ok = p.returncode == 0 and "TARGET OK" in p.stdout
    record("T1", "exit 0, TARGET OK", f"exit={p.returncode}", ok, p.stdout.strip()[-120:])

    # T2: one row short.
    short = GEN / "targets_short.tsv"
    lines = table.read_text(encoding="utf-8").splitlines()
    short.write_text("\n".join(lines[:-1]) + "\n", encoding="utf-8")
    p = check(short, agree_a, "unique_pairs", agree_b, "unique_aligned_pairs")
    ok = p.returncode == 2 and "rows, target A is 12" in p.stdout
    record("T2", "exit 2, row-count mismatch quoted", f"exit={p.returncode}", ok, p.stdout.strip()[-140:])

    # T3: the two receipts disagree with each other.
    p = check(table, agree_a, "unique_pairs", disagree_b, "unique_aligned_pairs")
    ok = p.returncode == 2 and "the two receipts disagree" in p.stdout
    record("T3", "exit 2, receipt disagreement quoted", f"exit={p.returncode}", ok, p.stdout.strip()[-140:])

    # T4: a missing target key.
    p = check(table, agree_a, "absent_key", agree_b, "unique_aligned_pairs")
    ok = p.returncode == 2 and "is not in" in p.stdout
    record("T4", "exit 2, missing key quoted", f"exit={p.returncode}", ok, p.stdout.strip()[-140:])

    # T5: geometry rehearsal, real receipts, invented labels, table from R1.
    r1 = GEN / "r1.tsv"
    p = run([str(PROG), "--bodies", str(PLANTED / "bodies_wide.tsv"), "--bodies-format", "tsv",
             "--windows", str(FIXSIZE), "--windows-key", "windows",
             "--removals", str(WINDOWIMPLY), "--removals-key", "extra_removals",
             "--base-mode", "extend", "--out", str(r1)])
    p = check(r1, FIXSIZE, "unique_pairs", WINDOWIMPLY, "unique_aligned_pairs")
    ok = p.returncode == 0 and "TARGET OK" in p.stdout
    record("T5", "rehearsal table and both real receipts agree", f"exit={p.returncode}", ok, p.stdout.strip()[-120:])

    with (HERE / "controls_targets_2319.tsv").open("w", encoding="utf-8", newline="\n") as handle:
        handle.write("case\texpected\tobserved\tverdict\tdetail\n")
        for row in ROWS:
            handle.write("\t".join(row) + "\n")

    for row in ROWS:
        print("\t".join(row[:4]))
    failed = [row for row in ROWS if row[3] != "PASS"]
    print(f"verdict: {'PASS' if not failed else 'FAIL'} ({len(ROWS)} cases)")
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
