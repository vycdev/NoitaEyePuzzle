"""Test a six-glyph clause with at most one local edit per body."""

import json
import random
from collections import Counter
from itertools import chain, combinations
from time import perf_counter

from scripts.corpus import NAMES
from scripts.work.W069.literal_extent import ROW_CAP, suffix_null
from scripts.work.W069.screen import (
    EARLY,
    NULL_DRAWS,
    PROPOSAL_CAP,
    STARTS,
    WIDTH,
    clock_null,
    contract_digest,
    corpus,
    has_double,
    write_receipt,
)


SIZES = (WIDTH - 1, WIDTH, WIDTH + 1)
CLOCK_SEED = 20261203369
SUFFIX_SEED = 20261203469
CLOCKS = range(1, 22)
PIVOTS = (0, 3)


def windows(body, starts):
    return tuple((start, body[start:start + size]) for start in starts for size in SIZES)


def neighbours(windows_in_one_body, labels):
    candidates = set()
    for _, word in windows_in_one_body:
        if len(word) == WIDTH:
            candidates.add(word)
            for i in range(len(word)):
                candidates.update(word[:i] + glyph + word[i + 1:] for glyph in labels)
        elif len(word) < WIDTH:
            for i in range(len(word) + 1):
                candidates.update(word[:i] + glyph + word[i:] for glyph in labels)
        else:
            candidates.update(word[:i] + word[i + 1:] for i in range(len(word)))
    return {word for word in candidates if not has_double(word)}


def within_one(clause, window):
    if len(clause) == len(window):
        return sum(a != b for a, b in zip(clause, window)) <= 1
    short, long = sorted((clause, window), key=len)
    first = next((i for i, (a, b) in enumerate(zip(short, long)) if a != b), len(short))
    return short[first:] == long[first + 1:]


def scan(later, early, labels):
    candidates = set.intersection(*(neighbours(later[i], labels) for i in PIVOTS))
    witnesses = {}
    for word in candidates:
        positions = tuple(tuple((s, len(w)) for s, w in row if within_one(word, w)) for row in later)
        if (all(positions) and len({s for row in positions for s, _ in row}) >= 2
                and not any(within_one(word, w) for _, w in chain.from_iterable(early))):
            witnesses[word] = positions
    return witnesses, len(candidates)


def advance(cost, right, glyph):
    next_cost = [cost[0] + 1]
    for i, symbol in enumerate(right, 1):
        next_cost.append(min(cost[i] + 1, next_cost[-1] + 1, cost[i - 1] + (symbol != glyph)))
    return next_cost


def distance(left, right):
    cost = list(range(len(right) + 1))
    for glyph in left:
        cost = advance(cost, right, glyph)
    return cost[-1]


def pair_minimum(left, right, stop_at=None):
    best = None
    sites = None
    for start_a, a in left:
        for start_b, b in right:
            value = distance(a, b)
            if best is None or value < best:
                best = value
                sites = ((start_a, len(a)), (start_b, len(b)))
            if value == 0 or (stop_at is not None and value <= stop_at):
                return best, sites
    return best, sites


def prefix_candidates(pivot_windows, labels):
    """Independent exhaustive traversal using prefix edit distance as the prune."""
    out = set()
    for _, pivot in pivot_windows:
        def extend(prefix, cost):
            if len(prefix) == WIDTH:
                if cost[-1] <= 1:
                    out.add(prefix)
                return
            choices = labels if min(cost) == 0 else {pivot[i:i + 1] for i in range(len(pivot))
                                                   if cost[i] <= 1}
            for glyph in choices:
                if prefix[-1:] == glyph:
                    continue
                following = advance(cost, pivot, glyph[0])
                if min(following) <= 1:
                    extend(prefix + glyph, following)

        extend(b"", list(range(len(pivot) + 1)))
    return out


def replay(later, early, labels, obligatory_obstruction=None):
    if obligatory_obstruction is not None:
        return {}, "triangle_inequality"
    for left, right in chain((PIVOTS,), combinations(range(len(later)), 2)):
        best, _ = pair_minimum(later[left], later[right], stop_at=2)
        if best > 2:
            return {}, "triangle_inequality"

    reconstructed = {}
    for word in prefix_candidates(later[0], labels):
        placements = []
        for row in later:
            compatible = tuple((start, len(window)) for start, window in row if distance(word, window) <= 1)
            if not compatible:
                break
            placements.append(compatible)
        if len(placements) != len(later):
            continue
        first = placements[0][0][0]
        if all(start == first for row in placements for start, _ in row):
            continue
        if any(distance(word, window) <= 1 for row in early for _, window in row):
            continue
        reconstructed[word] = tuple(placements)
    return reconstructed, "prefix_distance_search"


def support_certificate(later):
    allowed = set()
    pairs = []
    for i, j in combinations(range(len(later)), 2):
        best, sites = pair_minimum(later[i], later[j])
        if best <= 2:
            allowed.add((i, j))
        pairs.append({"bodies": (NAMES[i], NAMES[j]), "min_distance": best, "sites": sites})
    cliques = [subset for count in range(1, len(later) + 1)
               for subset in combinations(range(len(later)), count)
               if all(pair in allowed for pair in combinations(subset, 2))]
    largest = len(cliques[-1])
    return {"upper_bound": largest, "edges": len(allowed), "pairs": pairs,
            "maximal_support_sets": [[NAMES[i] for i in subset] for subset in cliques
                                      if len(subset) == largest],
            "nonempty_subsets_checked": 2 ** len(later) - 1}


