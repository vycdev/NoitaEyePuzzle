"""W054 full-suffix period screen, exact plants, and matched packet nulls."""

import hashlib
import json
import random
import sys
from collections import Counter
from pathlib import Path
from time import perf_counter

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
from tier1_numeric_isomorphs import pattern_and_order
from work.W007.delayed_parity import INPUT, LENGTHS, ORDER, no_doubles, read_eye_bodies
from work.W019.screen import no_double_shuffle

CUTOFF = 24
SEED = 20261203054
NULL_COUNT = 399
ARMS = {"continuous": range(1, 5), "blockwise": range(3, 25)}
OUT = ROOT / "results/work/W054"


def continuous_conflict(seq, p):
    forward, inverse = {}, {}
    for i, (source, target) in enumerate(zip(seq, seq[p:])):
        prior_source = forward.get(source, i)
        prior_target = inverse.get(target, i)
        if seq[prior_source + p] != target:
            return (prior_source, i), (prior_source + p, i + p)
        if seq[prior_target] != source:
            return (prior_target, i), (prior_target + p, i + p)
        forward.setdefault(source, i)
        inverse.setdefault(target, i)
    return None


def blockwise_conflict(seq, p):
    template = pattern_and_order(seq[:p])[0]
    for start in range(p, len(seq), p):
        fingerprint = pattern_and_order(seq[start:start + p])[0]
        for i, (left, right) in enumerate(zip(template, fingerprint)):
            if left != right:
                previous = next(
                    j for j in range(i)
                    if (template[j] == left) != (fingerprint[j] == right)
                )
                return (previous, i), (start + previous, start + i)
    return None


def first_inequality(left, right):
    """Compare explicit equality pairs, independently of maps or fingerprints."""
    for i in range(len(right)):
        for j in range(i):
            if (left[j] == left[i]) != (right[j] == right[i]):
                return i
    return None


def reference(seq, arm, p):
    if arm == "continuous":
        conflict = first_inequality(seq[:-p], seq[p:])
        if conflict is not None:
            return p + conflict, False
        repeats = sum(label in seq[:i] for i, label in enumerate(seq[:-p]))
        return len(seq), repeats >= 8
    for start in range(p, len(seq), p):
        conflict = first_inequality(seq[:p], seq[start:start + p])
        if conflict is not None:
            return start + conflict, False
    return len(seq), len(seq) // p >= 3 and any(
        label in seq[:i] for i, label in enumerate(seq[:p])
    )


