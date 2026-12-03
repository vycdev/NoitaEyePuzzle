"""Follow-up H. Certify the minimum number of exceptional distance classes."""

import hashlib
import itertools
import random
import time
from functools import lru_cache

from parity_replay import directed_jump, from_physical_rows
from robust import four_jump_body, group_by_pair, relations
from wheel import LENGTHS, NAMES, RESULTS, charts, read_csv, unpack_ranks, write_json


def entries(traces, bodies, chart):
    rows = relations(traces)
    requirements = {}
    for pair, (positive, negative) in group_by_pair(rows).items():
        if not (positive and negative):
            continue
        support = tuple(sorted(set(pair)))
        if support in requirements:
            continue
        certificate = []
        checked = []
        for index in (positive[0], negative[0]):
            body, jump, first, second, rhs = rows[index]
            a, b, c = bodies[body][jump:jump + 3]
            d, sign = directed_jump(chart, a, b)
            e, next_sign = directed_jump(chart, b, c)
            assert (d, e, sign ^ next_sign) == (first, second, rhs)
            certificate.append([body, jump])
            checked.append((d, e, sign ^ next_sign))
        assert checked[0][:2] == checked[1][:2] and (checked[0][2] ^ checked[1][2]) == 1
        requirements[support] = certificate
    return requirements


def active_graph(requirements):
    forced = {support[0] for support in requirements if len(support) == 1}
    neighbors = {}
    for pair in requirements:
        if len(pair) == 2:
            a, b = pair
            if a not in forced and b not in forced:
                neighbors.setdefault(a, set()).add(b)
                neighbors.setdefault(b, set()).add(a)
    return forced, neighbors


def indexes(mask):
    while mask:
        low = mask & -mask
        yield low.bit_length() - 1
        mask ^= low


def exact(requirements):
    forced, neighbors = active_graph(requirements)
    nodes = sorted(neighbors)
    canonical_bits = {glyph: 1 << i for i, glyph in enumerate(nodes)}
    rings = [sum(canonical_bits[other] for other in neighbors[node]) for node in nodes]
    complete = (1 << len(nodes)) - 1

    @lru_cache(maxsize=None)
    def cover(mask):
        choice = None
        degree = 0
        for item in indexes(mask):
            adjacent = rings[item] & mask
            current = bin(adjacent).count("1")
            if current == 1:
                return 1 + cover(mask & ~adjacent)
            if current > degree:
                choice, degree = item, current
        if degree == 0:
            return 0
        outside = mask & ~(1 << choice)
        adjacent = rings[choice] & mask
        return min(1 + cover(outside), degree + cover(outside & ~adjacent))

    edges = tuple(sorted({tuple(sorted((a, b))) for a, near in neighbors.items() for b in near}))

    @lru_cache(maxsize=None)
    def independence(remaining):
        rows = [edge for edge in edges if edge[0] in remaining and edge[1] in remaining]
        if not rows:
            return len(remaining)
        covered = {vertex for row in rows for vertex in row}
        isolated = remaining - covered
        if isolated:
            return len(isolated) + independence(remaining - isolated)
        # A mutually adjacent pair cannot both be in an independent set.
        a, b = rows[0]
        return max(independence(remaining - {a}), independence(remaining - {b}))

    optimum = cover(complete)
    complement = independence(frozenset(nodes))
    assert optimum + complement == len(nodes)
    return {
        "bound": len(forced) + optimum, "forced_singletons": sorted(forced),
        "relaxed_edges": len(edges), "other_vertices": len(nodes), "independence": complement,
        "cover_subproblems": cover.cache_info().currsize,
        "independence_subproblems": independence.cache_info().currsize,
    }


def tiny():
    totals = {}
    for size in (3, 5):
        chart = tuple(range(size))
        count = nonzero = 0
        for cells in four_jump_body(size):
            limits = entries(unpack_ranks([cells], chart), [cells], chart)
            report = exact(limits)
            names = tuple(range(1, size // 2 + 1))
            optimum = next(
                count for count in range(len(names) + 1)
                if any(all(not set(selected).isdisjoint(row) for row in limits)
                       for selected in itertools.combinations(names, count))
            )
            assert report["bound"] == optimum
            nonzero += optimum > 0
            count += 1
        totals[size] = {"paths": count, "nonzero": nonzero}
    return totals


def plant(chart, seed):
    rng = random.Random(seed)
    size = len(chart)
    half = size // 2
    exceptional = set(rng.sample(range(1, half + 1), 6))
    sign_table = {d: rng.randrange(2) for d in range(1, half + 1) if d not in exceptional}
    toggle_table = {d: rng.randrange(2) for d in range(1, half + 1) if d not in exceptional}
    starts = [rng.randrange(2) for _ in NAMES]
    bodies = []
    for length, state in zip(LENGTHS, starts):
        position = chart.index(66)
        cells = [66]
        for _ in range(length - 1):
            alternatives = []
            for d in range(1, half + 1):
                for sign in (0, 1):
                    end = (position + (-d if sign else d)) % size
                    label = tuple(sorted((chart[position], chart[end]))) if d in exceptional else d
                    if label not in sign_table or sign_table[label] == (sign ^ state):
                        alternatives.append((sign, end, label))
            assert alternatives
            sign, position, label = rng.choice(alternatives)
            sign_table[label] = sign ^ state
            if label not in toggle_table:
                toggle_table[label] = rng.randrange(2)
            cells.append(chart[position])
            state ^= toggle_table[label]
        bodies.append(cells)
    for cells, carry in zip(bodies, starts):
        for a, b in zip(cells, cells[1:]):
            d, sign = directed_jump(chart, a, b)
            label = tuple(sorted((a, b))) if d in exceptional else d
            assert sign == sign_table[label] ^ carry
            carry ^= toggle_table[label]
    return bodies, exceptional


def controls():
    output = []
    for case in range(8):
        name, chart = list(charts().items())[case % len(charts())]
        seed = int.from_bytes(hashlib.sha256(f"W165/exceptions/{case}".encode()).digest(), "big")
        bodies, exceptional = plant(chart, seed)
        requirements = entries(unpack_ranks(bodies, chart), bodies, chart)
        assert all(not exceptional.isdisjoint(requirement) for requirement in requirements)
        report = exact(requirements)
        assert report["bound"] <= len(exceptional)
        output.append({"case": case, "seed": seed, "chart": name, "results": report})
    return output


def main():
    start = time.perf_counter()
    oracle = tiny()
    calibration = controls()
    bodies = from_physical_rows()
    assert bodies == read_csv()
    output = {}
    for name, chart in charts().items():
        traces = unpack_ranks(bodies, chart)
        requirements = entries(traces, bodies, chart)
        report = exact(requirements)
        report["certificates"] = [[pair, sites] for pair, sites in requirements.items()]
        report["body_bounds"] = {
            label: exact(entries([traces[b]], [bodies[b]], chart))["bound"]
            for b, label in enumerate(NAMES)
        }
        output[name] = report
    receipt = {"tiny": oracle, "controls": calibration, "eye": output,
               "seconds": round(time.perf_counter() - start, 6)}
    write_json(RESULTS / "distance_exceptions.json", receipt)
    print(f"Distance exception bounds checked in {receipt['seconds']} s")


if __name__ == "__main__":
    main()
