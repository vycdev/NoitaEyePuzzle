"""Certify unavoidable alphabet exceptions without assigning an Eye ring order."""

import json
import random
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations, product
from pathlib import Path
from time import perf_counter

import replay
from trial import (
    ALPHABET_HEAD, ENGLISH, FINNISH, RANK, RESULTS, Panel, glyph_rows,
    identity, load_inputs, protocol_hash, toy_geometry,
)
from walks import ARMS, BROAD, SIGNS, observations, physical_plan, stream_plan


@lru_cache(None)
def membership(signs, rank_options):
    a, b = signs
    up, down = rank_options
    reverse = tuple(tuple(
        tuple((c - a * x - b * y) % 83 not in BROAD for c in range(83))
        for y in down
    ) for x in up)
    reverse_swapped = tuple(tuple(
        tuple((c - b * x - a * y) % 83 not in BROAD for c in range(83))
        for y in down
    ) for x in up)
    forward = {}
    for own_sign, feed_sign in ((a, b), (b, a)):
        forward[own_sign, feed_sign] = tuple(tuple(
            frozenset((p + own_sign * x + feed_sign * y) % 83 for p in BROAD)
            for y in down
        ) for x in up)
    for left, right in ((reverse, forward[a, b]), (reverse_swapped, forward[b, a])):
        assert left == tuple(tuple(tuple(c not in possible for c in range(83))
                                   for possible in row) for row in right)
    return (reverse, reverse_swapped), (forward[a, b], forward[b, a])


def build_edges(obs, signs, rank_options):
    evidence = defaultdict(Counter)
    for lane, tick, history, cipher in obs:
        edge = (tick, history) if lane == 0 else (history, tick)
        evidence[edge][lane, cipher] += 1
    reverse, forward = membership(signs, rank_options)
    n, m = map(len, rank_options)
    edges = {}
    for edge, counts in evidence.items():
        reverse_cost, forward_cost = [], []
        for x in range(n):
            reverse_cost.append(tuple(sum(count * reverse[lane][x][y][cipher]
                                          for (lane, cipher), count in counts.items()) for y in range(m)))
            forward_cost.append(tuple(sum(count for (lane, cipher), count in counts.items()
                                          if cipher not in forward[lane][x][y]) for y in range(m)))
        assert reverse_cost == forward_cost
        edges[edge] = tuple(reverse_cost)
    return edges


def matching_deficit(domains, quota):
    slots = [rank for rank, count in enumerate(quota) for _ in range(count)]
    occupied = [None] * len(slots)

    def augment(site, seen):
        for slot, rank in enumerate(slots):
            if not (domains[site] & (1 << rank)) or slot in seen:
                continue
            seen.add(slot)
            previous = occupied[slot]
            if previous is None or augment(previous, seen):
                occupied[slot] = site
                return True
        return False

    return sum(not augment(site, set()) for site in range(len(domains)))


def quota_bound(costs, quota):
    largest = max(max(row) for row in costs)
    subsets = [(mask, sum(q for i, q in enumerate(quota) if mask & (1 << i)))
               for mask in range(1 << len(quota))]
    bound = 0
    for limit in range(1, largest + 1):
        domains = [sum(1 << rank for rank, cost in enumerate(row) if cost < limit) for row in costs]
        deficit = max(sum(domain & ~subset == 0 for domain in domains) - supply
                      for subset, supply in subsets)
        assert matching_deficit(domains, quota) == deficit
        bound += deficit
    return bound


def two_centers(left, right, left_margin, right_margin):
    shared = left.keys() & right.keys()
    if not shared:
        return min(left_margin) + min(right_margin)
    left_rest = [value - sum(min(left[n][rank]) for n in shared)
                 for rank, value in enumerate(left_margin)]
    right_rest = [value - sum(min(right[n][rank]) for n in shared)
                  for rank, value in enumerate(right_margin)]
    return min(lcost + rcost + sum(
        min(a + b for a, b in zip(left[n][i], right[n][j])) for n in shared
    ) for i, lcost in enumerate(left_rest) for j, rcost in enumerate(right_rest))


