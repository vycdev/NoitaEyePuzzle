"""Reconcile final summaries with the per-case decision journals."""

import itertools
import json
import math
import time
from collections import Counter
from fractions import Fraction

import replay


Z = 1.959963984540054


def rows(filename):
    with (replay.RAW / filename).open() as stream:
        return [json.loads(line) for line in stream]


def interval(count, n):
    if not n:
        return [None, None]
    rate = count / n
    scale = 1 + Z * Z / n
    center = (rate + Z * Z / (2 * n)) / scale
    half_width = Z * math.sqrt(rate * (1 - rate) / n + Z * Z / (4 * n * n)) / scale
    return [max(0, center - half_width), min(1, center + half_width)]


def validate_interval(stat, count, n, field):
    assert stat[field] == count
    expected = interval(count, n)
    if n:
        assert all(abs(a - b) < 1e-12 for a, b in zip(stat["wilson95"], expected))
    else:
        assert stat["wilson95"] == expected


def verify_memory():
    cases = rows("memory_journal.jsonl")
    receipt = replay.load_json(replay.OUT / "memory.json")
    assert all(0 <= j["held"]["edges"] <= j["all"]["edges"] for j in cases)
    assert all(j["held"]["occurrences"] <= j["all"]["occurrences"] for j in cases)
    paired = Counter((j["qi"], j["case"], j["held"]["edges"], j["all"]["edges"],
                      j["held"]["occurrences"], j["all"]["occurrences"]) for j in cases)
    assert set(paired.values()) == {3}
    for (qi, q), (ri, rho) in itertools.product(enumerate((1 / 81, .2, .65)), enumerate((0, .5, .85))):
        cell = [j for j in cases if (j["qi"], j["ri"]) == (qi, ri)]
        stat = next(c for c in receipt["cells"] if (c["q"], c["rho"]) == (q, rho))
        assert len(cell) == stat["completed"]
        for geometry in ("held", "all"):
            cohort = [j[geometry] for j in cell]
            for entry in cohort:
                den, num = entry["denominator"], entry["tail_count"]
                assert den >= 1
                assert entry["feasible"] == (num is not None)
                exact_pass = num is not None and 0 <= num <= den and 20 * num <= den
                assert entry["qualified"] == exact_pass
            for quantity in ("occurrences", "edges", "feasible"):
                assert sum(j[quantity] for j in cohort) == stat[geometry][quantity]
            validate_interval(stat[geometry], sum(j["qualified"] for j in cohort), len(cohort), "passed")
            control = next(c for c in receipt["cells"] if (c["q"], c["rho"]) == (q, 0))
            adequate = (rho > 0 and len(cohort) == control["completed"] == 1024
                        and stat[geometry]["wilson95"][0] >= .75 and control[geometry]["wilson95"][1] <= .075)
            assert adequate == stat[geometry]["adequate"]
    return len(cases)


def verify_flags(packet, is_control):
    hits, mass = packet["hits"], packet["mass"]
    assert packet["tight_rep"] <= packet["relaxed_rep"]
    assert (mass is not None) == (hits is not None) == packet["relaxed_rep"]
    if mass is not None:
        assert 0 < mass and 0 <= hits <= mass
    accepted = packet["relaxed_rep"] and 20 * hits <= mass and (is_control or packet["accurate"])
    assert packet["relaxed"] == accepted
    assert packet["tight"] == (packet["tight_rep"] and accepted)


def verify_scale():
    cases = rows("scale_journal.jsonl")
    receipt = replay.load_json(replay.OUT / "scale.json")
    for case in cases:
        verify_flags(case["stable"], False)
        verify_flags(case["switched"], True)
        assert case["stable"]["accurate"] == case["switched"]["accurate"]
    for cell in receipt["cells"]:
        pool = [j for j in cases if (j["eta"], j["replicates"]) == (cell["eta"], cell["replicates"])]
        assert sorted(j["case"] for j in pool) == list(range(cell["completed"]))
        for label in ("stable", "switched"):
            for quantity in ("accurate", "tight_rep", "relaxed_rep"):
                assert sum(j[label][quantity] for j in pool) == cell[label][quantity]
            assert sum(j[label]["mass"] is not None for j in pool) == cell[label]["ranks"]
            for rule in ("tight", "relaxed"):
                validate_interval(cell[label][rule], sum(j[label][rule] for j in pool), len(pool), "passes")
        for rule in ("tight", "relaxed"):
            adequate = (len(pool) == 512 and cell["stable"][rule]["wilson95"][0] >= .75
                        and cell["switched"][rule]["wilson95"][1] <= .125)
            assert adequate == cell[rule + "_adequate"]
    assert receipt["capped"] == (len(cases) != 8 * 512)
    return len(cases)


