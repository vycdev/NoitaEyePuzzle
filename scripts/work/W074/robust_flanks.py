#!/usr/bin/env python3
"""Recheck the eight-cell flank lead with exact phase and equality-pattern controls."""

import json
import random
import time
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import product
from math import prod

from flanks import SHUFFLE_LIMIT, chart, flank_cost, free_runs, geometry, set_flank_status
from replay import BODY_ORDER, OUT, read_atlas_columns, read_json_sequences, write_json
from screen import has_double


EXACT_CAP = 1_000_000
SHAPE_TRIALS = 2047
SHAPE_SEED = 74062026


def partition(scopes):
    remaining = set().union(*scopes)
    parts = []
    while remaining:
        component = {min(remaining)}
        previous = set()
        while component != previous:
            previous = component.copy()
            for scope in scopes:
                if scope & component:
                    component.update(scope)
        remaining.difference_update(component)
        parts.append(tuple(sorted(component)))
    return parts


def convolution(histograms):
    combined = Counter({0: 1})
    for histogram in histograms:
        next_histogram = Counter()
        for already, left in combined.items():
            for incoming, right in histogram.items():
                next_histogram[already + incoming] += left * right
        combined = next_histogram
    return combined


def check_factorization():
    supports = [range(2), range(3), range(2)]
    factors = [
        ({0, 1}, lambda a: a[0] == a[1] % 2),
        ({1}, lambda a: a[1] > 0),
        ({2}, lambda a: a[2] == 0),
    ]
    direct = Counter(sum(fn(values) for _, fn in factors) for values in product(*supports))
    scopes = [scope for scope, _ in factors]
    parts = partition(scopes)
    assert parts == [(0, 1), (2,)]
    local = []
    for ids in parts:
        included = [fn for scope, fn in factors if scope <= set(ids)]
        counts = Counter()
        for values in product(*(supports[i] for i in ids)):
            packet = dict(zip(ids, values))
            counts[sum(fn(packet) for fn in included)] += 1
        local.append(counts)
    assert convolution(local) == direct
    return direct


def flank_hit(packet, ref):
    source, lo, hi = ref["left"]
    target, start, end = ref["right"]
    left = packet[source][lo:hi]
    right = packet[target][start:end]
    outer = len(left) - 1 if ref["side"] == "left" else 0
    core_left, core_right = ref["left_core"], ref["right_core"]
    cost, forced = flank_cost(left, right, *ref["map"])
    assert outer in forced
    compatible = chart(left + core_left, right + core_right, (outer,)) is not None
    assert compatible == (cost == 1)
    return compatible


def mutable_positions(run):
    return {run["lo"] + cell for _, rotated in run["rotations"]
            for cell, (original, value) in enumerate(zip(run["values"], rotated))
            if original != value}


def factor_scopes(refs, runs):
    touched = [(run["name"], mutable_positions(run)) for run in runs]
    scopes = []
    for ref in refs:
        variables = set()
        for index, (body, positions) in enumerate(touched):
            if any(name == body and not positions.isdisjoint(range(lo, hi))
                   for name, lo, hi in (ref["left"], ref["right"])):
                variables.add(index)
        assert variables
        scopes.append(variables)
    return scopes


def exact_tail(bodies, refs, runs, observed):
    scopes = factor_scopes(refs, runs)
    components = partition(scopes)
    all_refs = []
    receipt = []
    histograms = []
    hit_components = []
    for indices in components:
        aligned = [ref for ref, scope in zip(refs, scopes) if scope <= set(indices)]
        all_refs.extend((r["id"], r["side"]) for r in aligned)
        options = [runs[i]["rotations"] for i in indices]
        combinations = prod(map(len, options))
        if combinations > EXACT_CAP:
            raise RuntimeError(f"exact cap for component {indices}: {combinations} assignments")
        counts = Counter()
        for choices in product(*options):
            packet = {body: seq.copy() for body, seq in bodies.items()}
            for index, (_, values) in zip(indices, choices):
                run = runs[index]
                packet[run["name"]][run["lo"]:run["hi"]] = values
            counts[sum(flank_hit(packet, ref) for ref in aligned)] += 1
        assert sum(counts.values()) == combinations
        histograms.append(counts)
        hit_components.append([f'{ref["id"]} {ref["side"]}' for ref in aligned if flank_hit(bodies, ref)])
        receipt.append({
            "runs": [[runs[i]["name"], runs[i]["lo"], runs[i]["hi"]] for i in indices],
            "flanks": [[r["id"], r["side"]] for r in aligned],
            "histogram": counts,
            "assignments": combinations,
        })

    assert sorted(all_refs) == sorted((r["id"], r["side"]) for r in refs)
    combined = convolution(histograms)
    totals = [sum(hist.values()) for hist in histograms]
    denominator = prod(totals)
    assert denominator == sum(combined.values())
    tail = Fraction(sum(n for hits, n in combined.items() if hits >= observed), denominator)
    assert observed == 2  # Independent check below uses the frozen observed score.
    zero = [Fraction(h[0], n) for h, n in zip(histograms, totals)]
    one = [Fraction(h[1], n) for h, n in zip(histograms, totals)]
    complement = prod(zero) + sum(p * prod(zero[:i] + zero[i + 1:]) for i, p in enumerate(one))
    assert tail == 1 - complement
    return {
        "components": receipt,
        "observed_hits_by_component": [group for group in hit_components if group],
        "histogram": combined,
        "offset_vectors": denominator,
        "tail": str(tail),
        "tail_decimal": float(tail),
    }


