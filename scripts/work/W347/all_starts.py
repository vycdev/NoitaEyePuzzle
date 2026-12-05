"""Exhaustive forward placements and an exact within-leg-pattern source null."""

import json
import math
import random
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import permutations, product
from time import perf_counter

from screen import (
    LABELS, LENGTHS, OUT, Arm, Placement, Slice, drawn_chart, first_indices,
    independent_pair, interval_disjoint, menu_score, read_eyes, source_arms, verified_pair,
)


def starts(tokens, bodies, replay):
    width = len(tokens)
    code = first_indices(tokens)
    primary, independent = {}, {}
    for panel, (body, oracle_body) in enumerate(zip(bodies, replay)):
        lags = {lag: [a == b for a, b in zip(oracle_body, oracle_body[lag:])]
                for lag in range(1, width)}
        relations = [(i, j - i, tokens[i] == tokens[j])
                     for j in range(width) for i in range(j)]
        for start in range(1, len(body) - width + 1):
            place = Slice(panel, start, start + width)
            glyphs = place.take(bodies)
            if first_indices(glyphs) == code:
                primary[place] = glyphs
            if all(lags[lag][start + i] == same for i, lag, same in relations):
                independent[place] = place.take(replay)
    assert primary == independent
    return primary, independent


def grouping(arm):
    types = tuple(dict.fromkeys(arm.second))
    counts = Counter(arm.second)
    groups = defaultdict(list)
    for token in types:
        groups[len(token), counts[token]].append(token)
    shared = [token for token in types if token in arm.first]
    key_by_token = {token: (len(token), counts[token]) for token in types}
    target = tuple(arm.second.index(token) for token in shared)
    k_by_group = Counter(key_by_token[token] for token in shared)
    denominator = math.prod(math.perm(len(group), k_by_group[key]) for key, group in groups.items())
    return groups, shared, key_by_token, target, denominator


def event_census(arm, left, right, replay_left, replay_right):
    groups, shared, key_by_token, actual, denominator = grouping(arm)
    right_starts = [(slab, {glyph: glyphs.index(glyph) for glyph in set(glyphs)})
                    for slab, glyphs in right.items()]
    buckets = defaultdict(list)
    overlap, eligible = 0, 0
    for a, glyphs in left.items():
        left_glyphs = set(glyphs)
        must_share = tuple(glyphs[arm.first.index(token)] for token in shared)
        for b, indices in right_starts:
            if not interval_disjoint(a, b):
                overlap += 1
                continue
            if len(left_glyphs.intersection(indices)) != len(must_share):
                continue
            if not all(glyph in indices for glyph in must_share):
                continue
            signature = tuple(indices[glyph] for glyph in must_share)
            if any(key_by_token[token] != key_by_token[arm.second[i]] for token, i in zip(shared, signature)):
                continue
            buckets[signature].append((a, b))
            eligible += 1
    assert eligible == sum(map(len, buckets.values()))
    # Reverse route: obtain the B-class assignment by reading its common glyphs into A.
    types = tuple(dict.fromkeys(arm.second))
    representatives = [arm.second.index(token) for token in types]
    seen = set(shared)
    recovered = defaultdict(list)
    observed = []
    for a, glyphs in replay_left.items():
        for b, other in replay_right.items():
            if a.panel == b.panel and max(a.start, b.start) < min(a.stop, b.stop):
                continue
            correspondence = {arm.first[glyphs.index(other[j])]: j for j in representatives if other[j] in glyphs}
            if set(correspondence) == seen:
                signature = tuple(correspondence[token] for token in shared)
                if all(arm.second[i] in groups[key_by_token[token]] for token, i in zip(shared, signature)):
                    recovered[signature].append((a, b))
            if independent_pair(arm, glyphs, other)[1]:
                verdict = verified_pair(arm, (left[a], right[b]), (glyphs, other))
                assert verdict[1] is None
                observed.append((a, b))
    assert buckets == recovered
    assert observed == buckets.get(actual, [])
    assert len(buckets) <= denominator
    assert len(left) * len(right) >= overlap + eligible
    return buckets, observed, denominator, overlap


def disjoint_score(pairs):
    placements = [Placement("", a, b, False) for a, b in pairs]
    if len(placements) < 2:
        return len(placements)
    return menu_score(placements)


def coordinates(pairs):
    return [[a.coordinates(), b.coordinates()] for a, b in pairs]