def verify_scale_null():
    cases = rows("scale_null_journal.jsonl")
    receipt = replay.load_json(replay.OUT / "scale_null.json")
    for case in cases:
        verify_flags(case, True)
    for cell in receipt["cells"]:
        pool = [j for j in cases if (j["mix"], j["replicates"]) == (cell["mix"], cell["replicates"])]
        assert sorted(j["case"] for j in pool) == list(range(cell["completed"]))
        for rule in ("tight", "relaxed"):
            validate_interval(cell[rule], sum(j[rule] for j in pool), len(pool), "passed")
            assert cell[rule]["adequate"] == (len(pool) == 512 and cell[rule]["wilson95"][1] <= .075)
    assert receipt["capped"] == (len(cases) != 8 * 512)
    return len(cases)


def verify_learned_memory():
    cases = rows("learn_memory_journal.jsonl")
    receipt = replay.load_json(replay.OUT / "learn_memory.json")
    q_by_geometry = (1 / 81, .2)
    for cell in receipt["cells"]:
        pool = [row for row in cases if q_by_geometry[row["geometry"]] == cell["q"] and row["rho"] == cell["rho"]]
        assert sorted(row["case"] for row in pool) == list(range(cell["completed"]))
        for field in ("nominated", "correct_roles", "transfer", "residual_feasible", "edges"):
            assert cell[field] == sum(row[field] for row in pool)
        for row in pool:
            assert row["correct_roles"] <= row["nominated"]
            num, den = row.get("tail_count"), row.get("denominator")
            assert row["residual_feasible"] == (num is not None)
            assert row["transfer"] == (den is not None)
            if num is not None:
                assert 0 < den and 0 <= num <= den
            assert row["qualified"] == (num is not None and 20 * num <= den)
        passes = sum(row["qualified"] and (cell["rho"] == 0 or row["correct_roles"]) for row in pool)
        validate_interval(cell, passes, len(pool), "passes")
        control = next(row for row in receipt["cells"] if row["q"] == cell["q"] and row["rho"] == 0)
        adequate = (cell["rho"] > 0 and len(pool) == control["completed"] == 384
                    and cell["wilson95"][0] >= .75 and control["wilson95"][1] <= .075)
        assert cell["adequate"] == adequate
    assert receipt["capped"] == (len(cases) != 6 * 384)
    return len(cases)


def carrier_expectations():
    """Calculate focal exposures by a three-state forward recursion."""
    lengths = (98, 102, 117, 101, 136, 123, 118, 119, 113)
    walls = replay.physical_geometry([[0] * n for n in lengths])
    output = []
    for q in (Fraction(1, 81), Fraction(1, 5), Fraction(13, 20)):
        per_body = []
        for size, fixed in zip(lengths, walls):
            marginals = [(1, 0, 0)]
            for _ in range(1, size):
                p, g, s = marginals[-1]
                marginals.append(((1 - q) * p + s, q * p, g))
            edges = sites = Fraction(0)
            barriers = [-1] + sorted(fixed) + [size]
            for left, right in zip(barriers, barriers[1:]):
                active = range(left + 2, right - 1)
                if not active:
                    continue
                p, _, s = marginals[active.start]
                # Discard each path on first entry to a focal site in this run.
                for _ in active[1:]:
                    p, s = (1 - q) * p + s, 0
                expected_count = sum(marginals[j][1] for j in active)
                sites += expected_count
                edges += expected_count - (1 - p - s)
            assert sites >= edges >= 0
            per_body.append((sites, edges))
        output.append({
            "q": str(q), "all_focal_sites": float(sum(sites for sites, _ in per_body)),
            "all_consecutive_pairs": float(sum(pairs for _, pairs in per_body)),
            "held_focal_sites": float(sum(sites for sites, _ in per_body[6:])),
            "held_consecutive_pairs": float(sum(pairs for _, pairs in per_body[6:])),
        })
    return output


def main():
    started = time.monotonic()
    result = {
        "memory_decisions": verify_memory(), "exposure_pair_decisions": verify_scale(),
        "exposure_physical_null_decisions": verify_scale_null(),
        "learned_memory_decisions": verify_learned_memory(),
        "carrier_expectations": carrier_expectations(),
        "seconds": time.monotonic() - started,
    }
    (replay.OUT / "verified_summary.json").write_text(json.dumps(result, indent=2) + "\n")
    print(result)


if __name__ == "__main__":
    main()