def scan(seq, arm, p):
    if arm == "continuous":
        conflict = continuous_conflict(seq, p)
        sources = seq[:max(0, len(seq) - p)]
        evidence = {"source_repeats": len(sources) - len(set(sources))}
        sufficient = evidence["source_repeats"] >= 8
    else:
        conflict = blockwise_conflict(seq, p)
        first = seq[:p]
        evidence = {"first_block_repeats": len(first) - len(set(first)),
                    "complete_blocks": len(seq) // p, "partial_cells": len(seq) % p}
        sufficient = evidence["first_block_repeats"] > 0 and evidence["complete_blocks"] >= 3

    reach = conflict[1][1] if conflict else len(seq)
    qualifies = conflict is None and sufficient
    assert (reach, qualifies) == reference(seq, arm, p), (arm, p, reach, qualifies)
    if conflict:
        (a, b), (c, d) = conflict
        assert (seq[a] == seq[b]) != (seq[c] == seq[d])
    return {
        "p": p, "valid_prefix_cells": reach, "qualifies": qualifies, **evidence,
        "first_conflicting_body_cell": CUTOFF + reach if conflict else None,
        "witness_body_cell_pairs": [[i + CUTOFF for i in pair] for pair in conflict]
        if conflict else None,
    }


def packet(bodies):
    rows = {name: {arm: [scan(body, arm, p) for p in periods]
                   for arm, periods in ARMS.items()} for name, body in zip(ORDER, bodies)}
    by_period = {p: set() for p in range(1, 25)}
    for name, arms in rows.items():
        for findings in arms.values():
            for row in findings:
                if row["qualifies"]:
                    by_period[row["p"]].add(name)
    shared = {p: [name for name in ORDER if name in names] for p, names in by_period.items()}
    return max(map(len, shared.values())), shared, rows


def plant(length, arm, p, rng):
    if arm == "continuous":
        labels = rng.sample(range(83), 8 * p)
        return [labels[8 * (i % p) + (i // p) % 8] for i in range(length)]
    shape = [0, 1, 0] + list(range(2, p - 1))
    seq = []
    for start in range(0, length, p):
        labels = rng.sample(range(83), p - 1)
        while seq and labels[0] == seq[-1]:
            labels = rng.sample(range(83), p - 1)
        seq.extend(labels[i] for i in shape[:length - start])
    return seq


def controls():
    rng = random.Random(SEED)
    exact, forced = [], []
    for arm, periods in ARMS.items():
        for p in periods:
            bodies = [plant(n - CUTOFF, arm, p, rng) for n in LENGTHS]
            assert all(map(no_doubles, bodies))
            score, _, rows = packet(bodies)
            hits = sum(any(row["p"] == p and row["qualifies"] for row in arms[arm])
                       for arms in rows.values())
            assert score == hits == len(ORDER)
            exact.append({"arm": arm, "p": p, "true_setting_hits": hits, "score": score})

            original = bodies[0]
            changes = {("continuous", 4): [("last_target", len(original) - 1)],
                       ("blockwise", 7): [("second_block", 9), ("partial_tail", 72)]}
            for location, cell in changes.get((arm, p), []):
                broken = original.copy()
                broken[cell] = 124
                assert no_doubles(broken)
                row = scan(broken, arm, p)
                assert not row["qualifies"] and row["valid_prefix_cells"] == cell
                forced.append({"arm": arm, "location": location, **row})

    fixtures = [
        ("forward_conflict", "continuous", 1, [0, 1, 0, 2], 3),
        ("inverse_conflict", "continuous", 1, [0, 1, 2, 1], 3),
        ("seven_source_repeats", "continuous", 1, [0, 1] * 5, 10),
        ("no_first_block_repeat", "blockwise", 3, list(range(9)), 9),
        ("two_complete_blocks", "blockwise", 3, [0, 1, 0, 2, 3, 2, 4, 5], 8),
    ]
    checks = {}
    for name, arm, p, seq, reach in fixtures:
        row = scan(seq, arm, p)
        assert not row["qualifies"] and row["valid_prefix_cells"] == reach
        checks[name] = row
    return {"seed": SEED, "exact_plants": exact, "forced_violations": forced,
            "small_checks": checks}


def eye_and_nulls():
    bodies = tuple(list(body) for body in read_eye_bodies())
    suffixes = [body[CUTOFF:] for body in bodies]
    histograms = [Counter(suffix) for suffix in suffixes]
    eye_score, eye_periods, rows = packet(suffixes)
    rng = random.Random(SEED)
    nulls = []
    for replicate in range(1, NULL_COUNT + 1):
        seed = rng.getrandbits(64)
        shuffled, attempts = no_double_shuffle(bodies, seed)
        suffixes = [body[CUTOFF:] for body in shuffled]
        for body, original, histogram in zip(shuffled, bodies, histograms):
            assert body[:CUTOFF] == original[:CUTOFF] and no_doubles(body)
            assert Counter(body[CUTOFF:]) == histogram
        score, _, _ = packet(suffixes)
        nulls.append({"replicate": replicate, "seed": seed, "score": score, "draws": attempts})

    tail_count = sum(row["score"] >= eye_score for row in nulls)
    tail = (1 + tail_count) / (1 + NULL_COUNT)
    verdict = "NOTHING"
    if eye_score >= 3:
        verdict = "SIGNAL" if tail <= 0.05 else "UNCLEAR"
    return {
        "input": str(INPUT.relative_to(ROOT)), "input_sha256": hashlib.sha256(INPUT.read_bytes()).hexdigest(),
        "body_order": ORDER, "body_lengths": LENGTHS, "suffix_start_body": CUTOFF,
        "suffix_lengths": [n - CUTOFF for n in LENGTHS], "menu": {k: list(v) for k, v in ARMS.items()},
        "eye_score": eye_score, "eye_qualifiers_by_period": eye_periods, "eye_rows": rows,
        "null_seed": SEED, "nulls": nulls, "null_scores": Counter(row["score"] for row in nulls),
        "null_tail_count": tail_count, "inclusive_tail": tail, "verdict": verdict,
    }


def save(filename, result, start):
    result["elapsed_seconds"] = perf_counter() - start
    with (OUT / filename).open("x", encoding="utf-8") as handle:
        json.dump(result, handle, indent=2)
        handle.write("\n")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    started = perf_counter()
    save("controls.json", controls(), started)
    started = perf_counter()
    save("screen.json", eye_and_nulls(), started)
