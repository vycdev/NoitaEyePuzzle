"""Exact conditional chart counts at already selected W365 sites."""

import json
import random
from collections import Counter
from fractions import Fraction
from itertools import combinations, permutations
from math import factorial
from time import perf_counter

from replay import equality_matrix, physical_input
from screen import OUT, PANELS, dump, legal_draw, match, no_doubles, planted_packet


def legal_count(domains, targets, fixed, prohibited):
    if (set(fixed) - domains or set(fixed.values()) - targets
            or len(set(fixed.values())) != len(fixed) or set(fixed.items()) & prohibited):
        return 0
    free_domains = domains - set(fixed)
    free_targets = targets - set(fixed.values())
    free_prohibited = sorted(
        (d, t) for d, t in prohibited if d in free_domains and t in free_targets
    )
    count = 0
    for size in range(len(free_prohibited) + 1):
        for chosen in combinations(free_prohibited, size):
            if len({d for d, _ in chosen}) != size or len({t for _, t in chosen}) != size:
                continue
            count += (-1)**size * factorial(len(free_domains) - size)
    return count


def chart_counts(a, b, c, right):
    domains, targets = set(b), set(c)
    forbidden = {(b[0], b[-1]), (b[-1], right)}
    first = dict(zip(a, b))
    fixed = {x: first[x] for x in domains & first.keys()}
    supported = set(fixed.values()) == domains & targets
    possible = legal_count(domains, targets, {}, forbidden)
    stationary = legal_count(domains, targets, fixed, forbidden) if supported else 0
    assert possible > 0
    return stationary, possible, supported


def brute(a, b, c, right):
    names = sorted(set(b))
    possible = stationary = 0
    source_equality = equality_matrix(a + b)
    for targets in permutations(sorted(set(c))):
        chart = dict(zip(names, targets))
        if chart[b[0]] == b[-1] or chart[b[-1]] == right:
            continue
        possible += 1
        trial = tuple(chart[x] for x in b)
        stationary += source_equality == equality_matrix(b + trial)
    return stationary, possible


def tiny_fixtures():
    output = Counter()
    for i in range(96):
        rng = random.Random(36591000 + i)
        d = 3 + i % 6
        universe = range(2 * d + 3)
        base = tuple(range(d)) + ((0,) if i % 4 < 2 else (0, 2, 1))
        labels = rng.sample(universe, d)
        a = tuple(labels[x] for x in base)

        def generate():
            shuffled = rng.sample(universe, len(universe))
            b = tuple(shuffled[x] for x in a)
            c = tuple(shuffled[x] for x in b)
            return b, c

        b, c = legal_draw(generate, lambda pair: no_doubles(a + pair[0] + pair[1]))
        if i % 2:
            chart = legal_draw(
                lambda: rng.sample(universe, d),
                lambda candidate: candidate[base[0]] != b[-1],
            )
            c = tuple(chart[x] for x in base)
        right = rng.choice([x for x in universe if x != c[-1]])
        fast = chart_counts(a, b, c, right)
        assert fast[:2] == brute(a, b, c, right)
        output["fixtures"] += 1
        output["valid_charts"] += fast[1]
        output["stationary_charts"] += fast[0]
    return dict(output)


def collect_site(body, start, width):
    mid, last, end = start + width, start + 2 * width, start + 3 * width
    return body[start:mid], body[mid:last], body[last:end], body[end] if end < len(body) else None


def receipt(site):
    a, b, c, right = site
    pass_count, legal, compatible = chart_counts(a, b, c, right)
    if len(set(c)) <= 8:
        assert (pass_count, legal) == brute(*site)
    held, forward, inverse = match(a, b, c)
    return {
        "held": len(held), "observed_correct": len(held) - len(forward), "support_compatible": compatible,
        "distinct": len(set(c)), "stationary_orders": pass_count, "legal_orders": legal,
        "observed_joint": not (forward or inverse),
    }


def hard_sites(controls):
    rank = sorted(
        controls,
        key=lambda item: (-Fraction(item[0]["stationary_orders"], item[0]["legal_orders"]), item[0]["site"]),
    )
    rows = []
    for i, (row, site) in enumerate(rank[:8]):
        a, b, c, right = site
        d = sorted(set(b))
        targets = sorted(set(c))
        rng = random.Random(36592000 + i)
        positive = 0
        for _ in range(4096):
            def propose():
                chart = dict(zip(d, rng.sample(targets, len(targets))))
                return tuple(chart[x] for x in b)

            trial = legal_draw(propose, lambda tape: tape[0] != b[-1] and tape[-1] != right)
            _, forward, inverse = match(a, b, trial)
            positive += not (forward or inverse)
        p = Fraction(row["stationary_orders"], row["legal_orders"])
        rows.append({
            "site": row["site"], "draws": 4096, "positive": positive,
            "exact_probability": str(p), "expected": float(4096 * p),
        })
    return rows


def main():
    before = perf_counter()
    candidates = json.loads((OUT / "separators.json").read_text())["eye_detail"]["A"]
    bodies, _ = physical_input()
    eye = []
    for panel, body in zip(PANELS, bodies):
        for start, width, gap, _, _, _ in candidates[panel]["eligible"]:
            assert gap == 0
            eye.append({
                "panel": panel, "start": start, "width": width,
                **receipt(collect_site(body, start, width)),
            })
    stationary = []
    negative = []
    for i in range(24):
        positive, negative_packet, sites, _ = planted_packet(i)
        for j, target in enumerate(sites):
            p, start, width = (target[k] for k in ("panel", "start", "width"))
            a = collect_site(positive[p], start, width)
            b = collect_site(negative_packet[p], start, width)
            stationary.append(({"site": [i, j], **receipt(a)}, a))
            negative.append({"site": [i, j], **receipt(b)})
    result = {
        "eye": eye, "positive_sites": [row for row, _ in stationary], "negative_sites": negative,
        "tiny": tiny_fixtures(), "conditional_draws": hard_sites(stationary),
        "seconds": perf_counter() - before,
    }
    dump("conditional_support.json", result)
    print("compatible Eye supports", sum(row["support_compatible"] for row in eye), "/", len(eye))
    print("elapsed seconds", result["seconds"])


if __name__ == "__main__":
    main()
