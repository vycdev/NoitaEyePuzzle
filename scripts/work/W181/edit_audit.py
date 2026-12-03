"""Finite distance to three distinct flanks under the unchanged W181 motif."""

import json
import time
from itertools import combinations, product

from audit import REPEAT_PAIRS, kernel, no_double
from run import ROOT, read_ciphertext
from scan import CUT, TRAIN, WIDTH, motif

OUTPUT = ROOT / "results/work/W181/edits.json"
ALPHABET = tuple(range(83))
LIMIT = 8


def suffix_windows(bodies):
    return [
        (name, at, tuple(bodies[name][at:at + WIDTH]))
        for name in TRAIN for at in range(CUT, len(bodies[name]) - WIDTH + 1)
    ]


def allowed_centers(window, alphabet):
    a, t0, i0, v0, i1, b = window
    outer_bound = int(a != b)
    for i in alphabet:
        remaining = 2 - outer_bound - (i != i0) - (i != i1)
        if remaining < 0:
            continue
        for t in (alphabet if remaining else (t0,)):
            if t == i:
                continue
            after_t = remaining - (t != t0)
            for v in (alphabet if after_t else (v0,)):
                if v == t or v == i:
                    continue
                forbidden = {t, i, v}
                outer_cost = 2 - max(
                    0 if a in forbidden else 1 + (a == b),
                    0 if b in forbidden else 1 + (a == b),
                )
                middle_cost = (t != t0) + (i != i0) + (v != v0) + (i != i1)
                if outer_cost + middle_cost <= 2:
                    yield t, i, v, i


def by_repair(window, alphabet):
    broken = [(a, b) for a, b in REPEAT_PAIRS if window[a] != window[b]]
    found = set()
    for repair in product(*[[(a, window[b]), (b, window[a])] for a, b in broken]):
        base = list(window)
        for at, value in repair:
            base[at] = value
        edited = {at for at, _ in repair}
        remaining = 2 - len(repair)
        free = set(range(WIDTH)) - edited
        for count in range(remaining + 1):
            for positions in combinations(sorted(free), count):
                for replacements in product(alphabet, repeat=count):
                    trial = base.copy()
                    for at, value in zip(positions, replacements):
                        trial[at] = value
                    if kernel(trial) == REPEAT_PAIRS:
                        found.add(tuple(trial[1:5]))
    return found


def independent_cheap_middles(window, alphabet):
    # A one- or two-edit repair with an initially broken pair must change
    # one endpoint into the other's current label, unless both are changed.
    # In the latter case its common target could be a third label.
    found = by_repair(window, alphabet)
    broken = [(a, b) for a, b in REPEAT_PAIRS if window[a] != window[b]]
    if len(broken) == 1:
        a, b = broken[0]
        for shared in alphabet:
            candidate = list(window)
            candidate[a] = candidate[b] = shared
            if kernel(candidate) == REPEAT_PAIRS:
                found.add(tuple(candidate[1:5]))
    return found


def compatible(first, second):
    name, at, _ = first
    other, pos, _ = second
    return name != other or abs(at - pos) >= WIDTH


def local_domains(window, middle, alphabet):
    forbidden = set(middle)
    a, b = window[0], window[5]
    center = sum(x != y for x, y in zip(window[1:5], middle))
    groups = {}
    for value in (a,) if a == b else (a, b):
        if value not in forbidden:
            groups.setdefault(center + (value != a) + (value != b), []).append(value)
    # Only three flanks are to be chosen. Any domain with at least three
    # options has a remaining value after the other two flanks are fixed.
    other = [value for value in alphabet if value not in forbidden and value != a and value != b][:3]
    if other:
        groups[center + 2] = other
    return groups


def two_routes(windows, candidates, alphabet, cap):
    optimum = cap + 1
    best = None
    costs = {}
    for middle in sorted(candidates):
        ranked = []
        for index, (_, _, values) in enumerate(windows):
            domain = local_domains(values, middle, alphabet)
            if domain:
                ranked.append((min(domain), index, domain))
        ranked.sort(key=lambda row: row[:2])
        if len(ranked) < 3 or sum(row[0] for row in ranked[:3]) > optimum:
            continue
        for aa, (first_min, i, left) in enumerate(ranked):
            if first_min > 2:
                break
            for bb, (second_min, j, center) in enumerate(ranked):
                if first_min + second_min > optimum - ranked[0][0]:
                    break
                if bb == aa or not compatible(windows[i], windows[j]):
                    continue
                for cc in range(bb + 1, len(ranked)):
                    third_min, k, right = ranked[cc]
                    if first_min + second_min + third_min > optimum:
                        break
                    if cc == aa or not compatible(windows[i], windows[k]) or not compatible(windows[j], windows[k]):
                        continue
                    for contribution in product(left, center, right):
                        score = sum(contribution)
                        if score > cap or score > optimum:
                            continue
                        for xs in product(left[contribution[0]], center[contribution[1]], right[contribution[2]]):
                            if len(set(xs)) != 3:
                                continue
                            witness = (middle, ((i, xs[0]), (j, xs[1]), (k, xs[2])))
                            if score < optimum or best is None or witness < best:
                                optimum, best = score, witness
        costs[middle] = min((entry[0] for entry in ranked), default=cap + 1)
    second = hall_minimum(windows, candidates, alphabet, min(cap, optimum))
    assert second == (optimum if best is not None else cap + 1)
    return optimum, best, len(costs)


def hall(domains):
    a, b, c = domains
    return (
        all(domains)
        and all(mask & (mask - 1) for mask in (a | b, a | c, b | c))
        and bin(a | b | c).count("1") >= 3
    )


