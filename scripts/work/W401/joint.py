"""Combine the fixed physical chart menu with exact sparse-error compatibility."""

import argparse
import hashlib
import json
import random
from collections import defaultdict
from itertools import combinations, product
from time import perf_counter

from geometry import load_geometry, write_json
from linear import add_scaled
from physical_charts import chart_menu, glyph_relations, normalized
from relax import design_matrix, plant
from robust import build_profiles, dependencies, legal_site_edit


FIELD = 83
ARMS = ("zero", "site1", "site2", "pair1", "pair2", "mixed")


def projective(vector):
    first = next((v for v in vector if v), 0)
    if not first:
        return None, 0
    inverse = pow(first, -1, FIELD)
    return tuple(v * inverse % FIELD for v in vector), first


class ChartSpace:
    def __init__(self, vectors):
        self.pivots = {}
        for vector in vectors:
            rest, _ = self.decompose(vector)
            if rest:
                col = min(rest)
                multiplier = pow(rest[col], -1, FIELD)
                self.pivots[col] = {i: v * multiplier % FIELD for i, v in rest.items()}

    def decompose(self, vector):
        remainder = {i: value for i, value in enumerate(vector) if value}
        coordinates = []
        for col, row in sorted(self.pivots.items()):
            multiplier = remainder.get(col, 0)
            coordinates.append(multiplier)
            if multiplier:
                add_scaled(remainder, row, -multiplier, FIELD)
        return remainder, tuple(coordinates)


def optical_vectors(columns, dependency_rows, physical, charts):
    nonzero = glyph_relations(columns, dependency_rows, physical)
    glyph_vectors = [[0] * len(dependency_rows) for _ in range(FIELD)]
    for i, terms in nonzero:
        for glyph, residue in terms:
            glyph_vectors[glyph][i] = residue
    targets = []
    for chart in charts:
        projected = [0] * len(dependency_rows)
        for i, terms in nonzero:
            projected[i] = sum(chart[g] * r for g, r in terms) % FIELD
        targets.append(projected)
    return glyph_vectors, targets


def split_profiles(space, profiles):
    by_arm = {}
    for arm, vectors in profiles.items():
        entries = []
        for profile in vectors.values():
            outside, inside = space.decompose(profile)
            if not outside:
                entries.append((inside, None, 0))
                continue
            first = outside[min(outside)]
            factor = pow(first, -1, FIELD)
            direction = tuple(sorted((i, v * factor % FIELD) for i, v in outside.items()))
            entries.append((inside, direction, first))
        by_arm[arm] = entries
    return by_arm


def pair_directions(first, second, target_lookup, line_cache):
    a, remainder_a, scale_a = first
    b, remainder_b, scale_b = second
    if remainder_a is None and remainder_b is None:
        u, v = projective(a)[0], projective(b)[0]
        if u is None or v is None or u == v:
            return (u or v,)
        key = tuple(sorted((u, v)))
        if key not in line_cache:
            line = {u, v}
            for k in range(1, FIELD):
                direction, _ = projective(tuple((x + k * y) % FIELD for x, y in zip(u, v)))
                if direction in target_lookup:
                    line.add(direction)
            line_cache[key] = line
        return line_cache[key]
    if remainder_a is None:
        return (projective(a)[0],)
    if remainder_b is None:
        return (projective(b)[0],)
    if remainder_a != remainder_b:
        return ()
    direction, _ = projective(tuple((scale_b * x - scale_a * y) % FIELD for x, y in zip(a, b)))
    return (direction,)


