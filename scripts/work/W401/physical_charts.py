"""Finite optical naming menu tested only against exact E dependencies."""

import argparse
import hashlib
import json
from collections import Counter
from itertools import permutations
from time import perf_counter

from geometry import OUTPUT, load_geometry, write_json
from relax import design_matrix, plant
from robust import dependencies


FIELD = 83


def chart_menu():
    digits = [(value // 25, value // 5 % 5, value % 5) for value in range(FIELD)]
    recipes = []
    for alphabet in permutations(range(5)):
        for order in permutations(range(3)):
            code = [sum(weight * alphabet[coord[j]] for weight, j in zip((25, 5, 1), order))
                    for coord in digits]
            sorted_labels = sorted(range(FIELD), key=code.__getitem__)
            chart = [0] * FIELD
            for position, glyph in enumerate(sorted_labels):
                chart[glyph] = position
            recipes.append((alphabet, order, chart))
    return recipes


def normalized(chart):
    scale = pow((chart[1] - chart[0]) % FIELD, -1, FIELD)
    return tuple((rank - chart[0]) * scale % FIELD for rank in chart)


def menu_info(recipes):
    payload = json.dumps(recipes, separators=(",", ":")).encode()
    return {"settings": len(recipes), "distinct_charts": len({tuple(chart) for _, _, chart in recipes}),
            "affine_classes": len({normalized(chart) for _, _, chart in recipes}),
            "sha256": hashlib.sha256(payload).hexdigest()}


def glyph_relations(columns, witnesses, ranks):
    constraints = []
    for number, witness in enumerate(witnesses):
        glyph_weights = Counter()
        for i, multiplier in witness:
            c = columns[i]
            glyph_weights[ranks[c.right]] += multiplier
            glyph_weights[ranks[c.left]] -= multiplier
        terms = [(label, v % FIELD) for label, v in sorted(glyph_weights.items()) if v % FIELD]
        if terms:
            constraints.append((number, terms))
    return constraints


def evaluate(columns, witnesses, ranks, recipes):
    relations = glyph_relations(columns, witnesses, ranks)
    assessed, compatible = [], []
    for index, (_, _, chart) in enumerate(recipes):
        for witness, terms in relations:
            residue = sum(chart[g] * value for g, value in terms) % FIELD
            if residue:
                assessed.append([witness, residue])
                break
        else:
            compatible.append(index)
            assessed.append(None)
    return {"certificates": assessed, "compatible": compatible, "nontrivial_dependencies": len(relations)}


def verify_geometry_alias(geometry):
    endpoints = {i for col in geometry.columns for i in (col.left, col.right)}
    formula = {s.time: s.row_time for i, s in enumerate(geometry.sites) if i in endpoints}
    assert all(geometry.sites[i].row_time == formula[geometry.sites[i].time] ==
               (geometry.sites[i].time + 1) % 26 for i in endpoints)
    return {"registered_body_times": len(formula), "phase_shift": 1, "modulus": 26,
            "endpoints": len(endpoints)}


def calibrate(geometry, witnesses, recipes):
    cases = []
    for i in range(12):
        generating = i * 59
        chart = recipes[generating][2]
        inverse = sorted(range(FIELD), key=chart.__getitem__)
        seed = 40120261600 + i
        pack = plant(geometry, "E", i, seed=seed, lead_rank=chart[66])
        physical = [inverse[v] for v in pack["ranks"]]
        result = evaluate(geometry.columns, witnesses, physical, recipes)
        assert generating in result["compatible"]
        cases.append({"case": i, "seed": seed, "setting": generating, "attempts": pack["attempts"],
                      "source": pack["source"], "key": pack["key"], "physical": physical, "result": result})
    return cases


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("controls", "eyes", "relabels"))
    args = parser.parse_args()
    start = perf_counter()
    geometry = load_geometry()
    recipes = chart_menu()
    _, _, matrix = design_matrix(geometry, "E")
    relations = dependencies(matrix)
    eye = [s.rank for s in geometry.sites]
    result = {"menu": menu_info(recipes)}
    if args.stage == "controls":
        result["cases"] = calibrate(geometry, relations, recipes)
    elif args.stage == "eyes":
        result["scan"] = evaluate(geometry.columns, relations, eye, recipes)
        result["registered_clock_relation"] = verify_geometry_alias(geometry)
    else:
        nulls = json.loads((OUTPUT / "relax_relabels.json").read_text())["controls"]
        result["scans"] = [evaluate(geometry.columns, relations, [pack["mapping"][g] for g in eye], recipes)
                           for pack in nulls]
    result["seconds"] = round(perf_counter() - start, 6)
    path = write_json(f"physical_charts_{args.stage}.json", result)
    print(path, result["menu"], result["seconds"])


if __name__ == "__main__":
    main()