def hall_minimum(windows, candidates, alphabet, cap):
    upper = cap + 1
    all_values = sum(1 << x for x in alphabet)
    for middle in sorted(candidates):
        permitted = all_values & ~sum(1 << x for x in set(middle))
        by_cost = {}
        for j, (_, _, observed) in enumerate(windows):
            first, final = 1 << observed[0], 1 << observed[5]
            inside = 4 - sum(a == b for a, b in zip(observed[1:5], middle))
            masks = [(inside + 2, permitted & ~(first | final))]
            masks.append((inside + (0 if first == final else 1), permitted & (first | final)))
            by_cost[j] = sorted((cost, mask) for cost, mask in masks if mask)
        nearest = sorted((values[0][0], j) for j, values in by_cost.items() if values)
        if len(nearest) < 3 or sum(cost for cost, _ in nearest[:3]) >= upper:
            continue
        # A first witness of cost <= 2 is necessary for total <= 8.
        for first_min, i in nearest:
            if first_min > 2:
                break
            others = [(cost, j) for cost, j in nearest
                      if i != j and compatible(windows[i], windows[j])
                      and cost + first_min + nearest[0][0] < upper]
            for (second_min, j), (third_min, k) in combinations(others, 2):
                if first_min + second_min + third_min >= upper or not compatible(windows[j], windows[k]):
                    continue
                for (a, x), (b, y), (c, z) in product(by_cost[i], by_cost[j], by_cost[k]):
                    value = a + b + c
                    if value < upper and hall((x, y, z)):
                        upper = value
    return upper


def tiny_checks():
    alphabet = tuple(range(5))
    # Same middle, all three legal flanks possible on six labels.
    middle = (0, 1, 2, 1)
    local = [
        ("A", 0, (3, 0, 1, 2, 2, 3)),
        ("A", 1, (4, 0, 1, 2, 4, 4)),
        ("B", 0, (4, 0, 1, 2, 1, 0)),
        ("C", 0, (5, 0, 1, 0, 1, 5)),
        ("D", 0, (3, 5, 1, 2, 1, 3)),
    ]
    expected = []
    for placements in combinations(local, 3):
        if all(compatible(x, y) for x, y in combinations(placements, 2)):
            for flanks in product((3, 4, 5), repeat=3):
                if len(set(flanks)) == 3:
                    expected.append(sum(
                        sum(a != b for a, b in zip(values, (x, *middle, x)))
                        for (_, _, values), x in zip(placements, flanks)
                    ))
    cost, _, _ = two_routes(local, {middle}, tuple(range(6)), LIMIT)
    assert cost == min(expected) == 3

    overlap_cases = 0
    for t, i, v in product(alphabet, repeat=3):
        if len({t, i, v}) != 3:
            continue
        left, right = [tuple([x, t, i, v, i, x]) for x in alphabet if x not in {t, i, v}]
        for delta in range(1, WIDTH):
            assert left[delta:] != right[:-delta] and right[delta:] != left[:-delta]
            overlap_cases += 2
    # Independent exhaustive three-domain feasibility on three labels.
    hall_cases = 0
    for domain in product(range(8), repeat=3):
        lists = [[v for v in range(3) if bitmask & (1 << v)] for bitmask in domain]
        expected = any(len(set(xs)) == 3 for xs in product(*lists))
        assert hall(domain) == expected
        hall_cases += 1
    centers_cases = 0
    for window in product(range(4), repeat=WIDTH):
        assert set(allowed_centers(window, alphabet)) == independent_cheap_middles(window, alphabet)
        centers_cases += 1
    return {"minimum_cost_oracle": cost, "overlap_cases": overlap_cases,
            "hall_cases": hall_cases, "center_cases": centers_cases}


def exhibit(bodies, windows, best):
    if best is None:
        return None
    middle, witnesses = best
    amended = {name: list(body) for name, body in bodies.items()}
    rows = []
    for win, flank in witnesses:
        name, at, original = windows[win]
        proposed = (flank, *middle, flank)
        changes = [(at + j, a, b) for j, (a, b) in enumerate(zip(original, proposed)) if a != b]
        amended[name][at:at + WIDTH] = proposed
        rows.append({"body": name, "start": at, "original": original, "required": proposed, "edits": changes})
    for row in rows:
        at = row["start"]
        assert motif(amended[row["body"]][at:at + WIDTH])
    return {"middle": middle, "windows": rows,
            "preserves_no_double": all(no_double(body) for body in amended.values())}


def main():
    start = time.perf_counter()
    tiny = tiny_checks()
    _, bodies = read_ciphertext()
    windows = suffix_windows(bodies)
    candidates = set()
    for _, _, window in windows:
        assert not motif(window)
        left = set(allowed_centers(window, ALPHABET))
        assert left == independent_cheap_middles(window, ALPHABET)
        candidates.update(left)
    optimum, best, checked = two_routes(windows, candidates, ALPHABET, LIMIT)
    evidence = exhibit(bodies, windows, best)
    if evidence:
        assert sum(len(row["edits"]) for row in evidence["windows"]) == optimum
    report = {
        "budget": LIMIT, "training_windows": len(windows), "candidate_middles": len(candidates),
        "checked_middles": checked, "checks": tiny,
        "exact_optimum": optimum if evidence else None,
        "minimum_lower_bound": optimum, "witness": evidence,
        "wall_seconds": time.perf_counter() - start,
    }
    OUTPUT.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps(report))


if __name__ == "__main__":
    main()
