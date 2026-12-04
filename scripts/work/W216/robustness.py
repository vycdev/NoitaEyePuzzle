"""W216 follow-up C: bounded ciphertext repairs and single-letter omissions."""

from collections import Counter, defaultdict
from itertools import combinations, product
from random import Random
from time import perf_counter
from typing import NamedTuple

from advances import collapse
from replay import HOLDOUT, LENGTHS, NAMES, RANKS, core_positions, equality_kernel
from screen import (
    MENU, ORDERS, OUT, PAIRS, assignment, bind, fill_body,
    read_csv, shuffle_bodies, without_frame, write_json,
)


class Case(NamedTuple):
    gaps: tuple
    points: tuple
    offsets: tuple
    letters: tuple
    repeats: tuple
    same_pairs: tuple


def make_case(gaps, points):
    offsets, letters = zip(*points)
    repeats = tuple(tuple(i for i, current in enumerate(letters) if current == letter)
                    for letter, count in sorted(Counter(letters).items()) if count > 1)
    pairs = tuple((offsets[i], offsets[j], pow(offsets[j] - offsets[i], -1, 83))
                  for group in repeats for i, j in combinations(group, 2))
    return Case(gaps, points, offsets, letters, repeats, pairs)


BASE = {order: tuple(make_case((g1, g2, trailing), points)
                     for step, g1, g2, trailing, points, _ in menu if step == 0)
        for order, menu in MENU.items()}