def small_carrier(arm, rng, mode):
    bodies = [[rng.randrange(6) for _ in range(17)] for _ in range(2)]
    # Two distinct paired starts can be on the same panel or on different panels.
    placements = ((0, 1, 0, 9), (1, 1, 1, 9)) if mode % 2 else ((0, 1, 1, 9), (1, 1, 0, 9))
    shared = drawn_chart(arm.first + arm.second, rng)
    for index, (ap, ast, bp, bst) in enumerate(placements):
        left_chart = shared if mode % 4 != 0 or index == 0 else drawn_chart(arm.first, rng)
        right_chart = shared if mode % 4 in (1, 2) or (mode % 4 == 3 and index == 0) else drawn_chart(arm.second, rng)
        bodies[ap][ast:ast + len(arm.first)] = [left_chart[token] for token in arm.first]
        bodies[bp][bst:bst + len(arm.second)] = [right_chart[token] for token in arm.second]
    return [tuple(body) for body in bodies]


def tiny_checks(rng):
    proof = Counter()
    for i in range(96):
        alphabet = ("A", "B", "C", "AB", "BA")
        pool = alphabet[:3 + i % 3]
        arm = Arm("tiny", tuple(rng.choices(pool, k=rng.randrange(3, 8))),
                  tuple(rng.choices(pool, k=rng.randrange(3, 8))), 1)
        if i % 12 == 0:
            arm = Arm("tiny", tuple(rng.choices(("A", "B"), k=4)),
                      tuple(rng.choices(("C", "AB", "BA"), k=5)), 1)
        bodies = small_carrier(arm, rng, i)
        left, ref_left = starts(arm.first, bodies, bodies)
        right, ref_right = starts(arm.second, bodies, bodies)
        buckets, observed, denominator, _ = event_census(arm, left, right, ref_left, ref_right)
        groups, shared, _, _, _ = grouping(arm)
        brute = {}
        all_swaps = product(*(permutations(group) for group in groups.values()))
        for swaps in all_swaps:
            names = {old: new for group, permutation in zip(groups.values(), swaps)
                     for old, new in zip(group, permutation)}
            fake = Arm("tiny", arm.first, tuple(names[token] for token in arm.second), 1)
            signature = tuple(fake.second.index(token) for token in shared)
            matches = [(a, b) for a in left for b in right
                       if not a.cells() & b.cells() and independent_pair(fake, left[a], right[b])[1]]
            if signature in brute:
                assert brute[signature] == matches
            else:
                brute[signature] = matches
        assert len(brute) == denominator
        assert {k: v for k, v in brute.items() if v} == buckets
        stat_brute = Counter(disjoint_score(v) for v in brute.values())
        proof.update(stat_brute)
        proof["tiny_cases"] += 1
        proof["empty_shared"] += not shared
        proof["local_overlap"] += any(a.panel == b.panel and not interval_disjoint(a, b) for a in left for b in right)
        proof["same_panel_actual"] += any(a.panel == b.panel for a, b in observed)
    assert all(proof[k] for k in (0, 1, 2, "empty_shared", "local_overlap", "same_panel_actual"))
    return dict(proof)


def packet(arm, rng, same_panel, common):
    panel_ids = rng.sample(range(len(LENGTHS)), 4)
    bodies = [[66] + [None] * (length - 1) for length in LENGTHS]
    pairs = []
    for pair_index in range(2):
        a_panel, b_panel = panel_ids[2 * pair_index:2 * pair_index + 2]
        a_stop = LENGTHS[a_panel]
        if same_panel:
            b_panel = a_panel
            a_stop //= 2
        a_pos = rng.randrange(2, a_stop - len(arm.first) + 1)
        b_begin = a_stop if same_panel else 2
        b_pos = rng.randrange(b_begin, LENGTHS[b_panel] - len(arm.second) + 1)
        a = Slice(a_panel, a_pos, a_pos + len(arm.first))
        b = Slice(b_panel, b_pos, b_pos + len(arm.second))
        shared = drawn_chart(arm.first + arm.second, rng)
        second = shared if common else drawn_chart(arm.second, rng)
        bodies[a.panel][a.start:a.stop] = [shared[token] for token in arm.first]
        bodies[b.panel][b.start:b.stop] = [second[token] for token in arm.second]
        pairs.append((a, b))
    for body in bodies:
        for i in range(1, len(body)):
            if body[i] is None:
                neighbor = body[i + 1] if i + 1 < len(body) else None
                body[i] = rng.choice([glyph for glyph in LABELS if glyph not in (body[i - 1], neighbor)])
            assert body[i] != body[i - 1]
    return [tuple(body) for body in bodies], pairs


