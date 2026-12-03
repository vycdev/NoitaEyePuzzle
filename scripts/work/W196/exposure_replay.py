"""Verify the exposure census and opportunity bound by a distinct route."""

from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations
import json
from math import prod
from random import Random
from time import perf_counter

from replay import ORDER, OUT, ROOT, catalogue, physical_sheet


def atlas_mask():
    masked = {p: set() for p in ORDER}
    for _, bounds in catalogue():
        for panel, start, end in bounds:
            masked[panel].update(range(start, end))
    return masked


def body_events(bodies, mask, mode):
    rare = {}
    adjacency = defaultdict(list)
    triple = defaultdict(list)
    for panel in ORDER:
        inside = mask[panel] if mode == "outside_cores" else set()
        legal = set(range(24, len(bodies[panel]))) - inside
        rare[panel] = Counter(bodies[panel][i] for i in legal)
        for i in sorted(legal & {x - 1 for x in legal} & {x - 2 for x in legal}):
            event = tuple(bodies[panel][i:i + 3])
            adjacency[event[1:]].append((event[0], panel))
            triple[event].append([panel, i])
    return rare, adjacency, triple


def verify_observed(expected, splits):
    bodies, coords, _ = physical_sheet()
    mask = atlas_mask()
    counts = Counter()
    for mode in ("all_suffix", "outside_cores"):
        rare, adjacency, all_triples = body_events(bodies, mask, mode)
        repeats = {event: sites for event, sites in all_triples.items()
                   if len({panel for panel, _ in sites}) >= 2}
        possible = {event: sites for event, sites in repeats.items()
                    if any(m != event[0] for m, _ in adjacency[event[1:]])}
        receipt = expected[mode]
        assert receipt["distinct_triples"] == len(all_triples)
        assert receipt["cross_panel_repeats"] == len(repeats)
        assert receipt["cross_panel_with_other_predecessor"] == len(possible)
        outcomes = {}
        for event, locations in possible.items():
            outcomes[event] = {"triple": list(event), "positions": locations,
                               "eligible_holdouts": [], "cap_holdouts": [], "top_holdouts": []}
            for panel, i in locations:
                assert len(set(vertex for j in range(i, i + 3) for vertex in coords[panel][j])) == 9
        for trial in (x for x in splits if x["mode"] == mode):
            heldout = trial["test"]
            train = [p for p in ORDER if p not in heldout]
            ranked = defaultdict(list)
            for pair, sites in adjacency.items():
                colors = Counter(marker for marker, panel in sites if panel in train)
                if len(colors) < 2:
                    continue
                for marker, count in colors.items():
                    if 2 <= sum(rare[p][marker] for p in train) <= 8:
                        ranked[marker].append((-count, pair))
            for event, info in outcomes.items():
                marker, *vals = event
                pair = tuple(vals)
                supporting = sorted(ranked[marker])
                labels = [p for _, p in supporting]
                found = any(panel in heldout for panel, _ in possible[event])
                if found and pair in labels:
                    info["eligible_holdouts"].append(heldout)
                    if pair in labels[:4]:
                        info["cap_holdouts"].append(heldout)
                    if trial["marker"] == marker and vals in trial["pairs"]:
                        info["top_holdouts"].append(heldout)
            counts["partition_replays"] += 1
        assert [outcomes[key] for key in sorted(outcomes)] == receipt["motifs"]
        counts["feasible_motif_groups"] += len(possible)
    return counts


def uncompressed(length, restriction_start, prior, omit):
    counts = [0] * 82
    counts[prior] = 1
    start = 0
    if prior == -1:
        counts = [1] * 82
        start = 1
    for dst in range(start, length):
        prefix_total = sum(counts)
        values = [prefix_total - existing for existing in counts]
        if omit and dst >= restriction_start:
            values[1] -= counts[0]
        counts = values
    return sum(counts)


def exact():
    intervals = [(12, 2, -1), (74 - 15, 0, 1),
                 (12, 2, -1), (78 - 15, 0, 1),
                 (12, 2, -1), (93 - 15, 0, 1),
                 (12, 2, -1), (77 - 15, 0, 1),
                 (112, 2, -1), (99, 2, -1)]
    return 1 - prod(Fraction(uncompressed(n, i, p, True), uncompressed(n, i, p, False))
                    for n, i, p in intervals)


def repetition_checks(expected):
    matches = Counter()
    for count in range(4):
        for matching in combinations(range(3), count):
            planned = prod(ways - 1 for i, ways in enumerate((5, 4, 5)) if i not in matching)
            matches[count] += 100 * planned
    assert sorted(matches.items()) == [tuple(rec) for rec in expected["schedule_counts"]]
    source = json.loads((OUT / "sparse.json").read_text())["bulk"]["path"]
    coincident = Counter()
    with (ROOT / source).open() as records:
        for line in records:
            record = json.loads(line)
            if record["law"] == "dense":
                marker = record["marker"]
                truth = record["arms"]["collision"]
                filler = record["arms"]["ordinary"]
                shared = sum(
                    [i for i in range(len(truth["bodies"][p])) if truth["bodies"][p][i] == marker]
                    == [i for i in range(len(filler["bodies"][p])) if filler["bodies"][p][i] == marker]
                    for p in ORDER[6:]
                )
                coincident[shared] += 1
                if shared == 3:
                    assert all(truth["bodies"][p] == filler["bodies"][p] for p in ORDER[6:])
    assert sorted(coincident.items()) == [tuple(rec) for rec in expected["dense_same_gaps"]]
    assert coincident[3] == expected["identical_dense_packets"]
    return sum(matches.values())


def main():
    begun = perf_counter()
    expected = json.loads((OUT / "exposure.json").read_text())
    split_receipt = json.loads((OUT / "splits.json").read_text())
    counts = verify_observed(expected["observed"], split_receipt["observed"])
    p = exact()
    assert p == Fraction(*expected["opportunity_bound"]["ratio"])
    hits, trials = expected["monte_carlo"]
    assert trials == 4096 and abs(Fraction(hits, trials) - p) <= Fraction(1, 40)
    counts["gap_schedules"] = repetition_checks(expected["gap_schedules"])
    (OUT / "exposure_replay.json").write_text(json.dumps(counts, sort_keys=True) + "\n")
    print(json.dumps({**counts, "exact_probability": float(p), "seconds": perf_counter() - begun}))


if __name__ == "__main__":
    main()
