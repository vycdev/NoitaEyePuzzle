"""Independently replay unwrapped-model error bounds and core exclusions."""

import argparse
import hashlib
import json
from collections import defaultdict
from itertools import combinations
from time import perf_counter

from replay import FIELD, OUTPUT, confirm_conflict, echelon, load_csv_geometry, weighed_sum
from replay_relax import rebuild
from robust import separator


def reverse_dependencies(matrix):
    """Dense descending coefficient elimination, trailing sparse row recipes."""
    pivots = {}
    relations = []
    for i in reversed(range(len(matrix))):
        coefficients = matrix[i][:-1].copy()
        recipe = {i: 1}
        for column in sorted(pivots, reverse=True):
            multiplier = coefficients[column]
            if not multiplier:
                continue
            terms, original = pivots[column]
            for k, value in terms:
                coefficients[k] = (coefficients[k] - multiplier * value) % FIELD
            for k, value in original.items():
                result = (recipe.get(k, 0) - multiplier * value) % FIELD
                if result:
                    recipe[k] = result
                else:
                    recipe.pop(k, None)
        column = next((j for j in range(len(coefficients) - 1, -1, -1) if coefficients[j]), None)
        if column is None:
            relations.append(sorted(recipe.items()))
            continue
        normalizer = pow(coefficients[column], -1, FIELD)
        pivots[column] = ([(j, v * normalizer % FIELD) for j, v in enumerate(coefficients) if v],
                          {k: v * normalizer % FIELD for k, v in recipe.items()})
    return relations, len(pivots)


def incidence(columns, arm):
    result = defaultdict(list)
    if arm == "site":
        for i, (_, _, a, b) in enumerate(columns):
            result[a].append((i, -1))
            result[b].append((i, 1))
        return dict(sorted(result.items()))
    first = {}
    for i, (_, _, a, b) in enumerate(columns):
        result[first.setdefault((a, b), i)].append((i, 1))
    return dict(result)


def project(relations, rhs, incidences):
    vectors = {i: [] for i in incidences}
    target = []
    for entries in relations:
        recipe = dict(entries)
        target.append(sum(rhs[i] * w for i, w in entries) % FIELD)
        for i, incidence_vector in incidences.items():
            vectors[i].append(sum(recipe.get(j, 0) * sign for j, sign in incidence_vector) % FIELD)
    active = [j for j, v in enumerate(target) if v or any(row[j] for row in vectors.values())]
    return active, tuple(target[j] for j in active), {i: tuple(v[j] for j in active) for i, v in vectors.items()}


def span_contains(target, profiles):
    if not any(target):
        return True
    nonzero = [p for p in profiles if any(p)]
    if not nonzero:
        return False
    first = nonzero[0]
    pivot = next(i for i, value in enumerate(first) if value)
    factor = target[pivot] * pow(first[pivot], -1, FIELD) % FIELD
    remaining = [(a - factor * b) % FIELD for a, b in zip(target, first)]
    if not any(remaining):
        return True
    if len(nonzero) == 1:
        return False
    second = nonzero[1]
    factor = second[pivot] * pow(first[pivot], -1, FIELD) % FIELD
    orthogonal = [(a - factor * b) % FIELD for a, b in zip(second, first)]
    pivot = next((i for i, value in enumerate(orthogonal) if value), None)
    if pivot is None:
        return False
    factor = remaining[pivot] * pow(orthogonal[pivot], -1, FIELD) % FIELD
    return all(a == factor * b % FIELD for a, b in zip(remaining, orthogonal))


def match_menu(counts, primary, independent):
    active, observed, profiles = primary
    _, observed_ind, profiles_ind = independent
    assert list(profiles) == list(profiles_ind)
    assert len(counts) == 3
    for n, receipt in enumerate(counts):
        digest = hashlib.sha256()
        seen = passed = 0
        first = None
        for choice in combinations(profiles, n):
            left = [profiles[i] for i in choice]
            right = [profiles_ind[i] for i in choice]
            compatible = span_contains(observed_ind, right)
            staged = separator(observed, left)
            assert (staged is None) == compatible
            seen += 1
            if compatible:
                passed += 1
                continue
            weights, remainder = staged
            assert remainder == sum(observed[i] * w for i, w in weights) % FIELD != 0
            assert all(sum(w * profile[i] for i, w in weights) % FIELD == 0 for profile in left)
            proof = [choice, [(active[i], w) for i, w in weights], remainder]
            digest.update((json.dumps(proof, separators=(",", ":")) + "\n").encode())
            if first is None:
                first = proof
        assert (n, seen, passed) == (receipt["size"], receipt["checked"], receipt["compatible"])
        assert digest.hexdigest() == receipt["negative_sha256"]
        assert json.loads(json.dumps(first)) == receipt["first_negative"]
    return sum(r["checked"] for r in counts)


