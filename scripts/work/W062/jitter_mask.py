"""Fresh reference and evaluation for a bounded error in copy registration."""

import argparse
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import time

from copy_stress import ARMS, assess, cell_name, copy_sites, make_group
from pair_mask import REF as EXACT_REF
from pair_mask import removed_counts
from phase_lag import (
    BODY_COUNT, LAGS, MODULUS, NOTE, PERIODS, RESULTS, SOURCE, SPLIT,
    Unavailable, audited_menu, excess, read_runes, rng_for, sha, utc,
)
from source_null import REFERENCE_COUNT

WIDTH = 32
CASES = 192
REFERENCE = RESULTS / "JITTER_REFERENCE.json"
EVALUATION = RESULTS / "JITTER_EVALUATION.json"


def registration(period, number, namespace):
    rng = rng_for("registration", period, number, namespace)
    return tuple(rng.randrange(-1, 2) for _ in range(BODY_COUNT))


def shifted_sites(sites, errors):
    return [(lo + delta, hi + delta) if hi > lo else (0, 0)
            for (lo, hi), delta in zip(sites, errors)]


def excluded_pairs(registered, lag):
    for i, (a, a_end) in enumerate(registered[:SPLIT]):
        if a_end <= a:
            continue
        for j, (b, b_end) in enumerate(registered[SPLIT:], SPLIT):
            if b_end <= b:
                continue
            delta = next((d for d in range(-2, 3) if (b - a - d) % MODULUS == 0), None)
            if delta is None:
                continue
            for t in range(a - 1 + lag, a_end + 1):
                u = b + t - a - delta
                if b - 1 + lag <= u < b_end + 1:
                    yield i, j, t, u


def tally(packet, pairs, lag):
    joint = prior = current = 0
    for i, j, t, u in pairs:
        left, right = packet[i], packet[j]
        a = left[t - lag] == right[u - lag]
        b = left[t] == right[u]
        joint += a and b
        prior += a
        current += b
    return joint, prior, current, len(pairs)


def literal_exclusions(packet, registered, lag):
    return [
        (i, j, t, u)
        for i, left in enumerate(packet[:SPLIT])
        for j, right in enumerate(packet[SPLIT:], SPLIT)
        for t in range(lag, len(left))
        for u in range(lag + (t - lag) % MODULUS, len(right), MODULUS)
        if registered[i] != (0, 0) and registered[j] != (0, 0)
        and registered[i][0] - 1 <= t - lag and t <= registered[i][1]
        and registered[j][0] - 1 <= u - lag and u <= registered[j][1]
        and abs((t - registered[i][0]) - (u - registered[j][0])) <= 2
    ]


def scores(packet, arm, errors, literal):
    true = copy_sites(WIDTH, arm == "shifted")
    registered = shifted_sites(true, errors)
    counts, _ = audited_menu(packet, MODULUS)
    output = {"transfer": {}, "tolerance": {}}
    totals = {}
    for lag in LAGS:
        pairs = list(excluded_pairs(registered, lag))
        if literal:
            assert set(pairs) == set(literal_exclusions(packet, registered, lag))
        actual = set(pairs)
        for i, (a, stop_a) in enumerate(true[:SPLIT]):
            for j, (b, stop_b) in enumerate(true[SPLIT:], SPLIT):
                if a % MODULUS == b % MODULUS:
                    assert all((i, j, a + offset, b + offset) in actual
                               for offset in range(lag, min(stop_a - a, stop_b - b)))
        robust = tally(packet, pairs, lag)
        naive = removed_counts(packet, registered, lag)
        totals[lag] = [naive[3], robust[3]]
        for variant, subtract in (("transfer", naive), ("tolerance", robust)):
            output[variant][lag] = excess(tuple(x - y for x, y in zip(counts[lag], subtract)))
    return output, totals


def protocol_sha():
    note = NOTE.read_text().split("### Follow-up K — One-position registration errors\n", 1)[1]
    return sha(note.split("\n## Results\n", 1)[0].split("\n### Follow-up", 1)[0].encode())


def write(path, data, source, start, clock):
    payload = {"start_utc": start, "end_utc": utc(),
               "elapsed_seconds": time.perf_counter() - clock,
               "script_sha256": sha(Path(__file__).read_bytes()), "source_sha256": sha(source),
               "protocol_sha256": protocol_sha(), **data}
    path.write_text(json.dumps(payload, separators=(",", ":")) + "\n")


