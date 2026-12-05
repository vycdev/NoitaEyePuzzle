"""Independent chart-target quotient test for up to two defect columns."""

import argparse
import hashlib
import json
from collections import defaultdict
from math import comb
from time import perf_counter

from replay import FIELD, OUTPUT, load_csv_geometry
from replay_charts import alternate_charts, correct_physical
from replay_relax import rebuild
from replay_robust import incidence, project, reverse_dependencies
from replay_split import ReverseSpan


ARMS = ("zero", "site1", "site2", "pair1", "pair2", "mixed")


def chart_quotient(columns, dependencies):
    site = incidence(columns, "site")
    pair = incidence(columns, "pair")
    tagged = {("site", i): vector for i, vector in site.items()}
    tagged.update({("pair", i): vector for i, vector in pair.items()})
    kept, _, profiles = project(dependencies, [0] * len(columns), tagged)
    reduced = ReverseSpan()
    for vector in profiles.values():
        reduced.insert(tuple((i, x) for i, x in enumerate(vector) if x), extend=True)
    chosen = sorted(reduced.pivots)
    coordinates = [kept[i] for i in chosen]
    domain = {}
    for (arm, _), v in profiles.items():
        direction = normalize(tuple(v[i] for i in chosen))
        if direction is not None:
            domain.setdefault(direction, set()).add(arm)
    return kept, coordinates, reduced, domain, (len(site), len(pair))


def normalize(vector):
    nonzero = next((x for x in vector if x), None)
    if nonzero is None:
        return None
    multiplier = pow(nonzero, -1, FIELD)
    return tuple(value * multiplier % FIELD for value in vector)


def compatible_arms(target, domain):
    if target is None:
        return set(ARMS)
    result = set()
    if "site" in domain.get(target, ()):
        result.update(("site1", "site2", "mixed"))
    if "pair" in domain.get(target, ()):
        result.update(("pair1", "pair2", "mixed"))
    anchor = next(i for i, x in enumerate(target) if x)
    # The target is normalized, hence its first nonzero coordinate is 1.
    bins = defaultdict(lambda: {"site": set(), "pair": set()})
    for profile, arms in domain.items():
        coefficient = profile[anchor]
        residue = normalize(tuple((x - coefficient * y) % FIELD for x, y in zip(profile, target)))
        if residue is None:
            continue
        for arm in arms:
            bins[residue][arm].add(profile)
    for groups in bins.values():
        sites, pairs = groups["site"], groups["pair"]
        if len(sites) > 1:
            result.add("site2")
        if len(pairs) > 1:
            result.add("pair2")
        if sites and pairs and (len(sites) > 1 or len(pairs) > 1 or sites != pairs):
            result.add("mixed")
    return result


def dependency_targets(columns, relations, physical, charts, extra=None):
    profiles = []
    for combination in relations:
        terms = defaultdict(int)
        constant = 0
        for i, weight in combination:
            a, b = columns[i][2:]
            terms[physical[a]] -= weight
            terms[physical[b]] += weight
            if extra is not None:
                constant += weight * extra[i]
        profiles.append((tuple((g, w % FIELD) for g, w in terms.items() if w % FIELD), constant % FIELD))
    return [[(sum(chart[g] * r for g, r in terms) + bias) % FIELD for terms, bias in profiles]
            for chart in charts]


def replay_scan(columns, relations, physical, charts, extra, quotient, receipt):
    kept, coordinates, span, domain, (nsites, npairs) = quotient
    expected_support_counts = {"site1": nsites, "site2": comb(nsites, 2), "pair1": npairs,
                               "pair2": comb(npairs, 2), "mixed": nsites * npairs}
    assert receipt["support_counts"] == expected_support_counts
    targets = dependency_targets(columns, relations, physical, charts, extra)
    cache = {}
    results = {arm: [] for arm in ARMS}
    for i, target in enumerate(targets):
        terms = tuple((j, target[k]) for j, k in enumerate(kept) if target[k])
        assert span.insert(terms)
        projected = normalize(tuple(target[j] for j in coordinates))
        if projected not in cache:
            cache[projected] = compatible_arms(projected, domain)
        for arm in cache[projected]:
            results[arm].append(i)
    assert results == receipt["compatible"]
    digest = hashlib.sha256(json.dumps(results, separators=(",", ":")).encode()).hexdigest()
    assert digest == receipt["compatible_sha256"]
    assert len(cache) == receipt["target_directions"]
    return len(cache)


def verify_controls(packs, columns, sites, frames, cells, keys, recipes, deps, quotient):
    assert [p["case"] for p in packs] == list(range(6))
    directions = 0
    for p in packs:
        i = p["case"]
        source, physical = p["source"], p["original_physical"]
        correct_physical(physical, sites, frames)
        correct_physical(p["physical"], sites, frames)
        assert p["setting"] == 59 * i and p["seed"] == 40120261700 + i
        assert 1 <= p["tries"] <= 128
        chart = recipes[p["setting"]][2]
        inverse = sorted(range(FIELD), key=chart.__getitem__)
        key = dict(zip(keys, p["key"]))
        for label, x, coeff in zip(physical, source, cells):
            assert chart[label] == (x + sum(key[k] * v for k, v in coeff)) % FIELD
        assert all(source[a] == source[b] for _, _, a, b in columns)
        edited = physical.copy()
        extra = [0] * len(columns)
        types = []
        for arm, index, residue in p["edits"]:
            types.append(arm)
            assert 0 < residue < FIELD
            if arm == "site":
                edited[index] = inverse[(chart[edited[index]] + residue) % FIELD]
            else:
                assert arm == "pair"
                a, b = columns[index][2:]
                for j, c in enumerate(columns):
                    if c[2:] == [a, b]:
                        extra[j] = residue
        assert edited == p["physical"]
        assert types == (["site"] if i < 2 else ["pair"] if i < 4 else ["site", "pair"])
        directions += replay_scan(columns, deps, edited, [chart], extra, quotient, p["result"])
    return directions


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("controls", "eyes"))
    args = parser.parse_args()
    start = perf_counter()
    sites, columns, _, frames, _ = load_csv_geometry()
    ranks = [s[-1] for s in sites]
    keys, cells, fixed, _ = rebuild(sites, columns, ranks, "E", list(range(FIELD)))
    relations, rank = reverse_dependencies(fixed)
    quotient = chart_quotient(columns, relations)
    recipes = alternate_charts()
    staged = json.loads((OUTPUT / f"joint_{args.stage}.json").read_text())
    if args.stage == "controls":
        packs = staged["controls"]
        directions = verify_controls(packs, columns, sites, frames, cells, keys, recipes, relations, quotient)
        result = {"controls": len(packs), "supplied_cells": len(packs) * len(sites)}
    else:
        charts = [c for _, _, c in recipes]
        directions = replay_scan(columns, relations, ranks, charts, None, quotient, staged["scan"])
        result = {"charts": len(charts), "menus": list(ARMS)}
    result.update({"target_directions": directions, "coefficient_rank": rank,
                   "quotient_dimensions": len(quotient[1]), "seconds": round(perf_counter() - start, 6)})
    (OUTPUT / f"replay_joint_{args.stage}.json").write_text(json.dumps(result, sort_keys=True) + "\n")
    print(result, flush=True)


if __name__ == "__main__":
    main()
