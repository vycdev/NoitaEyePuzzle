#!/usr/bin/env python3
"""Second, independent arithmetic pass over the two frozen receipts.

This script does not import the replay program.  It rebuilds the window spans
from the receipts' own numbers and recounts the surviving union, so the 269 and
246 in the program's preflight are confirmed by a separate implementation.
Reads the two receipt JSONs only: no body file, no label data, no counts on the
eyes.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FIXSIZE = ROOT / "results/fixsize_2041_20261128/STAGE0.json"
WINDOWIMPLY = ROOT / "results/windowimply_2013_20261128/STAGE0.json"


def main() -> int:
    fix = json.loads(FIXSIZE.read_text(encoding="utf-8"))
    wi = json.loads(WINDOWIMPLY.read_text(encoding="utf-8"))

    spans: dict[int, list[int]] = {}
    for w in fix["windows"]:
        wid = w["window"]
        a, b = w["bodies"]
        sa, sb = w["starts"]
        spans[wid] = [a, sa, b, sb, sa + w["width"], sb + w["width"]]

    ledger = wi["extra_removals"]
    listed = 0
    for entry in ledger:
        for group in entry["removed_occurrences"]:
            wid = group["window"]
            for pair in group["pairs"]:
                listed += 1
                span = spans[wid]
                if pair[0] != span[0] or pair[2] != span[2]:
                    print(f"body mismatch at window {wid}: {pair}")
                    return 1
                span[1] = min(span[1], pair[1])
                span[3] = min(span[3], pair[3])
                span[4] = max(span[4], pair[1] + 1)
                span[5] = max(span[5], pair[3] + 1)

    widths_ok = 0
    equal_sides = 0
    four = {x["window"]: x["width"] for x in wi["four_glyph_audit"]["windows"]}
    original = {x["window"]: x["width"] for x in wi["original_audit"]["windows"]}
    for wid, span in spans.items():
        if span[4] - span[1] == four[wid]:
            widths_ok += 1
        if span[4] - span[1] == span[5] - span[3]:
            equal_sides += 1

    base = set()
    for wid, span in spans.items():
        for k in range(span[4] - span[1]):
            base.add((span[0], span[1] + k, span[2], span[3] + k))

    # Reading A: a listed occurrence leaves only its own window, so a coordinate
    # that another window also carries stays unique.  This is the reading the
    # replay program implements.
    per_window = {wid: set() for wid in spans}
    for wid, span in spans.items():
        for k in range(span[4] - span[1]):
            per_window[wid].add((span[0], span[1] + k, span[2], span[3] + k))
    per_window_total = sum(len(s) for s in per_window.values())
    multiplicity: dict[tuple, int] = {}
    for coords in per_window.values():
        for c in coords:
            multiplicity[c] = multiplicity.get(c, 0) + 1
    shared_distinct = sum(1 for n in multiplicity.values() if n > 1)
    shared_extra = sum(n - 1 for n in multiplicity.values())
    max_multiplicity = max(multiplicity.values())
    # Reading B: a listed occurrence leaves every window at once.
    global_set = set(base)

    declared = 0
    mismatch_a = 0
    mismatch_b = 0
    for entry in ledger:
        before_a = set().union(*per_window.values())
        before_b = set(global_set)
        for group in entry["removed_occurrences"]:
            wid = group["window"]
            for pair in group["pairs"]:
                per_window[wid].discard(tuple(pair))
                global_set.discard(tuple(pair))
        lost_a = before_a - set().union(*per_window.values())
        lost_b = before_b - global_set
        declared_pairs = {tuple(p) for p in entry["lost_unique_pairs"]}
        declared += len(declared_pairs)
        if lost_a != declared_pairs:
            mismatch_a += 1
        if lost_b != declared_pairs:
            mismatch_b += 1

    surviving_a = set().union(*per_window.values())
    surviving_b = set(global_set)
    rows = [
        ("windows", len(spans)),
        ("removal_entries", len(ledger)),
        ("listed_occurrences", listed),
        ("reconstructed_width_equals_four_glyph", f"{widths_ok}/{len(spans)}"),
        ("equal_widening", f"{equal_sides}/{len(spans)}"),
        ("reconstructed_width_is_original_minus_eight",
         f"{sum(1 for wid, s in spans.items() if s[4] - s[1] == original[wid] - 8)}/{len(spans)}"),
        ("base_union", len(base)),
        ("per_window_occurrences_before_removal", per_window_total),
        ("shared_distinct_coordinates", shared_distinct),
        ("repeated_occurrences", shared_extra),
        ("max_windows_per_coordinate", max_multiplicity),
        ("declared_lost", declared),
        ("reading_a_per_window_loss_mismatches", mismatch_a),
        ("reading_b_global_loss_mismatches", mismatch_b),
        ("per_window_occurrences_after_removal", sum(len(s) for s in per_window.values())),
        ("reading_a_surviving", len(surviving_a)),
        ("reading_b_surviving", len(surviving_b)),
        ("receipt_unique_pairs", fix.get("unique_pairs")),
        ("receipt_unique_aligned_pairs", wi.get("unique_aligned_pairs")),
        ("body_files_read", 0),
    ]
    out = ROOT / "results/gather_2319_20261208/receipt_arith_2319.tsv"
    out.write_text("check\tvalue\n" + "".join(f"{k}\t{v}\n" for k, v in rows), encoding="utf-8")
    for k, v in rows:
        print(f"{k}\t{v}")

    problems = []
    if mismatch_a:
        problems.append(f"reading A: {mismatch_a} entries lose a set other than the one declared")
    if len(base) != len(surviving_a) + declared:
        problems.append("base union is not reading-A survivors plus declared losses")
    if len(surviving_a) != wi.get("unique_aligned_pairs") or len(surviving_a) != fix.get("unique_pairs"):
        problems.append("reading-A survivors differ from the printed targets")
    if len(surviving_b) == len(surviving_a):
        problems.append("the two removal readings were not discriminated")
    if problems:
        print("INDEPENDENT CHECK FAILED: " + "; ".join(problems))
        return 1
    print("independent arithmetic agrees: reading A reproduces both printed targets, "
          "reading B does not")
    return 0


if __name__ == "__main__":
    sys.exit(main())
