"""Fresh tests of removing only matching registered source offsets from the lag score."""

import argparse
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import time

from copy_stress import ARMS, WIDTHS, assess, cell_name, copy_sites, make_group
from phase_lag import (
    BODY_COUNT, LAGS, MODULUS, NOTE, PERIODS, RESULTS, SOURCE, SPLIT, Unavailable,
    audited_menu, excess, read_runes, sha, utc,
)
from source_null import REFERENCE_COUNT, TEST_COUNT

REF = RESULTS / "PAIR_MASK_REFERENCE.json"
EVAL = RESULTS / "PAIR_MASK_EVALUATION.json"


def removed_counts(packet, cuts, lag):
    parts = [0, 0, 0, 0]
    for first, (lo, hi) in zip(packet[:SPLIT], cuts[:SPLIT]):
        for second, (start, stop) in zip(packet[SPLIT:], cuts[SPLIT:]):
            if lo % MODULUS != start % MODULUS:
                continue
            for offset in range(lag, min(hi - lo, stop - start)):
                earlier = first[lo + offset - lag] == second[start + offset - lag]
                current = first[lo + offset] == second[start + offset]
                parts[0] += earlier and current
                parts[1] += earlier
                parts[2] += current
                parts[3] += 1
    return tuple(parts)


def replay_removed(packet, cuts, lag):
    left = {}
    right = {}
    for i, (body, (lo, hi)) in enumerate(zip(packet, cuts)):
        pool = left if i < SPLIT else right
        for t in range(lo + lag, hi):
            key = t % MODULUS, t - lo
            pool.setdefault(key, []).append((body[t - lag], body[t]))
    pairs = [((a, b), (c, d)) for key, train in left.items()
             for a, b in train for c, d in right.get(key, ())]
    return (sum(x == y for x, y in pairs),
            sum(x[0] == y[0] for x, y in pairs),
            sum(x[1] == y[1] for x, y in pairs),
            len(pairs))


def direct_kept(packet, cuts, lag):
    joint = prior = current = total = 0
    for a, (lo, hi) in zip(packet[:SPLIT], cuts[:SPLIT]):
        for b, (start, stop) in zip(packet[SPLIT:], cuts[SPLIT:]):
            for t in range(lag, len(a)):
                for u in range(lag + (t - lag) % MODULUS, len(b), MODULUS):
                    if lo + lag <= t < hi and start + lag <= u < stop and t - lo == u - start:
                        continue
                    a_match = a[t - lag] == b[u - lag]
                    b_match = a[t] == b[u]
                    joint += a_match and b_match
                    prior += a_match
                    current += b_match
                    total += 1
    return joint, prior, current, total


def calculate(packet, cuts, literal=False):
    base, _ = audited_menu(packet, MODULUS)
    kept = {}
    removed = {}
    for lag in LAGS:
        rem = removed_counts(packet, cuts, lag)
        assert rem == replay_removed(packet, cuts, lag)
        out = tuple(a - b for a, b in zip(base[lag], rem))
        if literal:
            assert out == direct_kept(packet, cuts, lag)
        kept[lag] = out
        removed[lag] = rem
    return kept, removed, {lag: excess(counts) for lag, counts in kept.items()}


def protocol_sha():
    txt = NOTE.read_text().split("### Follow-up H — Exclude only the registered pair\n", 1)[1]
    return sha(txt.split("\n## Results\n", 1)[0].split("\n### Follow-up", 1)[0].encode())


def write(path, result, start, clock, source):
    receipt = {"start_utc": start, "end_utc": utc(),
               "elapsed_seconds": time.perf_counter() - clock,
               "source_sha256": sha(source), "protocol_sha256": protocol_sha(),
               "script_sha256": sha(Path(__file__).read_bytes()),
               "copy_generator_sha256": sha(Path(__file__).with_name("copy_stress.py").read_bytes()),
               **result}
    path.write_text(json.dumps(receipt, separators=(",", ":")) + "\n")