def evaluate(columns, relations, physical, charts, profiles, extra=None):
    vectors, targets = optical_vectors(columns, relations, physical, charts)
    if extra is not None:
        assert len(targets) == 1
        targets = [[(a + b) % FIELD for a, b in zip(targets[0], extra)]]
        vectors.append(targets[0])
    split = ChartSpace(vectors)
    by_arm = split_profiles(split, profiles)
    target_lookup = defaultdict(set)
    for i, target in enumerate(targets):
        outside, inside = split.decompose(target)
        assert not outside
        target_lookup[projective(inside)[0]].add(i)
    zero = target_lookup.get(None, set())
    compatible = {arm: set(zero) for arm in ARMS}
    support_counts = {}
    line_cache = {}
    for arm in ("site", "pair"):
        profile_set = by_arm[arm]
        for chart_coords, outside, _ in profile_set:
            if outside is None:
                direction = projective(chart_coords)[0]
                compatible[arm + "1"].update(target_lookup.get(direction, ()))
        compatible[arm + "2"].update(compatible[arm + "1"])
        support_counts[arm + "1"] = len(profile_set)
        support_counts[arm + "2"] = 0
        for l, r in combinations(profile_set, 2):
            support_counts[arm + "2"] += 1
            for direction in pair_directions(l, r, target_lookup, line_cache):
                compatible[arm + "2"].update(target_lookup.get(direction, ()))
    compatible["mixed"].update(compatible["site1"] | compatible["pair1"])
    support_counts["mixed"] = 0
    for a, b in product(by_arm["site"], by_arm["pair"]):
        support_counts["mixed"] += 1
        for direction in pair_directions(a, b, target_lookup, line_cache):
            compatible["mixed"].update(target_lookup.get(direction, ()))
    ordered = {arm: sorted(compatible[arm]) for arm in ARMS}
    digest = hashlib.sha256(json.dumps(ordered, separators=(",", ":")).encode()).hexdigest()
    return {"compatible": ordered, "compatible_sha256": digest, "support_counts": support_counts,
            "chart_subspace_rank": len(split.pivots), "target_directions": len(target_lookup)}


def controls(geometry, relations, profiles, charts):
    cases = []
    for i in range(6):
        seed = 40120261700 + i
        index = 59 * i
        chart = charts[index]
        inverse = sorted(range(FIELD), key=chart.__getitem__)
        supplied = plant(geometry, "E", i, seed=seed, lead_rank=chart[66])
        pattern = ("site",) if i < 2 else ("pair",) if i < 4 else ("site", "pair")
        options = {arm: [i for i, col in profiles[arm].items() if any(col)] for arm in pattern}
        rng = random.Random(seed + 400)
        for tries in range(1, 129):
            edits = [(arm, rng.choice(options[arm]), rng.randrange(1, FIELD)) for arm in pattern]
            ranks = supplied["ranks"].copy()
            extra = [0] * len(relations)
            perturbation = [0] * len(relations)
            for arm, site, value in edits:
                if arm == "site":
                    ranks[site] = (ranks[site] + value) % FIELD
                for j, r in enumerate(profiles[arm][site]):
                    perturbation[j] = (perturbation[j] + value * r) % FIELD
                    if arm == "pair":
                        extra[j] = (extra[j] + value * r) % FIELD
            physical = [inverse[v] for v in ranks]
            if not any(perturbation) or not legal_site_edit(geometry, physical):
                continue
            arm = "mixed" if len(pattern) == 2 else pattern[0] + "1"
            result = evaluate(geometry.columns, relations, physical, [chart], profiles, extra)
            assert result["compatible"]["zero"] == [] and result["compatible"][arm] == [0]
            cases.append({"case": i, "seed": seed, "setting": index, "tries": tries,
                          "original_physical": [inverse[v] for v in supplied["ranks"]],
                          "physical": physical, "edits": edits, "source": supplied["source"],
                          "key": supplied["key"], "result": result})
            break
        else:
            raise RuntimeError(f"control {i} exhausted all perturbation draws")
    return cases


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("controls", "eyes"))
    args = parser.parse_args()
    start = perf_counter()
    geometry = load_geometry()
    charts = [chart for _, _, chart in chart_menu()]
    _, _, matrix = design_matrix(geometry, "E")
    witnesses = dependencies(matrix)
    profiles = build_profiles(geometry.columns, witnesses)
    if args.stage == "controls":
        result = {"controls": controls(geometry, witnesses, profiles, charts)}
    else:
        result = {"scan": evaluate(geometry.columns, witnesses, [s.rank for s in geometry.sites], charts, profiles),
                  "charts": len(charts), "affine_classes": len({normalized(c) for c in charts})}
    result["seconds"] = round(perf_counter() - start, 6)
    path = write_json(f"joint_{args.stage}.json", result)
    print(path, result["seconds"], flush=True)
    if args.stage == "eyes":
        print({k: len(v) for k, v in result["scan"]["compatible"].items()}, flush=True)


if __name__ == "__main__":
    main()