def shape_key(values):
    first = {}
    return [first.setdefault(value, i) for i, value in enumerate(values)]


def multiplicity_groups(values):
    groups = defaultdict(list)
    for value, count in sorted(Counter(values).items()):
        groups[count].append(value)
    return [labels for _, labels in sorted(groups.items())]


def sample_run(run, groups, rng):
    for tries in range(1, SHUFFLE_LIMIT + 1):
        labels = {}
        for group in groups:
            names = group.copy()
            rng.shuffle(names)
            labels.update(zip(group, names))
        seq = [labels[value] for value in run["values"]]
        if not has_double(run["before"] + seq + run["after"]):
            assert Counter(seq) == Counter(run["values"])
            assert shape_key(seq) == shape_key(run["values"])
            return tries, seq
    raise RuntimeError(f"equality-pattern rejection cap at {run['name']}:{run['lo']}")


def shape_tail(bodies, protected, runs, refs, observed):
    rng = random.Random(SHAPE_SEED)
    groups = [multiplicity_groups(run["values"]) for run in runs]
    hits = Counter()
    attempts = Counter()
    sequence = []
    for _ in range(SHAPE_TRIALS):
        packet = {body: seq.copy() for body, seq in bodies.items()}
        for run, grouping in zip(runs, groups):
            tries, sample = sample_run(run, grouping, rng)
            attempts[tries] += 1
            packet[run["name"]][run["lo"]:run["hi"]] = sample
        for name in BODY_ORDER:
            assert not has_double(packet[name])
            assert all(packet[name][i] == bodies[name][i] for i in protected[name])
        total = sum(flank_hit(packet, ref) for ref in refs)
        hits[total] += 1
        sequence.append(total)
    exceed = sum(n for total, n in hits.items() if total >= observed)
    return {
        "seed": SHAPE_SEED,
        "draws": SHAPE_TRIALS,
        "hits_per_draw": sequence,
        "histogram": hits,
        "exceedances": exceed,
        "tail": str(Fraction(exceed + 1, SHAPE_TRIALS + 1)),
        "attempts": attempts,
    }


def main():
    started = time.perf_counter()
    controls = check_factorization()
    original = json.loads((OUT / "flanks.json").read_text())
    bodies = {body: seq[1:] for body, seq in read_json_sequences().items()}
    protected, refs = geometry(bodies, read_atlas_columns())
    runs, movable = free_runs(bodies, protected)
    set_flank_status(refs, movable)
    refs = [ref for ref in refs if ref["status"] == "eligible"]
    hits = [ref for ref in refs if flank_hit(bodies, ref)]
    original_hits = [(row["id"], row["side"]) for row in original["observed"]["rows"]
                     if row["cost"] == 1 and row["status"] == "eligible"]
    assert [(ref["id"], ref["side"]) for ref in hits] == original_hits
    assert len(refs) == original["dispositions"]["eligible"]
    exact = exact_tail(bodies, refs, runs, len(hits))
    shape = shape_tail(bodies, protected, runs, refs, len(hits))
    pair_count = len({(ref["left"][0], ref["right"][0]) for ref in hits})
    survives = pair_count >= 2 and max(Fraction(exact["tail"]), Fraction(shape["tail"])) <= Fraction(1, 20)
    report = {
        "eligible": len(refs),
        "observed_hits": len(hits),
        "observed_body_pairs": pair_count,
        "exact_rotation": exact,
        "shape_preserving": shape,
        "survives_both": survives,
        "factorization_control": controls,
        "wall_seconds": round(time.perf_counter() - started, 6),
    }
    write_json("robust_flanks.json", report)
    print(json.dumps({key: value for key, value in report.items()
                      if key not in ("exact_rotation", "shape_preserving")}))
    print(json.dumps({"exact_tail": exact["tail"], "exact_decimal": exact["tail_decimal"],
                      "shape_tail": shape["tail"], "shape_exceedances": shape["exceedances"],
                      "shape_histogram": shape["histogram"]}))


if __name__ == "__main__":
    main()
