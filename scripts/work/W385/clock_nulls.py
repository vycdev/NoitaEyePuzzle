"""Conditioned placement nulls for the arbitrary-clock bijection."""

from collections import Counter
from itertools import permutations
from random import Random
from time import perf_counter

import alternatives as alt
import replay
import screen

HEAD = 25
DRAWS = 399


def direct_rules(menu, observed):
    rules = []
    for (left, right), _, _ in menu:
        (p, h), (q, c) = left, right
        constraints = [(t, alt.H[t - h] == alt.C[t - c])
                       for t in alt.overlapping((left, right))]
        if any((observed[p][t] == observed[q][t]) != same for t, same in constraints if t < HEAD):
            continue
        suffix = sorted(((t, same) for t, same in constraints if t >= HEAD), key=lambda rule: not rule[1])
        rules.append((p, q, suffix, sum(same for _, same in constraints)))
    return rules


def direct_score(bodies, rules):
    supported = [equalities for p, q, suffix, equalities in rules
                 if all((bodies[p][t] == bodies[q][t]) == same for t, same in suffix)]
    return [len(supported), max(supported, default=0)]


def packed_rules(menu, texts):
    rules = []
    for ((p, h), (q, c)), _, _ in menu:
        a = dict(enumerate(texts[0], h))
        b = dict(enumerate(texts[1], c))
        shared = a.keys() & b.keys()
        domain = sum(1 << t for t in shared)
        same = [t for t in shared if a[t] == b[t]]
        expected = sum(1 << t for t in same)
        rules.append((p, q, domain, expected, len(same)))
    return rules


def packed_score(bodies, rules):
    panels = [p for triple in screen.TRIPLES for p in triple]
    equal = {(p, q): sum(1 << t for t, (g, k) in enumerate(zip(bodies[p], bodies[q])) if g == k)
             for p, q in permutations(panels, 2)}
    survivors = [support for p, q, domain, expected, support in rules
                 if equal[p, q] & domain == expected]
    return [len(survivors), max(survivors, default=0)]


def shuffled_tail(body, rng):
    head, tail = body[:HEAD], list(body[HEAD:])
    for tries in range(1, 10001):
        rng.shuffle(tail)
        copy = head + tuple(tail)
        if all(a != b for a, b in zip(copy, copy[1:])):
            return copy, tries
    raise RuntimeError("10,000 attempts for a histogram-preserving, no-double tail")


def renamed_tail(body, rng):
    fixed = set(body[:HEAD])
    free = sorted(set(range(83)) - fixed)
    renamed = free.copy()
    rng.shuffle(renamed)
    mapper = dict(zip(free, renamed))
    return tuple(mapper.get(glyph, glyph) for glyph in body), 1


def main():
    start = perf_counter()
    observed = {p: tuple(body) for p, body in replay.physical_csv().items()}
    _, texts, _ = replay.sources()
    menu = alt.all_sites()
    direct = direct_rules(menu, observed)
    packed = packed_rules(menu, texts)
    eye = direct_score(observed, direct)
    assert eye == packed_score(observed, packed)
    prefix_tables = {p: tuple(body[:HEAD]) for p, body in observed.items()}
    reports = {}
    for kind, seed, shuffle in (("positions", 3853855, shuffled_tail), ("glyph_names", 3853856, renamed_tail)):
        rng = Random(seed)
        scores = []
        attempts = 0
        max_attempts = 0
        distinct = set()
        for _ in range(DRAWS):
            draw = {}
            for panel, source in observed.items():
                result, tries = shuffle(source, rng)
                draw[panel] = result
                attempts += tries
                max_attempts = max(max_attempts, tries)
                assert len(result) == len(source) and result[:HEAD] == prefix_tables[panel]
                assert all(a != b for a, b in zip(result, result[1:]))
                if kind == "positions":
                    assert Counter(result) == Counter(source)
                else:
                    assert replay.relative_history(result) == replay.relative_history(source)
                    assert sorted(Counter(result).values()) == sorted(Counter(source).values())
            distinct.add(tuple(draw.values()))
            score = direct_score(draw, direct)
            assert score == packed_score(draw, packed)
            scores.append(score)
        tails = [alt.rounded_tail(eye[i], [score[i] for score in scores]) for i in range(2)]
        reports[kind] = {"seed": seed, "score_histogram": sorted(Counter(map(tuple, scores)).items()), "scores": scores,
                         "unique_packets": len(distinct), "attempts": attempts, "max_panel_attempts": max_attempts,
                         "tails": tails, "adjusted_tails": [min(1.0, 4 * x) for x in tails]}
    result = {"size": len(menu), "head_compatible_sites": len(direct), "eye": eye,
              "controls": reports, "seconds": perf_counter() - start}
    screen.write("clock_nulls.json", result)
    print(result["eye"], result["seconds"])


if __name__ == "__main__":
    main()