def direct_two_centers(left, right, choices, other_choices):
    neighbors = set(left) | set(right)
    zero = (0,) * other_choices
    floor = None
    for x, y in product(range(choices), repeat=2):
        total = 0
        for n in neighbors:
            a = left[n][x] if n in left else zero
            b = right[n][y] if n in right else zero
            total += min(a[i] + b[i] for i in range(other_choices))
        floor = total if floor is None else min(floor, total)
    return floor


def side_bounds(edges, quota, opposite, side, pair_search):
    sites = [dict() for _ in range(sum(quota))]
    for (i, j), matrix in edges.items():
        if side == 0:
            sites[i][j] = matrix
        else:
            sites[j][i] = tuple(zip(*matrix))
    site_cost = [tuple(sum(min(matrix[x]) for matrix in incident.values())
                       for x in range(len(quota))) for incident in sites]
    stars = [min(values) for values in site_cost]
    star = sum(stars)
    quota_floor = quota_bound(site_cost, quota)
    assert quota_floor >= star
    if not pair_search:
        return {"stars": star, "quota": quota_floor}
    improvements = []
    for i, j in combinations(range(len(sites)), 2):
        if sites[i].keys() & sites[j].keys():
            floor = two_centers(sites[i], sites[j], site_cost[i], site_cost[j])
            improvement = floor - stars[i] - stars[j]
            assert improvement >= 0
            if improvement:
                improvements.append((improvement, i, j))
    used, certificate = set(), []
    for improvement, i, j in sorted(improvements, key=lambda x: (-x[0], x[1], x[2])):
        if i not in used and j not in used:
            expected = direct_two_centers(sites[i], sites[j], len(quota), len(opposite))
            assert expected == improvement + stars[i] + stars[j]
            used.update((i, j))
            certificate.append((i, j, improvement))
    return {"stars": star, "quota": quota_floor, "two_sites": star + sum(row[2] for row in certificate),
            "disjoint_site_pairs": certificate}


def bounds(edges, quotas, pair_search):
    independent = sum(min(min(row) for row in matrix) for matrix in edges.values())
    sides = tuple(side_bounds(edges, quotas[i], quotas[1 - i], i, pair_search) for i in (0, 1))
    combined = max(independent, *(side.get("two_sites", 0) for side in sides),
                   *(side["quota"] for side in sides))
    return {"independent": independent, "sides": sides, "combined": combined}


def finite_controls():
    equal = ((0, 1), (1, 0))
    unequal = ((1, 0), (0, 1))
    cycle = {(0, 0): equal, (0, 1): equal, (1, 0): equal, (1, 1): unequal}
    cycle_bound = bounds(cycle, ((1, 1), (1, 1)), True)
    assert cycle_bound["independent"] == 0
    assert all(side["quota"] == 0 and side["two_sites"] == 1 for side in cycle_bound["sides"])
    rng = random.Random(217004)
    for _ in range(96):
        words = tuple(tuple(rng.randrange(2) for _ in range(rng.randrange(2, 5))) for _ in range(2))
        quotas = tuple(tuple(word.count(rank) for rank in range(2)) for word in words)
        orders = tuple([order for order in product((0, 1), repeat=len(word))
                        if order.count(0) == word.count(0)] for word in words)
        edges = {position: tuple(tuple(rng.randrange(4) for _ in range(2)) for _ in range(2))
                 for position in product(*(range(len(word)) for word in words)) if rng.randrange(3)}
        actual = min(sum(cost[up[i]][down[j]] for (i, j), cost in edges.items())
                     for up, down in product(*orders))
        calculated = bounds(edges, quotas, True)
        assert 0 <= calculated["combined"] <= actual
        assert all(side["stars"] >= calculated["independent"] for side in calculated["sides"])
    return cycle_bound