def analyze(bodies, labels, with_certificate=False):
    assert len({body[0] for body in bodies}) == 1
    later = tuple(windows(body, STARTS) for body in bodies)
    early = tuple(windows(body, EARLY) for body in bodies)
    assert all(len(word) in SIZES for row in later for _, word in row)
    result, candidate_count = scan(later, early, labels)
    certificate = support_certificate(later) if with_certificate else None
    obstruction = next((p for p in certificate["pairs"] if p["min_distance"] > 2), None) if certificate else None
    independent, route = replay(later, early, labels, obstruction)
    assert result == independent
    return {"qualifying_count": len(result), "pivot_candidates": candidate_count,
            "witnesses": [{"glyphs": list(word), "placements": result[word]} for word in sorted(result)],
            "independent_route": route, "support_certificate": certificate}


def controls():
    starts = (5, 6, 7, 8, 9, 10, 12, 14, 15)
    clause = bytes((70, 65, 57, 65, 61, 73))
    base = tuple(bytes([66] + [1 + 6 * i + t % 6 for t in range(1, 25)]) for i in range(len(starts)))
    modified = []
    for i in range(len(starts)):
        glyph = bytes((74 + i,))
        if i % 3 == 0:
            p = (1, 2, 3)[i // 3]
            modified.append(clause[:p] + glyph + clause[p + 1:])
        elif i % 3 == 1:
            p = (0, 1, 4)[i // 3]
            modified.append(clause[:p] + clause[p + 1:])
        else:
            p = (1, 3, 5)[i // 3]
            modified.append(clause[:p] + glyph + clause[p:])
    plant = tuple(body[:start] + edit + body[start + len(edit):]
                  for body, start, edit in zip(base, starts, modified))
    packets = {"edited_plant": plant, "omit_one": plant[:-1] + (base[-1],),
               "approximate_early": plant[:-1] + (plant[-1][:1] + clause[:5] + plant[-1][6:],)}
    assert all(not has_double(body) for packet in packets.values() for body in packet)
    assert all(clause not in body for body in plant)
    labels = tuple(bytes((glyph,)) for glyph in range(83))
    seen = {name: analyze(packet, labels) for name, packet in packets.items()}
    exact = next(row for row in seen["edited_plant"]["witnesses"] if row["glyphs"] == list(clause))
    assert all((start, len(edit)) in options for start, edit, options in
               zip(starts, modified, exact["placements"]))
    assert seen["omit_one"]["qualifying_count"] == 0
    assert all(row["glyphs"] != list(clause) for row in seen["approximate_early"]["witnesses"])
    return seen


def null_results(packets, labels, eye_count):
    scores = []
    diagnostics = []
    proposals = []
    for attempts, packet in packets:
        measures = analyze(tuple(bytes(row[1:]) for row in packet), labels)
        scores.append(measures["qualifying_count"])
        diagnostics.append(measures["independent_route"])
        proposals.append(attempts)
    extreme = sum(count >= eye_count for count in scores)
    return {"accepted": len(scores), "scores": scores, "histogram": dict(Counter(scores)),
            "independent_routes": dict(Counter(diagnostics)), "proposals": proposals,
            "at_least_eye": extreme, "inclusive_tail": (1 + extreme) / (1 + NULL_DRAWS)
            if len(scores) == NULL_DRAWS else None}


def main():
    started = perf_counter()
    protocol = contract_digest("Follow-up B fixed before running: one local edit per body")
    control = controls()
    rows, _ = corpus()
    alphabet = sorted(set(chain.from_iterable(rows)))
    labels = tuple(bytes((glyph,)) for glyph in alphabet)
    eye = analyze(tuple(bytes(row[1:]) for row in rows), labels, with_certificate=True)
    clock = clock_null(rows, alphabet, CLOCKS, random.Random(CLOCK_SEED), NULL_DRAWS, PROPOSAL_CAP)
    suffix = suffix_null(rows, random.Random(SUFFIX_SEED), NULL_DRAWS, ROW_CAP)
    null_clock = null_results(clock, labels, eye["qualifying_count"])
    null_suffix = null_results(suffix, labels, eye["qualifying_count"])
    settings = {"width": WIDTH, "window_widths": SIZES, "edit_radius": 1,
                "starts_inclusive": [STARTS.start, STARTS.stop - 1], "early_half_open": [EARLY.start, EARLY.stop],
                "later_windows": len(rows) * len(SIZES) * len(STARTS),
                "early_windows": len(rows) * len(SIZES) * len(EARLY), "pairs": 36,
                "window_pairs_per_body_pair": (len(STARTS) * len(SIZES)) ** 2,
                "clock_seed": CLOCK_SEED, "clock_half_open": [CLOCKS.start, CLOCKS.stop],
                "clock_cap": PROPOSAL_CAP, "suffix_seed": SUFFIX_SEED, "suffix_cap_per_row": ROW_CAP,
                "null_draws_per_arm": NULL_DRAWS}
    receipt = {"contract_sha256": protocol, "eye": eye, "controls": control, "clock_null": null_clock,
               "suffix_null": null_suffix, "settings": settings, "runtime_seconds": perf_counter() - started}
    write_receipt("one_edit.json", receipt)
    print(json.dumps({"eye_count": eye["qualifying_count"], "support_bound": eye["support_certificate"]["upper_bound"],
                      "controls": {name: row["qualifying_count"] for name, row in control.items()},
                      "clock_accepted": null_clock["accepted"], "suffix_accepted": null_suffix["accepted"],
                      "clock_tail": null_clock["inclusive_tail"], "suffix_tail": null_suffix["inclusive_tail"],
                      "seconds": receipt["runtime_seconds"]}))


if __name__ == "__main__":
    main()
