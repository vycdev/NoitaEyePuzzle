#!/usr/bin/env python3
"""Full-scale CSV rehearsal, closing the last difference to the authorised run.

R1 rehearsed the real receipt geometry with invented bodies through the TSV
loader.  The authorised command uses the CSV loader and its exact flag set, so
this script builds a nine-row invented CSV in the shape the real file has (one
header row, id in column 0, name in column 1, values from column 2 on), feeds it
the real receipt geometry, and requires the same counts.  All labels are
invented; no puzzle file is read or hashed.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PLANTED = HERE / "planted"
ROOT = HERE.parent.parent
PROGRAM = HERE / "pairreplay.py"
GEN = HERE / "generated" / "csvrehearsal"
FIXSIZE = ROOT / "results" / "fixsize_2041_20261128" / "STAGE0.json"
WINDOWIMPLY = ROOT / "results" / "windowimply_2013_20261128" / "STAGE0.json"

# Invented label set: 14 ordinary ASCII letters, cycled.  Nothing here is a
# puzzle label; the point is that positions, not glyph values, define a pair.
LABELS = [chr(ord("c") + i) for i in range(14)]
BODY_COUNT = 9
BODY_LENGTH = 400


def invented_row(bid):
    return [(LABELS[(bid * 3 + pos) % len(LABELS)]) for pos in range(BODY_LENGTH)]


def write_csv(path, bodies, interior_gap=False, truncate=None, truncate_len=4):
    lines = ["id,name," + ",".join(f"c{i}" for i in range(BODY_LENGTH))]
    for bid, labels in enumerate(bodies):
        values = list(labels)
        if truncate is not None and bid == truncate:
            values = values[:truncate_len]
        if interior_gap and bid == 3:
            values[17] = ""
        lines.append(",".join([str(bid), f"body{bid}"] + values))
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def run(bodies_path, tag):
    out = GEN / f"{tag}.tsv"
    proc = subprocess.run(
        [sys.executable, str(PROGRAM),
         "--bodies", str(bodies_path), "--bodies-format", "csv",
         "--csv-id-col", "0", "--csv-name-col", "1", "--csv-value-cols", "2:", "--csv-skip-rows", "1",
         "--windows", str(FIXSIZE), "--windows-key", "windows",
         "--removals", str(WINDOWIMPLY), "--removals-key", "extra_removals",
         "--base-mode", "extend",
         "--out", str(out)],
        capture_output=True, text=True,
    )
    return proc, out


def main() -> int:
    GEN.mkdir(parents=True, exist_ok=True)
    bodies = [invented_row(bid) for bid in range(BODY_COUNT)]

    full = PLANTED / "bodies_wide.csv"
    write_csv(full, bodies)
    p, out = run(full, "full")
    count = None
    for line in p.stdout.splitlines():
        if line.startswith("surviving_pairs\t"):
            count = int(line.split("\t")[1])
    labels_ok = 0
    rows = 0
    if count is not None and out.exists():
        text = out.read_text(encoding="utf-8").splitlines()
        for line in text[1:]:
            f = line.split("\t")
            rows += 1
            if f[6] == bodies[int(f[0])][int(f[2])] and f[7] == bodies[int(f[3])][int(f[5])]:
                labels_ok += 1
    ok1 = p.returncode == 0 and count == 246 and rows == 246 and labels_ok == 246

    short = PLANTED / "bodies_wide_short.csv"
    write_csv(short, bodies, truncate=4)
    p2, out2 = run(short, "short")
    ok2 = p2.returncode == 2 and "outside body" in p2.stderr

    gap = PLANTED / "bodies_wide_interior.csv"
    write_csv(gap, bodies, interior_gap=True)
    p3, out3 = run(gap, "gap")
    ok3 = p3.returncode == 2 and "interior empty value cell" in p3.stderr

    rows_out = [
        ("case", "expected", "observed", "verdict", "detail"),
        ("R2", "full-size CSV, exact authorised flags, real receipts: 246 pairs, 246 label-checked rows",
         f"exit={p.returncode} count={count} rows={rows} labels_ok={labels_ok}",
         "PASS" if ok1 else "FAIL", p.stderr.strip()[:160]),
        ("R3", "one body row truncated below the windows: exit 2, out-of-body",
         f"exit={p2.returncode}", "PASS" if ok2 else "FAIL", p2.stderr.strip()[:160]),
        ("R4", "one interior empty CSV cell: exit 2, refused not shifted",
         f"exit={p3.returncode}", "PASS" if ok3 else "FAIL", p3.stderr.strip()[:160]),
    ]
    (HERE / "controls_csv_2319.tsv").write_text(
        "\n".join("\t".join(r) for r in rows_out) + "\n", encoding="utf-8"
    )
    print("\n".join("\t".join(r) for r in rows_out))
    good = ok1 and ok2 and ok3
    print("verdict\t" + ("PASS" if good else "FAIL"))
    return 0 if good else 1


if __name__ == "__main__":
    sys.exit(main())
