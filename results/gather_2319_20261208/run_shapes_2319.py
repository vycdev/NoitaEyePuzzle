#!/usr/bin/env python3
"""Extended shape checks for the pair-replay tool: CSV bodies and ledger shapes.

Everything here is synthetic.  The only real files touched are the two frozen
receipt JSONs, used by the first runner; this script reads no receipt at all.
Each case's expected outcome is stated in the note before the script was run.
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

CSV_FLAGS = [
    "--bodies-format", "csv",
    "--csv-id-col", "0",
    "--csv-name-col", "1",
    "--csv-value-cols", "2:",
    "--csv-skip-rows", "1",
]

ROWS: list[tuple[str, str, str, str, str]] = []


def record(case: str, expected: str, observed: str, ok: bool, detail: str = "") -> None:
    ROWS.append((case, expected, observed, "PASS" if ok else "FAIL",
                 detail.replace("\t", " ").replace("\n", " ")[:220]))


def run(args: list[str], out_name: str | None = None) -> subprocess.CompletedProcess:
    GEN.mkdir(parents=True, exist_ok=True)
    cmd = [sys.executable, str(PROG)] + args
    if out_name:
        cmd += ["--out", str(GEN / out_name)]
    return subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, timeout=120)


def count_line(stdout: str) -> int | None:
    for line in stdout.splitlines():
        parts = line.split("\t")
        if len(parts) == 2 and parts[0] == "surviving_pairs":
            return int(parts[1])
    return None


def coords(path: Path) -> set:
    """Read either the compact expected form (pos_a, pos_b, label_a, label_b)
    or the program's output form (body_a, name_a, pos_a, body_b, name_b, pos_b,
    label_a, label_b) and return absolute coordinates."""
    rows = [line.split("\t") for line in path.read_text(encoding="utf-8").splitlines()[1:] if line]
    if rows and len(rows[0]) == 4:
        return {(0, int(r[0]), 1, int(r[1])) for r in rows}
    return {(int(r[0]), int(r[2]), int(r[3]), int(r[5])) for r in rows}


def labels(path: Path) -> set:
    rows = [line.split("\t") for line in path.read_text(encoding="utf-8").splitlines()[1:] if line]
    if rows and len(rows[0]) == 4:
        return {(r[2], r[3]) for r in rows}
    return {(r[6], r[7]) for r in rows}


def base(mode: str, bodies: str, windows: str, removals: str, csv: bool = False) -> list[str]:
    args = ["--bodies", str(PLANTED / bodies)]
    args += CSV_FLAGS if csv else ["--bodies-format", "tsv"]
    args += ["--windows", str(PLANTED / windows), "--removals", str(PLANTED / removals),
             "--base-mode", mode]
    return args


def main() -> int:
    expected_coords = coords(PLANTED / "expected_p1.tsv")
    n_expected = len(expected_coords)
    # expected_p1.tsv labels are aK; the CSV bodies spell the same labels as K.
    expected_labels = {((la[1:]), (lb[1:])) for la, lb in labels(PLANTED / "expected_p1.tsv")}

    # D0: the CSV body path, same invented geometry as P1.
    p = run(base("given", "bodies_p1.csv", "windows_p1.json", "removals_none.json", csv=True), "d0.tsv")
    ok = p.returncode == 0 and count_line(p.stdout) == n_expected \
        and coords(GEN / "d0.tsv") == expected_coords and labels(GEN / "d0.tsv") == expected_labels
    record("D0", f"csv bodies, count {n_expected}, same coordinates and labels",
           f"exit={p.returncode} count={count_line(p.stdout)}", ok, p.stderr.strip())

    # D1/D2: a removal entry that names a window the list does not contain.
    for case, mode in (("D1", "given"), ("D2", "extend")):
        p = run(base(mode, "bodies_p1.tsv", "windows_p1.json", "removals_d1.json"), f"{case.lower()}.tsv")
        ok = p.returncode == 2 and "names window 9" in p.stderr and "entry 1" in p.stderr \
            and "entry_json" in p.stderr
        record(case, "exit 2, unknown window quoted", f"exit={p.returncode}", ok, p.stderr.strip())

    # D3: an entry that declares a loss it does not cause.
    p = run(base("given", "bodies_p1.tsv", "windows_p1.json", "removals_d3.json"), "d3.tsv")
    ok = p.returncode == 2 and "declared-but-still-unique=[(0, 10, 1, 13)]" in p.stderr
    record("D3", "exit 2, phantom declared loss quoted", f"exit={p.returncode}", ok, p.stderr.strip())

    # D4: a self-consistent ledger that removes two genuine occurrences.
    p = run(base("given", "bodies_p1.tsv", "windows_p1.json", "removals_d4.json"), "d4.tsv")
    ok = p.returncode == 0 and count_line(p.stdout) == n_expected - 2
    record("D4", f"self-consistent extra removals accepted: count {n_expected - 2} (limitation)",
           f"exit={p.returncode} count={count_line(p.stdout)}", ok, p.stderr.strip())

    # D5: a pair with three components.
    p = run(base("given", "bodies_p1.tsv", "windows_p1.json", "removals_d5.json"), "d5.tsv")
    ok = p.returncode == 2 and "four integers" in p.stderr and "entry 1" in p.stderr
    record("D5", "exit 2, short pair refused", f"exit={p.returncode}", ok, p.stderr.strip())

    # D6: the same window id twice.
    p = run(base("given", "bodies_p1.tsv", "windows_d6.json", "removals_none.json"), "d6.tsv")
    ok = p.returncode == 2 and "appears twice" in p.stderr
    record("D6", "exit 2, duplicate window id refused", f"exit={p.returncode}", ok, p.stderr.strip())

    # D7: a window that names a body id that is not loaded.
    p = run(base("given", "bodies_p1.tsv", "windows_d7.json", "removals_none.json"), "d7.tsv")
    ok = p.returncode == 2 and "not loaded" in p.stderr
    record("D7", "exit 2, unloaded body id refused", f"exit={p.returncode}", ok, p.stderr.strip())

    # D8: extend mode, a ledger occurrence that widens only one side.
    p = run(base("extend", "bodies_p1.tsv", "windows_p1.json", "removals_d8.json"), "d8.tsv")
    ok = p.returncode == 2 and "unequally" in p.stderr
    record("D8", "exit 2, one-sided widening refused", f"exit={p.returncode}", ok, p.stderr.strip())

    # D9: an empty entry is a legal no-op.
    p = run(base("given", "bodies_p1.tsv", "windows_p1.json", "removals_d9.json"), "d9.tsv")
    ok = p.returncode == 0 and count_line(p.stdout) == n_expected
    record("D9", f"empty entry is a no-op: count {n_expected}", f"exit={p.returncode} count={count_line(p.stdout)}", ok, p.stderr.strip())

    # D10: an interior empty CSV cell is refused, not shifted away.
    p = run(base("given", "bodies_p1_interior.csv", "windows_p1.json", "removals_none.json", csv=True), "d10.tsv")
    ok = p.returncode == 2 and "interior empty value cell" in p.stderr
    record("D10", "exit 2, interior empty CSV cell refused", f"exit={p.returncode}", ok, p.stderr.strip())

    # D11: a CSV body shorter than the window it must feed.
    p = run(base("given", "bodies_p1_short.csv", "windows_p1.json", "removals_none.json", csv=True), "d11.tsv")
    ok = p.returncode == 2 and "outside body" in p.stderr
    record("D11", "exit 2, short CSV body refused", f"exit={p.returncode}", ok, p.stderr.strip())

    # D12: a pair whose fourth component is a string.
    p = run(base("given", "bodies_p1.tsv", "windows_p1.json", "removals_d12.json"), "d12.tsv")
    ok = p.returncode == 2 and "must be an integer" in p.stderr
    record("D12", "exit 2, string pair element refused", f"exit={p.returncode}", ok, p.stderr.strip())

    # D13: the five-element window form used by the other receipt.
    p = run(base("given", "bodies_p1.tsv", "windows_d13.json", "removals_none.json"), "d13.tsv")
    ok = p.returncode == 0 and count_line(p.stdout) == n_expected and coords(GEN / "d13.tsv") == expected_coords
    record("D13", f"five-element window form: count {n_expected}, same coordinates",
           f"exit={p.returncode} count={count_line(p.stdout)}", ok, p.stderr.strip())

    # D14: a negative start.
    p = run(base("given", "bodies_p1.tsv", "windows_d14.json", "removals_none.json"), "d14.tsv")
    ok = p.returncode == 2 and "non-negative" in p.stderr
    record("D14", "exit 2, negative start refused", f"exit={p.returncode}", ok, p.stderr.strip())

    # D15/D16: two windows over the same coordinates; a listed occurrence leaves
    # only its own window, so the pair stays unique until every window drops it.
    p = run(base("given", "bodies_p1.tsv", "windows_d15.json", "removals_d15.json"), "d15.tsv")
    ok = p.returncode == 0 and count_line(p.stdout) == n_expected
    record("D15", f"pair dropped from one of two equal windows survives: count {n_expected}",
           f"exit={p.returncode} count={count_line(p.stdout)}", ok, p.stderr.strip())

    p = run(base("given", "bodies_p1.tsv", "windows_d15.json", "removals_d16.json"), "d16.tsv")
    ok = p.returncode == 0 and count_line(p.stdout) == n_expected - 1 \
        and (0, 10, 1, 13) not in coords(GEN / "d16.tsv")
    record("D16", f"pair dropped from both windows is lost: count {n_expected - 1}",
           f"exit={p.returncode} count={count_line(p.stdout)}", ok, p.stderr.strip())

    with (HERE / "controls_extra_2319.tsv").open("w", encoding="utf-8", newline="\n") as handle:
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
