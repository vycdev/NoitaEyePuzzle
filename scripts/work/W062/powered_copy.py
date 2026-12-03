"""Measure masked lag-test power in fresh wide-copy cohorts."""

from fractions import Fraction
import hashlib
import json
from math import comb
from pathlib import Path
import time

from copy_stress import ARMS, assess, cell_name, copy_sites, make_group
from pair_mask import REF, calculate
from phase_lag import BODY_COUNT, MODULUS, NOTE, PERIODS, RESULTS, SOURCE, Unavailable, read_runes, sha, utc

WIDTH = 32
CASES = 384
ALPHA = Fraction(1, 360)
OUTPUT = RESULTS / "POWERED_COPY.json"


def binomial_cdf(successes, n, probability):
    if successes < 0:
        return Fraction(0)
    if successes >= n:
        return Fraction(1)
    a, b = probability.numerator, probability.denominator
    return Fraction(sum(comb(n, k) * a ** k * (b - a) ** (n - k)
                        for k in range(successes + 1)), b ** n)


def evaluate_rate(outcome, target):
    lower, upper = outcome["definite"], outcome["possible"]
    above_tail = 1 - binomial_cdf(lower - 1, CASES, target)
    below_tail = binomial_cdf(upper, CASES, target)
    result = "above" if above_tail <= ALPHA else ("below" if below_tail <= ALPHA else "unresolved")
    return {"target": str(target), "p_above": float(above_tail), "p_below": float(below_tail),
            "classification": result}


def main():
    start = utc()
    clock = time.perf_counter()
    note = NOTE.read_text().split("### Follow-up J — Larger holdout at width 32\n", 1)[1]
    protocol = note.split("\n## Results\n", 1)[0].split("\n### Follow-up", 1)[0]
    source = SOURCE.read_bytes()
    poems = read_runes(source)
    raw_ref = REF.read_bytes()
    ref = json.loads(raw_ref)
    assert ref["source_sha256"] == sha(source)
    assert ref["script_sha256"] == sha(Path(__file__).with_name("pair_mask.py").read_bytes())
    pools = [list(map(Fraction, ref["cells"][cell_name(period, WIDTH)]["maxima"]))
             for period in PERIODS]
    cells = {}
    namespace = "W062-pair-mask-powered-width-32"
    for period in PERIODS:
        totals = {arm: {"definite": 0, "possible": 0, "missing": 0,
                        "unique_at_planted_lag": 0} for arm in ARMS}
        rows = []
        digest = hashlib.sha256()
        for number in range(1, CASES + 1):
            ciphertext, _, caps = make_group(poems, period, WIDTH, number, namespace)
            row = {"number": number}
            if caps:
                row["caps"] = caps
            for arm in ARMS:
                if len(ciphertext[arm]) != BODY_COUNT:
                    totals[arm]["possible"] += 1
                    totals[arm]["missing"] += 1
                    continue
                try:
                    _, _, values = calculate(
                        ciphertext[arm], copy_sites(WIDTH, arm == "shifted"), literal=number == 1
                    )
                except Unavailable as issue:
                    totals[arm]["possible"] += 1
                    totals[arm]["missing"] += 1
                    row[arm] = {"issue": str(issue)}
                    continue
                digest.update(b"".join(ciphertext[arm]))
                maximum = max(values.values())
                winner = [lag for lag, value in values.items() if value == maximum]
                true_rank = winner == [period]
                threshold = values[period] if arm == "feedback" else maximum
                decision = assess(threshold, pools, arm != "feedback" or true_rank)
                totals[arm]["unique_at_planted_lag"] += true_rank
                for tag in ("definite", "possible"):
                    totals[arm][tag] += decision[tag]
                row[arm] = {"top": winner, "threshold": str(threshold),
                            "tail_exceedances": decision["tail_exceedances"]}
            rows.append(row)
        inference = {
            arm: evaluate_rate(outcome, Fraction(3, 4) if arm == "feedback" else Fraction(1, 12))
            for arm, outcome in totals.items()
        }
        cells[period] = {
            "totals": totals, "inference": inference, "cipher_stream_sha256": digest.hexdigest(),
            "rows": rows,
        }
        print("width32", period, totals, inference, flush=True)
    records = {
        "start_utc": start, "end_utc": utc(),
        "elapsed_seconds": time.perf_counter() - clock,
        "script_sha256": sha(Path(__file__).read_bytes()), "protocol_sha256": sha(protocol.encode()),
        "source_sha256": sha(source), "reference_sha256": sha(raw_ref),
        "trials_per_period": CASES, "width": WIDTH, "modulus": MODULUS,
        "alpha_per_direction": str(ALPHA), "cells": cells,
    }
    OUTPUT.write_text(json.dumps(records, separators=(",", ":")) + "\n")


if __name__ == "__main__":
    main()