def reference():
    start = utc()
    clock = time.perf_counter()
    source = SOURCE.read_bytes()
    poems = read_runes(source)
    cells = {}
    for width in WIDTHS:
        for period in PERIODS:
            namespace = f"W062-pair-mask-reference-width-{width}"
            maxima = []
            missing = []
            digester = hashlib.sha256()
            for number in range(1, REFERENCE_COUNT + 1):
                ciphertext, _, caps = make_group(poems, period, width, number, namespace)
                if any(len(ciphertext[arm]) != BODY_COUNT for arm in ("aligned", "shifted")):
                    missing.append({"number": number, "issues": caps})
                    continue
                try:
                    scores = [
                        calculate(ciphertext[arm], copy_sites(width, arm == "shifted"))[2]
                        for arm in ("aligned", "shifted")
                    ]
                except Unavailable as issue:
                    missing.append({"number": number, "issues": str(issue)})
                    continue
                for arm in ("aligned", "shifted"):
                    digester.update(b"".join(ciphertext[arm]))
                maxima.append(str(max(value for menu in scores for value in menu.values())))
            cell = cell_name(period, width)
            cells[cell] = {"maxima": maxima, "missing": missing,
                           "phase_stream_sha256": digester.hexdigest()}
            print("pair-mask reference", cell, len(maxima), flush=True)
    write(REF, {"reference_per_cell": REFERENCE_COUNT, "cells": cells}, start, clock, source)


def evaluate():
    start = utc()
    clock = time.perf_counter()
    source = SOURCE.read_bytes()
    poems = read_runes(source)
    ref_bytes = REF.read_bytes()
    ref = json.loads(ref_bytes)
    assert ref["protocol_sha256"] == protocol_sha() and ref["source_sha256"] == sha(source)
    assert ref["script_sha256"] == sha(Path(__file__).read_bytes())
    assert ref["copy_generator_sha256"] == sha(Path(__file__).with_name("copy_stress.py").read_bytes())
    cells = {}
    for width in WIDTHS:
        pools = [list(map(Fraction, ref["cells"][cell_name(period, width)]["maxima"]))
                 for period in PERIODS]
        for period in PERIODS:
            namespace = f"W062-pair-mask-evaluation-width-{width}"
            rows = []
            totals = {arm: {"definite": 0, "possible": 0, "missing": 0} for arm in ARMS}
            for number in range(1, TEST_COUNT + 1):
                ciphertext, _, caps = make_group(poems, period, width, number, namespace)
                row = {"number": number, "issues": caps}
                for arm in ARMS:
                    if len(ciphertext[arm]) != BODY_COUNT:
                        totals[arm]["missing"] += 1
                        totals[arm]["possible"] += 1
                        continue
                    try:
                        counts, removed, menu = calculate(
                            ciphertext[arm], copy_sites(width, arm == "shifted"), literal=number == 1
                        )
                    except Unavailable as issue:
                        row["issues"].append({"arm": arm, "reason": str(issue)})
                        totals[arm]["missing"] += 1
                        totals[arm]["possible"] += 1
                        continue
                    maximum = max(menu.values())
                    top = [lag for lag, value in menu.items() if value == maximum]
                    threshold = menu[period] if arm == "feedback" else maximum
                    bounds = assess(threshold, pools, arm != "feedback" or top == [period])
                    row[arm] = {"counts": counts, "removed": removed, "top": top,
                                "threshold": str(threshold), **bounds}
                    for tag in ("definite", "possible"):
                        totals[arm][tag] += bounds[tag]
                rows.append(row)
            cell = cell_name(period, width)
            cells[cell] = {"outcome": totals, "rows": rows}
            print("pair-mask evaluation", cell, totals, flush=True)
    totals = {
        arm: {bound: sum(cell["outcome"][arm][bound] for cell in cells.values())
              for bound in ("definite", "possible", "missing")}
        for arm in ARMS
    }
    phases = ("aligned", "shifted")
    passed = all(totals[arm]["possible"] <= 5 for arm in phases) and all(
        cell["outcome"]["feedback"]["definite"] >= 9
        and all(cell["outcome"][arm]["possible"] <= 1 for arm in phases)
        for cell in cells.values()
    )
    failed = any(totals[arm]["definite"] > 5 for arm in phases) or any(
        cell["outcome"]["feedback"]["possible"] < 9
        or any(cell["outcome"][arm]["definite"] > 1 for arm in phases)
        for cell in cells.values()
    )
    summary = {"decision": "passed" if passed else ("failed" if failed else "incomplete"),
               "totals": totals}
    write(EVAL, {"reference_sha256": sha(ref_bytes), "test_groups_per_cell": TEST_COUNT,
                 "cells": cells, "qualification": summary}, start, clock, source)
    print(json.dumps(summary), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("reference", "evaluate"))
    args = parser.parse_args()
    {"reference": reference, "evaluate": evaluate}[args.stage]()