def full_controls(arms, rng):
    results = {}
    for arm in arms:
        rows = []
        for i, common in product(range(8), (True, False)):
            bodies, planted = packet(arm, rng, bool(i % 2), common)
            left, ref_left = starts(arm.first, bodies, bodies)
            right, ref_right = starts(arm.second, bodies, bodies)
            buckets, found, _, _ = event_census(arm, left, right, ref_left, ref_right)
            matched = [pair for pair in planted if pair in found]
            for a, b in planted:
                replay = (a.take(bodies), b.take(bodies))
                assert ((a, b) in matched) == verified_pair(arm, replay, replay)[2]
            if common:
                assert len(matched) == 2 and disjoint_score(matched) == 2
            rows.append({"shared_chart": common, "same_panel_legs": bool(i % 2),
                         "planted": coordinates(planted), "matched": coordinates(matched),
                         "complete_placement_hits": len(found), "null_hit_signatures": len(buckets)})
        assert sum(len(row["matched"]) == 2 for row in rows if not row["shared_chart"]) <= 2
        results[arm.name] = rows
    return results


def show_probability(value):
    return [value.numerator, value.denominator, float(value)]


def main(start_utc):
    start = perf_counter()
    rng = random.Random("W347:all-starts:v1")
    tiny = tiny_checks(rng)
    arms = source_arms()
    controls = full_controls(arms[:2], rng)
    eye, replay = read_eyes()
    results = {}
    for arm in arms:
        left, replay_left = starts(arm.first, eye, replay)
        right, replay_right = starts(arm.second, eye, replay)
        n, m = len(arm.first), len(arm.second)
        counts = {name: [sum(s.panel == i for s in left), sum(s.panel == i for s in right)]
                  for i, name in enumerate(("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5"))}
        local = [sum(length - n for length in LENGTHS), sum(length - m for length in LENGTHS)]
        results[arm.name] = {"local_matches": [len(left), len(right)], "local_menu": local, "by_panel": counts}
        if arm.name.startswith("short"):
            continue
        buckets, observed, denominator, overlap = event_census(arm, left, right, replay_left, replay_right)
        null_scores = Counter(disjoint_score(hits) for hits in buckets.values())
        hits = len(buckets)
        angle = disjoint_score(observed)
        assert 0 not in null_scores
        results[arm.name].update({"nonoverlapping_locally_compatible_pairs": len(left) * len(right) - overlap,
                                  "ordered_nonoverlapping_pairs": sum(
                                      (length_a - n) * (length_b - m) if i != j else
                                      max(0, length_a - n - m + 1) * max(0, length_a - n - m)
                                      for i, length_a in enumerate(LENGTHS) for j, length_b in enumerate(LENGTHS)),
                                  "eye_score": angle, "eye_hits": coordinates(observed),
                                  "null_signatures": denominator, "null_event_counts": [denominator - hits,
                                                                                       null_scores[1], null_scores[2]],
                                  "max_null_placements": max(map(len, buckets.values()), default=0),
                                  "null_at_least_one": show_probability(Fraction(hits, denominator)),
                                  "null_two_disjoint": show_probability(Fraction(null_scores[2], denominator))})
    full = [results[arm.name] for arm in arms[:2]]
    statistic = max(row["eye_score"] for row in full)
    tail = [1 - math.prod(Fraction(sum(row["null_event_counts"][:threshold]), row["null_signatures"])
                          for row in full) for threshold in (0, 1, 2)]
    result = {"started_utc": start_utc, "wall_seconds": perf_counter() - start, "tiny": tiny,
              "plants": controls, "eye": results, "full_menu_score": statistic,
              "conditional_tail_by_threshold": [show_probability(prob) for prob in tail],
              "inclusive_conditional_eye_tail": show_probability(tail[statistic])}
    OUT.joinpath("all_starts.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: result[key] for key in ("eye", "conditional_tail_by_threshold", "wall_seconds")}))


if __name__ == "__main__":
    main(sys.argv[1])