assert all(sum(len(group) // 2 for group in case.repeats) >= 4
           for cases in BASE.values() for case in cases)


def rank_conflicts(letters, ranks):
    edges = [0] * len(letters)
    for i, (letter, rank) in enumerate(zip(letters, ranks)):
        for j in range(i):
            if (letter == letters[j]) != (rank == ranks[j]):
                edges[i] |= 1 << j
                edges[j] |= 1 << i
    return tuple(edges)


def find_cover(edges, active, budget):
    highest = (-1, 0)
    for i, incident in enumerate(edges):
        if active & (1 << i):
            neighbor_mask = active & incident
            if neighbor_mask:
                degree = bin(neighbor_mask).count("1")
                if degree > highest[0]:
                    highest = (degree, i)
    degree, left = highest
    if degree == -1:
        return ()
    if budget == 0:
        return None
    neighbors = active & edges[left]
    right = (neighbors & -neighbors).bit_length() - 1
    for option in (left, right):
        rest = find_cover(edges, active ^ (1 << option), budget - 1)
        if rest is not None:
            return tuple(sorted((option, *rest)))
    return None


def bounded_repairs(tail, case):
    slopes = {(tail[j] - tail[i]) * reciprocal % 83 for i, j, reciprocal in case.same_pairs}
    for slope in sorted(slopes):
        ranks = tuple((tail[i] - slope * i) % 83 for i in case.offsets)
        repeat_lower = sum(len(group) - max(Counter(ranks[j] for j in group).values())
                           for group in case.repeats)
        if repeat_lower > 3:
            continue
        conflicts = rank_conflicts(case.letters, ranks)
        for budget in range(repeat_lower, 4):
            answer = find_cover(conflicts, (1 << len(case.letters)) - 1, budget)
            if answer is not None:
                yield slope, answer
                break


def subset_oracle(letters, ranks):
    for budget in range(4):
        for removed in combinations(range(len(letters)), budget):
            retained = [i for i in range(len(letters)) if i not in removed]
            if equality_kernel(tuple(letters[i] for i in retained), tuple(ranks[i] for i in retained)):
                return removed
    return None


def oracle_for_case(tail, case, slope):
    return subset_oracle(case.letters, [(tail[i] - slope * i) % 83 for i in case.offsets])


def check_answer(tail, case, slope, answer):
    control = oracle_for_case(tail, case, slope)
    assert control is not None and len(answer) == len(control)
    to_replay = tuple(point for i, point in enumerate(case.points) if i not in answer)
    chart = bind(tail, to_replay, slope)
    inverse = {rank: letter for letter, rank in chart.items()}
    for i, letter in to_replay:
        rank = (tail[i] - slope * i) % 83
        assert inverse[rank] == letter and tail[i] == (chart[letter] + slope * i) % 83


def repair_score(bodies, audit=False):
    minima = {}
    points = {}
    for order, cases in BASE.items():
        minima[order] = {}
        points[order] = []
        for name, body in bodies.items():
            tail = body[-40:]
            depths = Counter()
            for case in cases:
                rows = list(bounded_repairs(tail, case))
                depths.update(len(answer) for _, answer in rows)
                if audit and case.gaps == (0, 0, 0):
                    # Enumerate every slope and independently certify each candidate.
                    reference = {}
                    for slope in range(83):
                        ranks = tuple((tail[i] - slope * i) % 83 for i in case.offsets)
                        # Quickly reject when separate within-letter groups already need four deletions.
                        lower = sum(min(sum(ranks[j] != ranks[i] for j in group) for i in group)
                                    for group in case.repeats)
                        if lower <= 3:
                            removed = subset_oracle(case.letters, ranks)
                            if removed is not None:
                                reference[slope] = len(removed)
                    assert dict((slope, len(answer)) for slope, answer in rows) == reference
                if audit:
                    for slope, answer in rows:
                        check_answer(tail, case, slope, answer)
                        points[order].append([name, case.gaps, slope, answer])
            minima[order][name] = dict(depths)
    aggregate = Counter()
    for panels in minima.values():
        for histogram in panels.values():
            aggregate.update(histogram)
    best = min(aggregate, default=4)
    return (4 - best, aggregate[best]), minima, points


def toy_and_damage_checks():
    rng = Random(2161211)
    for _ in range(256):
        length = rng.randrange(3, 10)
        letters = rng.choices("ABCD", k=length)
        ranks = rng.choices(range(6), k=length)
        conflicts = rank_conflicts(letters, ranks)
        candidates = [find_cover(conflicts, (1 << length) - 1, budget) for budget in range(4)]
        exact = subset_oracle(letters, ranks)
        minimum = next((answer for answer in candidates if answer is not None), None)
        assert (minimum is None) == (exact is None)
        assert minimum is None or len(minimum) == len(exact)
    for index in range(24):
        order = tuple(ORDERS)[index % 2]
        case = BASE[order][(index * 31) % len(BASE[order])]
        slope = (index * 5 + 2) % 83
        letters = sorted(set(case.letters))
        chart = dict(zip(letters, rng.sample(RANKS, 20)))
        tail = [rng.randrange(83) for _ in range(40)]
        for offset, letter in case.points:
            tail[offset] = (chart[letter] + slope * offset) % 83
        damage = index // 2 % 4
        fresh_ranks = iter(rng.sample([rank for rank in RANKS if rank not in chart.values()], damage))
        altered = []
        for group in case.repeats[:damage]:
            i = group[0]
            offset, _ = case.points[i]
            tail[offset] = (next(fresh_ranks) + slope * offset) % 83
            altered.append(i)
        proposals = dict(bounded_repairs(tail, case))
        assert len(proposals[slope]) == damage
        assert len(oracle_for_case(tail, case, slope)) == damage
        assert bind(tail, tuple(point for i, point in enumerate(case.points) if i not in altered), slope) == chart


def variants(clauses):
    variants_seen = set()
    for k, clause in enumerate(clauses):
        for i in range(len(clause)):
            shortened = clauses[:k] + (clause[:i] + clause[i + 1:],) + clauses[k + 1:]
            if shortened not in variants_seen:
                variants_seen.add(shortened)
                yield shortened


def make_omissions():
    menus = {}
    for order, clauses in ORDERS.items():
        cases_by_variant = {}
        for variant in variants(clauses):
            shape = []
            for gaps in product(range(13), range(13), (0, 4, 8)):
                points = assignment(variant, *gaps)
                if points:
                    shape.append(make_case(gaps, points))
            assert len(shape) == 407
            cases_by_variant[variant] = tuple(shape)
        assert len(cases_by_variant) == 19
        menus[order] = cases_by_variant
    return menus


OMISSIONS = make_omissions()


def omission_hits(tail, case):
    i, j, inverse = case.same_pairs[0]
    slope = (tail[j] - tail[i]) * inverse % 83
    for i, j, inverse in case.same_pairs[1:]:
        if (tail[j] - tail[i]) % 83 != slope * (j - i) % 83:
            return ()
    chart = bind(tail, case.points, slope)
    return (slope, chart) if chart is not None else ()


def omission_oracle(tail, case):
    i, j, _ = case.same_pairs[-1]
    viable = []
    for slope in RANKS:
        if (tail[j] - slope * j) % 83 != (tail[i] - slope * i) % 83:
            continue
        corrected = tuple((tail[k] - slope * k) % 83 for k in case.offsets)
        if equality_kernel(case.letters, corrected):
            viable.append((slope, dict(zip(case.letters, corrected))))
    assert len(viable) <= 1
    return viable[0] if viable else ()


def omission_score(bodies, cores, audit=False):
    result = {}
    for order, cases in OMISSIONS.items():
        groups = defaultdict(lambda: defaultdict(list))
        local = []
        for name, body in bodies.items():
            tail = body[-40:]
            origin = len(body) - 40
            for variant, placements in cases.items():
                for case in placements:
                    hit = omission_hits(tail, case)
                    if audit:
                        assert hit == omission_oracle(tail, case)
                    if not hit:
                        continue
                    slope, chart = hit
                    setting = slope, *case.gaps
                    group = (variant, setting, tuple(sorted(chart.items())))
                    outside = sum(origin + i not in cores[name] for i in case.offsets)
                    groups[group][name].append((setting, outside, tail[case.offsets[0]:]))
                    local.append([name, variant, setting, chart, outside])
        result[order] = {"summary": collapse(groups, False), "local": local}
    return result


def omission_plants(cores):
    rng = Random(2161213)
    samples = []
    for index in range(24):
        order = tuple(OMISSIONS)[index % 2]
        original = ORDERS[order]
        clause = index // 2 % 3
        variants_in_clause = [variant for variant in OMISSIONS[order] if variant[clause] != original[clause]]
        variant = variants_in_clause[index // 6 % len(variants_in_clause)]
        gaps = (1 + index // 2, index % 4, 0)
        case = next(case for case in OMISSIONS[order][variant] if case.gaps == gaps)
        slope = 1 + index * 3
        letters = sorted(set(case.letters))
        chart = dict(zip(letters, rng.sample(RANKS, len(letters))))
        enc = {offset: (chart[letter] + slope * offset) % 83 for offset, letter in case.points}
        train = PAIRS[index % len(PAIRS)]
        bodies = {}
        marker = next(i for i in range(case.offsets[0], 40) if i not in enc)
        marker_ranks = iter(rng.sample([r for r in RANKS if r not in (enc.get(marker - 1), enc.get(marker + 1))], 5))
        for name, length in zip(NAMES, LENGTHS):
            prescribed = {0: 66}
            if name in (*train, *HOLDOUT):
                prescribed |= {length - 40 + i: glyph for i, glyph in enc.items()}
                prescribed[length - 40 + marker] = next(marker_ranks)
            bodies[name] = fill_body(rng, length, prescribed)
        found = omission_score(bodies, cores)
        assert found[order]["summary"]["max_credit"] >= 2
        for name in (*train, *HOLDOUT):
            assert omission_oracle(bodies[name][-40:], case) == (slope, chart)
            assert any(n == name and v == variant and s == (slope, *gaps) and c == chart
                       for n, v, s, c, _ in found[order]["local"])
        samples.append({"order": order, "variant": variant, "placement": gaps, "slope": slope,
                        "train": train, "max_credit": found[order]["summary"]["max_credit"]})
    return samples


def error_nulls(bodies, eye):
    rng = Random(2161212)
    raw = Counter()
    for _ in range(99):
        packet, _ = shuffle_bodies(bodies, rng, False)
        maximum, _, _ = repair_score(packet)
        raw[maximum] += 1
    return {"histogram": [[score, n] for score, n in sorted(raw.items())],
            "p_numerator": 1 + sum(n for score, n in raw.items() if score >= eye),
            "p_denominator": 100}


def omit_nulls(bodies, cores, eye):
    rng = Random(2161214)
    scores = Counter()
    local = Counter()
    for _ in range(399):
        packet, _ = shuffle_bodies(bodies, rng, False)
        result = omission_score(packet, cores)
        scores[max(row["summary"]["max_credit"] for row in result.values())] += 1
        local[tuple(len(row["local"]) for row in result.values())] += 1
    return {"scores": dict(scores), "local": [[counts, n] for counts, n in sorted(local.items())],
            "p_numerator": 1 + sum(n for score, n in scores.items() if score >= eye),
            "p_denominator": 400}


def main():
    start = perf_counter()
    toy_and_damage_checks()
    cores = core_positions()
    plants = omission_plants(cores)
    print("C controls completed", flush=True)
    bodies = without_frame(read_csv(False))
    eye, minima, witnesses = repair_score(bodies, audit=True)
    omitted = omission_score(bodies, cores, audit=True)
    omit_eye = max(row["summary"]["max_credit"] for row in omitted.values())
    print(f"C Eye repair score {eye}; omission score {omit_eye}", flush=True)
    begin = perf_counter()
    repairs = error_nulls(bodies, eye)
    repairs["seconds"] = perf_counter() - begin
    print(f"C errors complete in {repairs['seconds']:.2f} s", flush=True)
    begin = perf_counter()
    omissions = omit_nulls(bodies, cores, omit_eye)
    omissions["seconds"] = perf_counter() - begin
    write_json(OUT / "robustness.json", {
        "repair_eye": {"score": eye, "minima": minima, "witnesses": witnesses},
        "omission_eye": omitted, "repair_null": repairs, "omission_null": omissions,
        "error_toys": 256, "error_plants": 24, "omission_plants": plants,
        "seconds": perf_counter() - start,
    })


if __name__ == "__main__":
    main()
