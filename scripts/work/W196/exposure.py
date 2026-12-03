"""Census attainable held-out hits and price the missing training occurrence."""

from collections import Counter, defaultdict
from fractions import Fraction
from itertools import product
import json
from math import prod
from random import Random
from time import perf_counter

from screen import PANELS, ROOT, OUTPUT, read_eyes, write_receipt
from splits import protected_positions


Q = 82
LENGTHS = (74, 78, 93, 77, 112, 99)
MC_DRAWS = 4096
MC_SEED = 196213607


def census(bodies, covered, partitions):
    rare = {}
    triplets = defaultdict(list)
    triple_counts = {}
    ordinary_pairs = {}
    for panel in PANELS:
        body = bodies[panel]
        available = set(range(24, len(body))) - covered[panel]
        rare[panel] = Counter(body[i] for i in available)
        triple_counts[panel] = Counter()
        ordinary_pairs[panel] = Counter()
        for i in sorted(available):
            if i + 1 in available and i + 2 in available:
                marker, a, b = body[i:i + 3]
                triple = marker, a, b
                triplets[triple].append((panel, i))
                triple_counts[panel][triple] += 1
                ordinary_pairs[panel][a, b] += 1
    cross = [(triple, positions) for triple, positions in triplets.items()
             if len({panel for panel, _ in positions}) >= 2]
    with_nonmarker = [(triple, hits) for triple, hits in cross if
                      sum(ordinary_pairs[p][triple[1:]] for p in PANELS) > len(hits)]
    result = []
    for triple, positions in sorted(with_nonmarker):
        marker, a, b = triple
        eligible, cap, first = [], [], []
        for partition in partitions:
            heldout = tuple(partition["test"])
            training = [p for p in PANELS if p not in heldout]
            count = sum(rare[p][marker] for p in training)
            marked_occurrences = sum(triple_counts[p][triple] for p in training)
            total_pair = sum(ordinary_pairs[p][a, b] for p in training)
            if not (2 <= count <= 8 and 0 < marked_occurrences < len(positions) and total_pair > marked_occurrences):
                continue
            eligible.append(heldout)
            scores = []
            contexts = {s[1:] for p in training for s in triple_counts[p] if s[0] == marker}
            for pair in contexts:
                h = sum(triple_counts[p][(marker, *pair)] for p in training)
                total = sum(ordinary_pairs[p][pair] for p in training)
                if 0 < h < total:
                    scores.append((-h, pair))
            if (a, b) in [sequence for _, sequence in sorted(scores)[:4]]:
                cap.append(heldout)
            if partition["marker"] == marker and [a, b] in partition["pairs"]:
                first.append(heldout)
        result.append({
            "triple": triple, "positions": positions, "eligible_holdouts": eligible,
            "cap_holdouts": cap, "top_holdouts": first,
        })
    return {
        "distinct_triples": len(triplets), "cross_panel_repeats": len(cross),
        "cross_panel_with_other_predecessor": len(with_nonmarker), "motifs": result,
    }


def word_count(length, eligible_end, previous=None, forbid=False):
    # A and B have one concrete glyph each. O represents the other 80.
    alphabet = (1, 1, Q - 2)
    state = {previous: 1}
    for i in range(length):
        following = Counter()
        for prev, ways in state.items():
            for new, cardinality in enumerate(alphabet):
                if forbid and i >= eligible_end and (prev, new) == (0, 1):
                    continue
                following[new] += ways * (cardinality - (prev == new))
        state = following
    return sum(state.values())


def opportunity_bound():
    regions = [(12, 2, None)] * 4
    regions.extend((n - 15, 0, 1) for n in LENGTHS[:4])
    regions.extend((n, 2, None) for n in LENGTHS[4:])
    no_pair = prod(word_count(n, t, p, True) for n, t, p in regions)
    all_words = prod(word_count(n, t, p, False) for n, t, p in regions)
    return 1 - Fraction(no_pair, all_words)


def symbol_run(rng, size, last=None):
    symbols = []
    for _ in range(size):
        if last is None:
            last = rng.randrange(Q)
        else:
            choice = rng.randrange(Q - 1)
            last = choice + (choice >= last)
        symbols.append(last)
    return symbols


def simulate():
    rng = Random(MC_SEED)
    successes = 0
    for _ in range(MC_DRAWS):
        visible = []
        for i, size in enumerate(LENGTHS):
            if i < 4:
                body = [*symbol_run(rng, 12), Q, 0, 1, *symbol_run(rng, size - 15, 1)]
            else:
                body = symbol_run(rng, size)
            visible.append(any(body[j - 1] != Q and body[j:j + 2] == [0, 1]
                               for j in range(1, size - 1)))
        successes += any(visible)
    return successes


def schedules():
    locations = tuple(product(range(5), range(4), range(5)))
    raw_counts = Counter(sum(a == b for a, b in zip(left, right))
                         for left in locations for right in locations)
    sparse = json.loads((OUTPUT / "sparse.json").read_text())["bulk"]
    path = ROOT / sparse["path"]
    actual = Counter()
    identical = 0
    with path.open() as stream:
        for line in stream:
            packet = json.loads(line)
            if packet["law"] != "dense":
                continue
            plant, null = (packet["arms"][arm] for arm in ("collision", "ordinary"))
            same = sum(a["edit_index"] == b["edit_index"] for a, b in zip(plant["edits"], null["edits"]))
            actual[same] += 1
            equal = plant["bodies"] == null["bodies"]
            assert equal == (same == 3)
            identical += equal
    return {"schedule_counts": sorted(raw_counts.items()), "dense_same_gaps": sorted(actual.items()),
            "identical_dense_packets": identical}


def main():
    begun = perf_counter()
    bodies, rows = read_eyes()
    split_receipt = json.loads((OUTPUT / "splits.json").read_text())
    captures = {}
    masks = {"all_suffix": {p: set() for p in PANELS}, "outside_cores": protected_positions(rows)}
    for mode, protected in masks.items():
        trials = [r for r in split_receipt["observed"] if r["mode"] == mode]
        captures[mode] = census(bodies, protected, trials)
    bound = opportunity_bound()
    simulation_hits = simulate()
    assert abs(Fraction(simulation_hits, MC_DRAWS) - bound) <= Fraction(1, 40)
    receipt = {
        "observed": captures,
        "opportunity_bound": {"ratio": [bound.numerator, bound.denominator], "probability": float(bound)},
        "monte_carlo": [simulation_hits, MC_DRAWS], "gap_schedules": schedules(),
    }
    write_receipt("exposure.json", receipt)
    small = dict(receipt)
    small["opportunity_bound"] = float(bound)
    print(json.dumps({**small, "seconds": perf_counter() - begun}))


if __name__ == "__main__":
    main()