def signed_options(words):
    ranks = tuple(tuple(sorted({RANK[letter] for letter in word})) for word in words)
    quotas = tuple(tuple(word.count(ALPHABET_HEAD[rank]) for rank in options)
                   for word, options in zip(words, ranks))
    return ranks, quotas


def supplied_orders():
    rng = random.Random(20261203217 + 400)
    verified = 0
    for index, arm in enumerate(ARMS):
        rows, vertices = toy_geometry((5, 25, 16, 25, 26, 17))
        geometry = replay.rebuild(rows, vertices)
        sites = tuple(tri.site for tri in geometry[1:])
        panel = Panel("plant", (), sites, geometry)
        plan = stream_plan(panel, arm)
        letters = [list(word) for word in arm.words]
        for ring in letters:
            rng.shuffle(ring)
        words = [tuple(RANK[letter] for letter in ring) for ring in letters]
        signs = SIGNS[index % len(SIGNS)]
        source = (ENGLISH if index % 2 == 0 else FINNISH)[:len(plan)]
        assert len(source) == len(plan)
        ranks, quotas = signed_options(arm.words)
        cipher = []
        for letter, (lane, tick, other, previous) in zip(source, plan):
            own, opposing = words[lane], words[other]
            prior_rank = 0 if previous is None else cipher[previous]
            cipher.append((RANK[letter] + signs[0] * own[tick % len(own)]
                           + signs[1] * opposing[prior_rank % len(opposing)]) % 83)
        chart = tuple(range(16, 99))
        chart_rank = {glyph: rank for rank, glyph in enumerate(chart)}
        fixed = (117, 66) if arm.indicator else (117,)
        raw = (*fixed, *(chart[rank] for rank in cipher))
        physical = replay.rebuild(glyph_rows(rows, vertices, raw), vertices)
        assert tuple(tri.value for tri in physical) == raw
        independently_planned = physical_plan(Panel("plant", raw, sites, physical), arm)
        assert independently_planned == plan
        obs = observations(raw, independently_planned, arm.words, arm.schedule.drop_raw, chart_rank)
        evidence = build_edges(obs, signs, ranks)
        assert bounds(evidence, quotas, True)["combined"] == 0
        verified += 1
    return verified


def main():
    start = perf_counter()
    cycle = finite_controls()
    positives = supplied_orders()
    panels, chart = load_inputs()
    chart_rank = {glyph: rank for rank, glyph in enumerate(chart)}
    receipts = []
    for arm in ARMS:
        ranks, quotas = signed_options(arm.words)
        plans = [physical_plan(panel, arm) for panel in panels]
        assert plans == [stream_plan(panel, arm) for panel in panels]
        by_body = [observations(panel.raw, plan, arm.words, arm.schedule.drop_raw, chart_rank)
                   for panel, plan in zip(panels, plans)]
        pooled = [cell for body in by_body for cell in body]
        for signs in SIGNS:
            packet = bounds(build_edges(pooled, signs, ranks), quotas, True)
            bodies = {panel.name: bounds(build_edges(obs, signs, ranks), quotas, False)
                      for panel, obs in zip(panels, by_body)}
            receipts.append({"arm": arm.label, "signs": signs, "packet": packet, "bodies": bodies})
    result = {"protocol_sha256": protocol_hash(
                   "### Follow-up 4 — Relax printed ring order without finding a key"),
              "files": [identity(Path(__file__))], "controls": {"cycle": cycle, "finite": 96,
                                                              "positives": positives},
              "arms": receipts}
    (RESULTS / "order_bound.json").write_text(json.dumps(result, separators=(",", ":")) + "\n")
    minima = [row["packet"]["combined"] for row in receipts]
    print(json.dumps({"wall_seconds": perf_counter() - start, "scope_count": len(minima),
                      "positive": sum(value > 0 for value in minima), "floor_range": [min(minima), max(minima)]}))


if __name__ == "__main__":
    main()