def reference():
    start = utc()
    clock = time.perf_counter()
    source = SOURCE.read_bytes()
    poems = read_runes(source)
    cells = {}
    namespace = "W062-jitter-reference-width-32"
    for period in PERIODS:
        maxima, incomplete = [], []
        digest = hashlib.sha256()
        for number in range(1, REFERENCE_COUNT + 1):
            glyphs, _, caps = make_group(poems, period, WIDTH, number, namespace)
            if any(len(glyphs[arm]) != BODY_COUNT for arm in ("aligned", "shifted")):
                incomplete.append({"number": number, "issues": caps})
                continue
            error = registration(period, number, namespace)
            try:
                pair = [scores(glyphs[arm], arm, error, literal=False)[0]["tolerance"]
                        for arm in ("aligned", "shifted")]
            except Unavailable as issue:
                incomplete.append({"number": number, "issues": str(issue)})
                continue
            maxima.append(str(max(value for menu in pair for value in menu.values())))
            for arm in ("aligned", "shifted"):
                digest.update(b"".join(glyphs[arm]))
        cells[period] = {"maxima": maxima, "incomplete": incomplete,
                         "cipher_stream_sha256": digest.hexdigest()}
        print("jitter reference", period, len(maxima), flush=True)
    write(REFERENCE, {"reference_per_cell": REFERENCE_COUNT, "cells": cells},
          source, start, clock)


def evaluate():
    start = utc()
    clock = time.perf_counter()
    source = SOURCE.read_bytes()
    poems = read_runes(source)
    raw_ref, raw_exact = REFERENCE.read_bytes(), EXACT_REF.read_bytes()
    ref, exact = json.loads(raw_ref), json.loads(raw_exact)
    assert ref["script_sha256"] == sha(Path(__file__).read_bytes()) and ref["protocol_sha256"] == protocol_sha()
    assert ref["source_sha256"] == exact["source_sha256"] == sha(source)
    pools = {
        "tolerance": [list(map(Fraction, ref["cells"][str(period)]["maxima"])) for period in PERIODS],
        "transfer": [list(map(Fraction, exact["cells"][cell_name(period, WIDTH)]["maxima"]))
                     for period in PERIODS],
    }
    cells = {}
    namespace = "W062-jitter-evaluation-width-32"
    for period in PERIODS:
        totals = {variant: {arm: {"definite": 0, "possible": 0, "missing": 0} for arm in ARMS}
                  for variant in pools}
        rows = []
        for number in range(1, CASES + 1):
            packet, _, caps = make_group(poems, period, WIDTH, number, namespace)
            error = registration(period, number, namespace)
            row = {"number": number, "registration_errors": error, "caps": caps}
            for arm in ARMS:
                try:
                    if len(packet[arm]) != BODY_COUNT:
                        raise Unavailable("Encoder body cap")
                    menus, removed = scores(packet[arm], arm, error, literal=number == 1)
                except Unavailable as issue:
                    for variant in pools:
                        totals[variant][arm]["possible"] += 1
                        totals[variant][arm]["missing"] += 1
                    row[arm] = {"issue": str(issue)}
                    continue
                row[arm] = {"removed_pairs_by_lag": removed}
                for variant, values in menus.items():
                    maximum = max(values.values())
                    winners = [d for d, s in values.items() if s == maximum]
                    threshold = values[period] if arm == "feedback" else maximum
                    bounds = assess(threshold, pools[variant], arm != "feedback" or winners == [period])
                    row[arm][variant] = {"threshold": str(threshold), "top": winners, **bounds}
                    for key in ("definite", "possible"):
                        totals[variant][arm][key] += bounds[key]
            rows.append(row)
        cells[period] = {"totals": totals, "rows": rows}
        print("jitter evaluation", period, totals, flush=True)
    decision = {}
    for variant in pools:
        group = [cell["totals"][variant] for cell in cells.values()]
        passed = all(cell["feedback"]["definite"] >= 144 and cell["aligned"]["possible"] <= 16
                     and cell["shifted"]["possible"] <= 16 for cell in group)
        failed = any(cell["feedback"]["possible"] < 144 or cell["aligned"]["definite"] > 16
                     or cell["shifted"]["definite"] > 16 for cell in group)
        decision[variant] = "passed" if passed else ("failed" if failed else "incomplete")
    write(EVALUATION, {
        "cells": cells, "decision": decision, "reference_sha256": sha(raw_ref),
        "exact_reference_sha256": sha(raw_exact), "cases_per_period": CASES,
    }, source, start, clock)
    print(json.dumps(decision), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("reference", "evaluate"))
    args = parser.parse_args()
    {"reference": reference, "evaluate": evaluate}[args.stage]()