def verify_core_census(columns, matrix, outcomes):
    expected = [list(subset) for n in range(3) for subset in combinations(range(1, 19), n)]
    assert [r["dropped"] for r in outcomes] == expected
    negatives = 0
    for row in outcomes:
        drop = set(row["dropped"])
        ids = [i for i, (n, _, _, _) in enumerate(columns) if n not in drop]
        pivots, _, mismatch = echelon(matrix, ids)
        assert len(pivots) == row["rank"] and mismatch == bool(row["conflict"])
        if mismatch:
            confirm_conflict(matrix, row["conflict"], ids)
            negatives += 1
    return negatives


def verify_controls(packs, sites, columns, frames, dependencies, keys, cells):
    for pack in packs:
        base = pack["supplied"]["ranks"]
        source = pack["supplied"]["source"]
        key = dict(zip(keys, pack["supplied"]["key"]))
        assert all((plain + sum(key[k] * v for k, v in terms)) % FIELD == rank
                   for plain, terms, rank in zip(source, cells, base))
        assert all(source[a] == source[b] for _, _, a, b in columns)
        values = [(base[b] - base[a]) % FIELD for _, _, a, b in columns]
        corrections = incidence(columns, pack["arm"])
        rerendered = base.copy()
        touched = []
        for i, delta in pack["perturbations"]:
            touched.append(i)
            assert 0 < delta < FIELD
            for j, mark in corrections[i]:
                values[j] = (values[j] + mark * delta) % FIELD
            if pack["arm"] == "site":
                rerendered[i] = (rerendered[i] + delta) % FIELD
        assert values == pack["values"] and rerendered == pack["ranks"]
        by_panel = {p: [frames[p]] for p in frames}
        for s, rank in zip(sites, rerendered):
            by_panel[s[0]].append(rank)
        assert set(rerendered) == set(range(FIELD))
        assert all(tape[1] == 66 and all(a != b for a, b in zip(tape, tape[1:]))
                   for tape in by_panel.values())
        _, target, profiles = project(dependencies, values, corrections)
        assert len(set(touched)) == pack["n"]
        assert span_contains(target, [profiles[i] for i in touched])
        assert all(not span_contains(target, [profiles[i] for i in choice])
                   for n in range(pack["n"]) for choice in combinations(profiles, n))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("controls", "eyes"))
    args = parser.parse_args()
    start = perf_counter()
    sites, columns, _, frames, _ = load_csv_geometry()
    ranks = [s[-1] for s in sites]
    keys, cells, matrix, _ = rebuild(sites, columns, ranks, "E", list(range(FIELD)))
    reverse, rank = reverse_dependencies(matrix)
    assert rank + len(reverse) == len(matrix)
    result = {"rank": rank, "independent_dependencies": len(reverse)}
    if args.stage == "controls":
        packs = json.loads((OUTPUT / "robust_controls.json").read_text())["controls"]
        assert len(packs) == 12
        verify_controls(packs, sites, columns, frames, reverse, keys, cells)
        result["supplied_cells"] = len(packs) * len(sites)
    else:
        receipt = json.loads((OUTPUT / "robust_eyes.json").read_text())
        primary = receipt["dependencies"]
        assert len(primary) == len(reverse)
        heads = [row[-1][0] for row in primary]
        assert heads == sorted(set(heads))
        for recipe in primary:
            assert recipe[-1][1] == 1
            assert not any(weighed_sum(matrix, recipe, range(len(matrix)))[:-1])
        rhs = [r[-1] for r in matrix]
        for arm in ("site", "pair"):
            incidences = incidence(columns, arm)
            a = project(primary, rhs, incidences)
            b = project(reverse, rhs, incidences)
            assert len(a[0]) == receipt["menus"][arm]["active_dependencies"]
            result[f"{arm}_menus_checked"] = match_menu(receipt["menus"][arm]["counts"], a, b)
        result["excluded_core_conflicts"] = verify_core_census(columns, matrix, receipt["core_census"])
    result["seconds"] = round(perf_counter() - start, 6)
    (OUTPUT / f"replay_robust_{args.stage}.json").write_text(json.dumps(result, sort_keys=True) + "\n")
    print(result)


if __name__ == "__main__":
    main()
