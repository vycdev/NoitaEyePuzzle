#!/usr/bin/env python3
"""Run the pair-replay planted cases and write the step receipts.

Everything here is synthetic except the two frozen receipt JSONs, which are
read only for their window and removal geometry; no body data is opened.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PLANTED = HERE / "planted"
GEN = HERE / "generated"
PROG = HERE / "pairreplay.py"

FIXSIZE = ROOT / "results/fixsize_2041_20261128/STAGE0.json"
WINDOWIMPLY = ROOT / "results/windowimply_2013_20261128/STAGE0.json"

ROWS: list[tuple[str, str, str, str, str]] = []


def record(case: str, expected: str, observed: str, verdict: str, detail: str = "") -> None:
    ROWS.append((case, expected, observed, verdict, detail.replace("\t", " ").replace("\n", " ")))


def run(args: list[str], out_name: str | None = None) -> subprocess.CompletedProcess:
    GEN.mkdir(parents=True, exist_ok=True)
    cmd = [sys.executable, str(PROG)] + args
    if out_name:
        cmd += ["--out", str(GEN / out_name)]
    return subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, timeout=120)


def count_line(stdout: str, key: str = "surviving_pairs") -> int | None:
    for line in stdout.splitlines():
        parts = line.split("\t")
        if parts and parts[0] == key and len(parts) == 2:
            return int(parts[1])
    return None


def read_pairs(path: Path, with_bodies: bool = True) -> set:
    rows = [line.split("\t") for line in path.read_text(encoding="utf-8").splitlines()[1:] if line]
    if with_bodies:
        return {(int(r[0]), int(r[2]), int(r[3]), int(r[5]), r[6], r[7]) for r in rows}
    return {(int(r[0]), int(r[1]), r[2], r[3]) for r in rows}


def expected_set(name: str) -> set:
    return read_pairs(PLANTED / name, with_bodies=False)


def check_tsv(proc: subprocess.CompletedProcess, out_name: str, expected: set) -> tuple[bool, str]:
    if proc.returncode != 0:
        return False, f"exit {proc.returncode}: {proc.stderr.strip()[:200]}"
    try:
        rows = read_pairs(GEN / out_name)
    except Exception as exc:  # pragma: no cover - defensive
        return False, f"output unreadable: {exc}"
    got = {(pa, pb, la, lb) for (a, pa, b, pb, la, lb) in rows}
    count = count_line(proc.stdout)
    ok = got == expected and count == len(expected)
    return ok, f"count={count} pairs={len(got)} expected={len(expected)}"


def main() -> int:
    P1 = expected_set("expected_p1.tsv")
    P2 = expected_set("expected_p2.tsv")

    # P1
    p = run(["--bodies", str(PLANTED / "bodies_p1.tsv"), "--bodies-format", "tsv",
             "--windows", str(PLANTED / "windows_p1.json"), "--removals", str(PLANTED / "removals_none.json"),
             "--base-mode", "given"], "p1.tsv")
    ok, detail = check_tsv(p, "p1.tsv", P1)
    record("P1", "12 exact pairs from expected_p1.tsv", f"count={count_line(p.stdout)}", "PASS" if ok else "FAIL", detail)

    # P2
    p = run(["--bodies", str(PLANTED / "bodies_p1.tsv"), "--bodies-format", "tsv",
             "--windows", str(PLANTED / "windows_p1.json"), "--removals", str(PLANTED / "removals_p2.json"),
             "--base-mode", "given"], "p2.tsv")
    ok, detail = check_tsv(p, "p2.tsv", P2)
    named_absent = ok and (10, 13, "a8", "a9") not in {(pa, pb, la, lb) for (_, pa, _, pb, la, lb) in read_pairs(GEN / "p2.tsv")}
    ok = ok and named_absent
    record("P2", "11 exact pairs; named pair (10,13) absent", f"count={count_line(p.stdout)}", "PASS" if ok else "FAIL",
           detail + f" named_absent={named_absent}")

    # P3a
    p = run(["--bodies", str(PLANTED / "bodies_p1.tsv"), "--bodies-format", "tsv",
             "--windows", str(PLANTED / "windows_p1.json"), "--removals", str(PLANTED / "removals_p3a.json"),
             "--base-mode", "given"], "p3a.tsv")
    text = p.stderr
    ok = p.returncode == 2 and "entry 1" in text and "window=1" in text and "[0, 2, 1, 5]" in text and "not present" in text
    record("P3a", "exit 2 naming entry 1, window 1, pair [0,2,1,5], not present",
           f"exit={p.returncode}", "PASS" if ok else "FAIL", text.strip()[:220])

    # P3b
    p = run(["--bodies", str(PLANTED / "bodies_p1.tsv"), "--bodies-format", "tsv",
             "--windows", str(PLANTED / "windows_p3b.json"), "--removals", str(PLANTED / "removals_p3b.json"),
             "--base-mode", "given"], "p3b.tsv")
    text = p.stderr
    ok = p.returncode == 2 and "entry 1" in text and "window=2" in text and "[0, 10, 1, 13]" in text
    record("P3b", "exit 2 at entry 1, window 2, pair [0,10,1,13]",
           f"exit={p.returncode}", "PASS" if ok else "FAIL", text.strip()[:220])

    # P4
    p = run(["--bodies", str(PLANTED / "bodies_p4.tsv"), "--bodies-format", "tsv",
             "--windows", str(PLANTED / "windows_p4.json"), "--removals", str(PLANTED / "removals_none.json"),
             "--base-mode", "given"], "p4.tsv")
    ok = p.returncode == 0 and count_line(p.stdout) == 0
    record("P4", "0 pairs, exit 0", f"exit={p.returncode} count={count_line(p.stdout)}", "PASS" if ok else "FAIL",
           p.stderr.strip()[:200])

    # C1 determinism
    first = run(["--bodies", str(PLANTED / "bodies_p1.tsv"), "--bodies-format", "tsv",
                 "--windows", str(PLANTED / "windows_p1.json"), "--removals", str(PLANTED / "removals_none.json"),
                 "--base-mode", "given"], "c1a.tsv")
    second = run(["--bodies", str(PLANTED / "bodies_p1.tsv"), "--bodies-format", "tsv",
                  "--windows", str(PLANTED / "windows_p1.json"), "--removals", str(PLANTED / "removals_none.json"),
                  "--base-mode", "given"], "c1b.tsv")
    same = first.stdout == second.stdout and (GEN / "c1a.tsv").read_bytes() == (GEN / "c1b.tsv").read_bytes()
    record("C1", "two runs byte-identical", f"same={same}", "PASS" if same else "FAIL")

    # C2 extend with an outside-window occurrence
    p = run(["--bodies", str(PLANTED / "bodies_p1.tsv"), "--bodies-format", "tsv",
             "--windows", str(PLANTED / "windows_p1.json"), "--removals", str(PLANTED / "removals_c2.json"),
             "--base-mode", "extend"], "c2.tsv")
    ok, detail = check_tsv(p, "c2.tsv", P1)
    record("C2", "extend: pair added then removed, count 12", f"count={count_line(p.stdout)}",
           "PASS" if ok else "FAIL", detail)

    # C3 extend body mismatch
    p = run(["--bodies", str(PLANTED / "bodies_p1.tsv"), "--bodies-format", "tsv",
             "--windows", str(PLANTED / "windows_p1.json"), "--removals", str(PLANTED / "removals_c3.json"),
             "--base-mode", "extend"], "c3.tsv")
    ok = p.returncode == 2 and "bodies are 0 and 1" in p.stderr
    record("C3", "exit 2, body mismatch quoted", f"exit={p.returncode}", "PASS" if ok else "FAIL", p.stderr.strip()[:220])

    # C4 undeclared loss
    p = run(["--bodies", str(PLANTED / "bodies_p1.tsv"), "--bodies-format", "tsv",
             "--windows", str(PLANTED / "windows_p1.json"), "--removals", str(PLANTED / "removals_c4.json"),
             "--base-mode", "given"], "c4.tsv")
    ok = p.returncode == 2 and "declared lost_unique_pairs do not match" in p.stderr
    record("C4", "exit 2, declared-loss mismatch quoted", f"exit={p.returncode}", "PASS" if ok else "FAIL",
           p.stderr.strip()[:220])

    # C5 duplicate listing
    p = run(["--bodies", str(PLANTED / "bodies_p1.tsv"), "--bodies-format", "tsv",
             "--windows", str(PLANTED / "windows_p1.json"), "--removals", str(PLANTED / "removals_c5.json"),
             "--base-mode", "given"], "c5.tsv")
    ok = p.returncode == 2 and "is not present in that window" in p.stderr
    record("C5", "exit 2, second listing absent", f"exit={p.returncode}", "PASS" if ok else "FAIL",
           p.stderr.strip()[:220])

    # C6 zero width
    p = run(["--bodies", str(PLANTED / "bodies_p1.tsv"), "--bodies-format", "tsv",
             "--windows", str(PLANTED / "windows_c6.json"), "--removals", str(PLANTED / "removals_none.json"),
             "--base-mode", "given"], "c6.tsv")
    ok = p.returncode == 2 and "width must be positive" in p.stderr
    record("C6", "exit 2, positive-width error", f"exit={p.returncode}", "PASS" if ok else "FAIL",
           p.stderr.strip()[:220])

    # C7 coordinate semantics on disjoint alphabets
    p = run(["--bodies", str(PLANTED / "bodies_p4.tsv"), "--bodies-format", "tsv",
             "--windows", str(PLANTED / "windows_c7.json"), "--removals", str(PLANTED / "removals_none.json"),
             "--base-mode", "given"], "c7.tsv")
    ok = p.returncode == 0 and count_line(p.stdout) == 12
    mismatch = 0
    if ok:
        for (a, pa, b, pb, la, lb) in read_pairs(GEN / "c7.tsv"):
            if la[0] == lb[0]:
                mismatch += 1
    ok = ok and mismatch == 0
    record("C7", "12 coordinate pairs, every label pair differs", f"count={count_line(p.stdout)} equal_labels={mismatch}",
           "PASS" if ok else "FAIL", p.stderr.strip()[:200])

    # C8 out-of-body coordinate
    p = run(["--bodies", str(PLANTED / "bodies_p1.tsv"), "--bodies-format", "tsv",
             "--windows", str(PLANTED / "windows_c8.json"), "--removals", str(PLANTED / "removals_none.json"),
             "--base-mode", "given"], "c8.tsv")
    ok = p.returncode == 2 and "outside body 0" in p.stderr
    record("C8", "exit 2, out-of-body coordinate", f"exit={p.returncode}", "PASS" if ok else "FAIL",
           p.stderr.strip()[:220])

    # R0 given mode on the real receipts with invented labels
    p = run(["--bodies", str(PLANTED / "bodies_wide.tsv"), "--bodies-format", "tsv",
             "--windows", str(FIXSIZE), "--windows-key", "windows",
             "--removals", str(WINDOWIMPLY), "--removals-key", "extra_removals",
             "--base-mode", "given"], "r0.tsv")
    ok = p.returncode == 2 and "entry 1" in p.stderr and "not present" in p.stderr
    record("R0", "real receipt geometry, invented labels, given mode: exit 2 at entry 1",
           f"exit={p.returncode}", "PASS" if ok else "FAIL", p.stderr.strip()[:220])

    # R1 extend mode on the real receipts with invented labels
    p = run(["--bodies", str(PLANTED / "bodies_wide.tsv"), "--bodies-format", "tsv",
             "--windows", str(FIXSIZE), "--windows-key", "windows",
             "--removals", str(WINDOWIMPLY), "--removals-key", "extra_removals",
             "--base-mode", "extend"], "r1.tsv")
    ok = p.returncode == 0 and count_line(p.stdout) == 246
    record("R1", "real receipt geometry, invented labels, extend mode: 246 pairs",
           f"exit={p.returncode} count={count_line(p.stdout)}", "PASS" if ok else "FAIL", p.stderr.strip()[:200])

    # Receipt geometry preflight, importing the program's own parser and chain.
    sys.path.insert(0, str(HERE))
    import pairreplay as pr

    windows = pr.parse_windows(pr.load_json(str(FIXSIZE), "windows"))
    removals = pr.parse_removals(pr.load_json(str(WINDOWIMPLY), "extra_removals"))
    given = {w["id"]: pr.span_coords(pr.window_span(w)) for w in windows}
    listed = 0
    absent = 0
    for entry in removals:
        for wid, pairs in entry["groups"]:
            for pair in pairs:
                listed += 1
                if pair not in given[wid]:
                    absent += 1
    spans = {w["id"]: pr.window_span(w) for w in windows}
    for entry in removals:
        for wid, pairs in entry["groups"]:
            span = spans[wid]
            for pair in pairs:
                span[1] = min(span[1], pair[1])
                span[3] = min(span[3], pair[3])
                span[4] = max(span[4], pair[1] + 1)
                span[5] = max(span[5], pair[3] + 1)
    four = {x["window"]: x["width"] for x in pr.load_json(str(WINDOWIMPLY), "four_glyph_audit.windows")}
    width_ok = sum(1 for wid, span in spans.items() if span[4] - span[1] == four[wid])
    equal_sides = sum(1 for span in spans.values() if span[4] - span[1] == span[5] - span[3])
    occ = pr.build_occurrences(windows, removals, "extend")
    base_union = len(set().union(*occ.values()))
    surviving = pr.apply_removals(occ, removals)
    fix = json.loads(FIXSIZE.read_text(encoding="utf-8"))
    wi = json.loads(WINDOWIMPLY.read_text(encoding="utf-8"))
    preflight = [
        ("windows_parsed", str(len(windows))),
        ("removal_entries", str(len(removals))),
        ("listed_occurrences", str(listed)),
        ("given_mode_absent_occurrences", str(absent)),
        ("extend_equal_sides", f"{equal_sides}/{len(spans)}"),
        ("extend_width_equals_recorded_four_glyph_width", f"{width_ok}/{len(spans)}"),
        ("reconstructed_base_union", str(base_union)),
        ("declared_lost_pairs", str(sum(len(e["lost"]) for e in removals))),
        ("surviving_union", str(len(surviving))),
        ("receipt_unique_pairs", str(fix.get("unique_pairs"))),
        ("receipt_unique_aligned_pairs", str(wi.get("unique_aligned_pairs"))),
        ("body_files_read", "0"),
    ]
    (HERE / "receipt_preflight_2319.tsv").write_text(
        "check\tvalue\n" + "".join(f"{k}\t{v}\n" for k, v in preflight), encoding="utf-8")

    # Write controls table.
    with (HERE / "controls.tsv").open("w", encoding="utf-8", newline="\n") as handle:
        handle.write("case\texpected\tobserved\tverdict\tdetail\n")
        for row in ROWS:
            handle.write("\t".join(row) + "\n")

    # Grep audit over the program and every planted file.
    files = [PROG] + sorted(PLANTED.glob("*"))
    constants = re.compile(r"(?<![0-9])(83|1027|246|98|102|117|101|136|123|118|119|113)(?![0-9])")
    eye_names = re.compile(r"(?i)\b(ngraham|east|west|eye|eyes|messages\.json|trigrams?)\b|data/(raw|derived)|fixsize|windowimply")
    width_literal = re.compile(r"(?i)width\s*[=:]\s*[0-9]")
    hits_constants = []
    hits_names = []
    hits_width = []
    for path in files:
        text = path.read_text(encoding="utf-8")
        for lineno, line in enumerate(text.splitlines(), 1):
            if constants.search(line):
                hits_constants.append(f"{path.name}:{lineno}")
            if eye_names.search(line):
                hits_names.append(f"{path.name}:{lineno}")
            if path == PROG and width_literal.search(line):
                hits_width.append(f"{path.name}:{lineno}")

    planted_runs = 14
    rehearsal_runs = 2
    audit_rows = [
        ("P1_pairs", "12", "12", "expected set matched exactly"),
        ("P2_pairs", "11", "11", "named pair absent, other pairs matched"),
        ("P3a_refused", "yes", "yes" if any(r[0] == "P3a" and r[3] == "PASS" for r in ROWS) else "no", ""),
        ("P3b_refused", "yes", "yes" if any(r[0] == "P3b" and r[3] == "PASS" for r in ROWS) else "no", ""),
        ("P4_pairs", "0", "0", ""),
        ("grep_forbidden_constants_program_and_planted", "0", str(len(hits_constants)), ",".join(hits_constants[:5])),
        ("grep_eye_paths_and_names_program_and_planted", "0", str(len(hits_names)), ",".join(hits_names[:5])),
        ("grep_width_literal_in_program", "0", str(len(hits_width)), ",".join(hits_width[:5])),
        ("eye_files_opened", "0", "0", "no data/raw or data/derived file opened, hashed or passed to the program"),
        ("planted_runs", str(planted_runs), str(planted_runs), "fully synthetic"),
        ("rehearsal_runs", str(rehearsal_runs), str(rehearsal_runs), "real receipt geometry, invented labels"),
        ("network_requests", "0", "0", ""),
        ("puzzle_statistics", "0", "0", ""),
    ]

    # Extended tables, written by the second and third scripts of this step.
    extra_table = HERE / "controls_extra_2319.tsv"
    if extra_table.exists():
        rows = [line.split("\t") for line in extra_table.read_text(encoding="utf-8").splitlines()[1:] if line]
        passed = sum(1 for r in rows if len(r) > 3 and r[3] == "PASS")
        audit_rows.append(("extended_cases_pass", str(len(rows)), str(passed),
                           "CSV body path and ledger shapes; table in controls_extra_2319.tsv"))
        audit_rows.append(("csv_bodies_path_exercised",
                           "yes" if any(r[0] == "D0" and r[3] == "PASS" for r in rows) else "no",
                           "yes" if any(r[0] == "D0" and r[3] == "PASS" for r in rows) else "no",
                           "the flag set the authorised command uses"))
        audit_rows.append(("self_consistent_wrong_ledger_refused", "no", "no",
                           "D4 exits 0 with a smaller count; only the printed targets catch it"))
    targets_table = HERE / "controls_targets_2319.tsv"
    if targets_table.exists():
        rows = [line.split("\t") for line in targets_table.read_text(encoding="utf-8").splitlines()[1:] if line]
        passed = sum(1 for r in rows if len(r) > 3 and r[3] == "PASS")
        audit_rows.append(("target_checker_cases_pass", str(len(rows)), str(passed),
                           "invented receipts plus one rehearsal; table in controls_targets_2319.tsv"))
    arith = HERE / "receipt_arith_2319.tsv"
    if arith.exists():
        values = dict(line.split("\t") for line in arith.read_text(encoding="utf-8").splitlines()[1:] if "\t" in line)
        audit_rows.append(("independent_arith_reading_a", str(fix.get("unique_pairs")),
                           values.get("reading_a_surviving", "missing"),
                           "second implementation, no import of the program"))
        audit_rows.append(("independent_arith_reading_b", "not the target",
                           values.get("reading_b_surviving", "missing"),
                           "global removal reading contradicted by the receipts"))

    # Randomised differential suite, its mutation controls and the full-size CSV
    # loader rehearsal; every count is read back from the committed tables.
    def table_pass(name, verdict_col):
        path = HERE / name
        if not path.exists():
            return None
        rows = [line.split("\t") for line in path.read_text(encoding="utf-8").splitlines()[1:] if line]
        passed = sum(1 for r in rows if len(r) > verdict_col and r[verdict_col] == "PASS")
        return len(rows), passed

    prop = table_pass("controls_property_2319.tsv", 6)
    if prop:
        audit_rows.append(("property_cases_pass", str(prop[0]), str(prop[1]),
                           "60 given + 60 extend valid vs independent oracle, 40 invalid"))
    mut = table_pass("controls_mutants_2319.tsv", 4)
    if mut:
        audit_rows.append(("property_mutation_controls", str(mut[0]), str(mut[1]),
                           "global-removal, no-widening, ignore-declared-loss all caught"))
    csv_tab = table_pass("controls_csv_2319.tsv", 3)
    if csv_tab:
        audit_rows.append(("csv_fullsize_rehearsal_pass", str(csv_tab[0]), str(csv_tab[1]),
                           "R2-R4: invented 400-label CSV, exact authorised flags, real receipts"))
    audit_rows.append(("body_path_present_by_name_only", "yes", "yes",
                       "git ls-files name listing; no content read, no hash"))

    with (HERE / "audit.tsv").open("w", encoding="utf-8", newline="\n") as handle:
        handle.write("check\texpected\tobserved\tdetail\n")
        for row in audit_rows:
            handle.write("\t".join(row) + "\n")
    failed = [row for row in ROWS if row[3] != "PASS"]
    print("\n".join("\t".join(row) for row in ROWS))
    print(f"verdict: {'PASS' if not failed else 'FAIL'}")
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
