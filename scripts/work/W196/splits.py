"""Relearn the same separator menu under all panel partitions and both masks."""

from collections import Counter
from fractions import Fraction
import hashlib
from itertools import combinations
import json
from random import Random
from time import perf_counter

from geometry import permute_free
from pair_menu import transition_draw, transition_sampler
from screen import NULL_DRAWS, PANELS, ROOT, hypergeom_tail, read_eyes, write_receipt


SUBSETS = tuple(combinations(range(9), 3))
MODES = ("all_suffix", "outside_cores")
BULK = ROOT / "generated/work_W196"


def protected_positions(rows):
    protected = {panel: set() for panel in PANELS}
    for _, bounds in rows:
        for panel, start, end in bounds:
            protected[panel].update(range(start, end))
    return protected


def index_panel(sequence, excluded):
    labels = Counter(glyph for pos, glyph in enumerate(sequence[24:], 24) if pos not in excluded)
    triples = [
        (sequence[i], tuple(sequence[i + 1:i + 3]))
        for i in range(24, len(sequence) - 2)
        if not any(j in excluded for j in (i, i + 1, i + 2))
    ]
    return labels, Counter(triples), Counter(pair for _, pair in triples), Counter(m for m, _ in triples)


def pick_marker(labels, triples, bare_pairs, common_pairs):
    shortlist = []
    for marker, pair in common_pairs:
        n = triples[marker, pair]
        if 2 <= labels[marker] <= 8 and 0 < n < bare_pairs[pair]:
            shortlist.append((-n, marker, pair))
    if not shortlist:
        return None, []
    shortlist.sort()
    marker = shortlist[0][1]
    return marker, [pair for _, glyph, pair in shortlist if glyph == marker][:4]


def measure(marker, pairs, test):
    _, triples, bare_pairs, eligible_markers = test
    available = sum(bare_pairs[pair] for pair in pairs)
    hits = sum(triples[marker, pair] for pair in pairs)
    marker_n = eligible_markers[marker]
    other_n = sum(eligible_markers.values()) - marker_n
    other_hits = available - hits
    tail = (Fraction(*hypergeom_tail(hits, marker_n, other_hits, other_n))
            if hits * other_n > other_hits * marker_n else Fraction(1))
    best = min(marker_n, available)
    ceiling = Fraction(*hypergeom_tail(best, marker_n, available - best, other_n))
    return hits, marker_n, other_hits, other_n, tail, ceiling


def merge(profiles):
    all_counts = [Counter(), Counter(), Counter(), Counter()]
    for profile in profiles:
        for target, values in zip(all_counts, profile):
            target.update(values)
    return all_counts


def scan(packet, protected, compact=False):
    options = []
    for mode in MODES:
        indexed = [
            index_panel(packet[panel], protected[panel] if mode == "outside_cores" else set())
            for panel in PANELS
        ]
        all_counts = merge(indexed)
        common_pairs = [pair for pair in all_counts[1] if all_counts[2][pair[1]] >= 2]
        for selected in SUBSETS:
            test = merge(indexed[i] for i in selected)
            train = [total - held for total, held in zip(all_counts, test)]
            marker, pairs = pick_marker(train[0], train[1], train[2], common_pairs)
            h, n, other_h, other_n, tail, best = measure(marker, pairs, test)
            options.append({
                "mode": mode, "test": [PANELS[i] for i in selected], "marker": marker, "pairs": pairs,
                "hold_counts": [h, n, other_h, other_n], "tail": [tail.numerator, tail.denominator],
                "best_case": [best.numerator, best.denominator],
            })
    statistic = min(Fraction(*row["tail"]) for row in options)
    h = hashlib.sha256(json.dumps(options, sort_keys=True, separators=(",", ":")).encode())
    return statistic, h.hexdigest(), None if compact else options


def nulls(bodies, protected, name, actual):
    fixed_core = name == "cores"
    seed = 196213605 if fixed_core else 196213606
    rng = Random(seed)
    attempts = Counter()
    scores = Counter()
    free = {p: sorted(set(range(24, len(bodies[p]))) - protected[p]) for p in PANELS}
    successors = {p: transition_sampler(bodies[p]) for p in PANELS}
    dest = BULK / f"split_{name}_null.jsonl"
    unknown = None
    with dest.open("w") as stream:
        for draw in range(NULL_DRAWS):
            packet = {}
            try:
                for panel in PANELS:
                    if fixed_core:
                        packet[panel], tries = permute_free(bodies[panel], free[panel], rng)
                    else:
                        packet[panel], tries = transition_draw(bodies[panel], successors[panel], rng)
                    attempts[panel] += tries
            except TimeoutError as error:
                unknown = str(error)
                break
            value, signature, _ = scan(packet, protected, compact=True)
            scores[value] += 1
            stream.write(json.dumps({
                "draw": draw, "bodies": packet, "sha256": signature,
                "statistic": [value.numerator, value.denominator],
            }, separators=(",", ":")) + "\n")
    return {
        "histogram": [[score.numerator, score.denominator, n] for score, n in sorted(scores.items())],
        "tail": [1 + sum(n for score, n in scores.items() if score <= actual), 400]
        if unknown is None else None,
        "attempts": attempts, "unknown": unknown,
        "bulk": {"path": str(dest.relative_to(ROOT)), "bytes": dest.stat().st_size,
                 "sha256": hashlib.sha256(dest.read_bytes()).hexdigest()},
    }


def main():
    begun = perf_counter()
    BULK.mkdir(parents=True, exist_ok=True)
    bodies, rows = read_eyes()
    protected = protected_positions(rows)
    actual, signature, details = scan(bodies, protected)
    counts = {}
    for mode in MODES:
        selected = [s for s in details if s["mode"] == mode]
        counts[mode] = {
            "nonempty_menus": sum(bool(s["pairs"]) for s in selected),
            "available_pair_sets": sum(s["hold_counts"][0] + s["hold_counts"][2] > 0 for s in selected),
            "marker_hits": sum(s["hold_counts"][0] > 0 for s in selected),
            "positive_direction": sum(Fraction(*s["tail"]) < 1 for s in selected),
            "attainable_at_point05": sum(Fraction(*s["best_case"]) <= Fraction(1, 20) for s in selected),
            "observed_at_point05": sum(Fraction(*s["tail"]) <= Fraction(1, 20) for s in selected),
        }
    receipt = {
        "menu": len(details), "minimum_tail": [actual.numerator, actual.denominator],
        "actual_sha256": signature, "counts": counts, "observed": details,
        "cores": nulls(bodies, protected, "cores", actual),
        "transition": nulls(bodies, protected, "transition", actual),
    }
    write_receipt("splits.json", receipt)
    print(json.dumps({key: value for key, value in receipt.items() if key not in ("observed", "cores", "transition")}))
    print(json.dumps({mode: receipt[mode]["tail"] for mode in ("cores", "transition")}))
    print(f"{perf_counter() - begun:.3f} seconds")


if __name__ == "__main__":
    main()
