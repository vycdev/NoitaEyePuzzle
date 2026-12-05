"""Order-free obstruction for continuous common-increment transfer."""

import json
import random
from collections import Counter, defaultdict
from itertools import combinations, permutations
from time import perf_counter

from chart_certificate import RowSpace, add_scaled, equality
from replay import OUT, P, PANELS, STARTS, physical_bodies


def partial_translation(left, right, prime):
    forward = {}
    backward = {}
    for x, y in zip(left, right):
        if x in forward and forward[x] != y:
            return "different_images"
        if y in backward and backward[y] != x:
            return "different_preimages"
        forward[x] = y
        backward[y] = x
    if all(x == y for x, y in forward.items()):
        return "identity"
    for start in forward:
        positions = {}
        vertex = start
        while vertex in forward and vertex not in positions:
            positions[vertex] = len(positions)
            vertex = forward[vertex]
        if vertex in positions:
            length = len(positions) - positions[vertex]
            if length != prime:
                return "short_cycle"
            return "complete_cycle"
    return "paths"


def admitted(outcome):
    return outcome in {"identity", "complete_cycle", "paths"}


def by_components(left, right, prime):
    edges = set(zip(left, right))
    if len(edges) != len(set(left)) or len(edges) != len(set(right)):
        return False
    if all(x == y for x, y in edges):
        return True
    adjoining = defaultdict(set)
    incoming = set(right)
    for u, v in edges:
        adjoining[u].add(v)
        adjoining[v].add(u)
    seen = set()
    for glyph in adjoining:
        if glyph in seen:
            continue
        component = [glyph]
        seen.add(glyph)
        for u in component:
            for v in adjoining[u] - seen:
                seen.add(v)
                component.append(v)
        if not (set(component) - incoming) and len(component) != prime:
            return False
    return True


def exact_outcome(left, right, prime):
    outcome = partial_translation(left, right, prime)
    assert admitted(outcome) == by_components(left, right, prime)
    return outcome


def continuous_maximum(left, right, prime):
    match = 0
    first = []
    for i, j in combinations(range(len(left)), 2):
        outcome = exact_outcome(left[i:j + 1], right[i:j + 1], prime)
        if admitted(outcome) and j - i > match:
            match = j - i
            first = [i, j]
    return match, first


def chart_collision(left, right_pair, prime):
    direct = []
    differential = []
    for panel_index, other in enumerate(right_pair):
        for t, (u, v) in enumerate(zip(left, other)):
            row = {prime + panel_index: -1}
            if u != v:
                row.update(equality(v, u))
            direct.append(row)
            if t:
                before_left, before_right = left[t - 1], other[t - 1]
                row = {}
                for glyph, coefficient in ((v, 1), (u, -1), (before_right, -1), (before_left, 1)):
                    add_scaled(row, {glyph: 1}, coefficient, prime)
                differential.append(row)
    by_translation = RowSpace(direct, prime)
    by_differences = RowSpace(differential, prime)
    used = sorted(set(left).union(*map(set, right_pair)))
    blocked = []
    for a, b in combinations(used, 2):
        relation = equality(a, b)
        check = not by_translation.project(relation)
        assert check == (not by_differences.project(relation))
        if check:
            blocked.append((a, b))
    return blocked


def tiny_controls():
    summary = Counter()
    for prime in (3, 5):
        charts = [(0, *order) for order in permutations(range(1, prime))]
        for count in range(prime + 1):
            for left in combinations(range(prime), count):
                for right in permutations(range(prime), count):
                    outlet = exact_outcome(left, right, prime)
                    brute = any(len({(q[v] - q[u]) % prime for u, v in zip(left, right)}) <= 1 for q in charts)
                    assert brute == admitted(outlet)
                    summary[f"F{prime}/{outlet}"] += 1
    return summary


def planted_controls():
    rng = random.Random(4201207)
    for _ in range(24):
        coordinates = [rng.randrange(P)]
        for i in range(1, 20):
            if i == 7:
                coordinates.append(coordinates[3])
            else:
                forbidden = {coordinates[-1]}
                if i == 6:
                    forbidden.add(coordinates[3])
                coordinates.append(rng.choice([x for x in range(P) if x not in forbidden]))
        coordinate_to_glyph = list(range(P))
        rng.shuffle(coordinate_to_glyph)
        left = [coordinate_to_glyph[x] for x in coordinates]
        offsets = rng.sample(range(1, P), 2)
        right = [[coordinate_to_glyph[(x + shift) % P] for x in coordinates] for shift in offsets]
        assert all(admitted(exact_outcome(left, wire, P)) for wire in right)
        assert not chart_collision(left, right, P)
        sham = right[0].copy()
        forbidden = set(sham[6:9])
        sham[7] = rng.choice([x for x in range(P) if x not in forbidden])
        assert sham[:5] == right[0][:5]
        assert all(x != y for x, y in zip(sham, sham[1:]))
        assert exact_outcome(left, sham, P) == "different_images"
        assert chart_collision(left, (sham, right[1]), P)
    return {"positives_admitted": 24, "shams_rejected": 24}


def eye_geometry():
    bodies, _ = physical_bodies()
    rows = []
    for start in STARTS:
        for length in (13, 17, 19):
            samples = {panel: bodies[panel][start - 1:start + length] for panel in PANELS}
            exact = {}
            for panel in PANELS[1:]:
                left, right = samples["east1"], samples[panel]
                maximum, span = continuous_maximum(left, right, P)
                exact[panel] = {"maximum_consecutive": maximum, "within_window_first_span": span,
                                "whole_window": exact_outcome(left, right, P)}
            pair_outcomes = []
            for left, right in combinations(PANELS[1:], 2):
                if not all(admitted(exact[panel]["whole_window"]) for panel in (left, right)):
                    pair_outcomes.append({"holdouts": [left, right], "status": "single_pair_obstruction"})
                    continue
                collision = chart_collision(samples["east1"], [samples[left], samples[right]], P)
                pair_outcomes.append({"holdouts": [left, right], "status": "glyph_collision" if collision else "unresolved",
                                      "forced_glyph_collisions": collision})
            rows.append({"start": start, "length": length, "holdouts": exact, "joint_exact_pairs": pair_outcomes})
    return rows


def main():
    started = perf_counter()
    tiny = tiny_controls()
    planted = planted_controls()
    eye = eye_geometry()
    receipt = {"tiny": tiny, "supplied": planted, "eye_geometry": eye, "seconds": perf_counter() - started}
    (OUT / "continuous_transfer.json").write_text(json.dumps(receipt, separators=(",", ":")) + "\n", encoding="utf-8")
    print(json.dumps({"tiny": tiny, "supplied": planted, "whole_transfer_cases": sum(
        any(pair["status"] == "unresolved" for pair in line["joint_exact_pairs"]) for line in eye),
                      "two_long_runs": sum(sum(p["maximum_consecutive"] >= 12 for p in r["holdouts"].values()) >= 2
                                           for r in eye), "seconds": receipt["seconds"]}))


if __name__ == "__main__":
    main()
