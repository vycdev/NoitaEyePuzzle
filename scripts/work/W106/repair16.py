"""Exact placement repair near verified 15-map bipartite witnesses."""

from itertools import product
import json
import random

from capacity import capacity_plant
from proper16 import mirrored_witness, proper_templates, transpose
from run import RESULTS, closure, load_maps, save, solve, utc


def choices_for(witness):
    return {tuple(sorted(pair)): 2 * i + int(pair[0] > pair[1])
            for i, pair in enumerate(witness["pairs"]) if tuple(pair) != (-1, -1)}


def test_control(perturbations, seed, minimum):
    original_subgraph, removed, _ = proper_templates()[perturbations % 2]
    original_parent = tuple(sorted(original_subgraph + (removed,)))
    raw, maps, plant = capacity_plant({"left": 4, "right": 5, "edges": original_parent}, seed)
    mirror, axis = transpose(original_subgraph)
    parent = tuple(sorted(tuple(sorted((axis[a], axis[b]))) for a, b in raw))
    added = tuple(sorted(axis[i] for i in removed))
    supplied = mirrored_witness(maps, plant, axis, parent)
    choices = choices_for(supplied)
    choices[added] = -1
    for edge in random.Random(seed ^ 217).sample(list(mirror), perturbations):
        choices[edge] ^= 1
    result = solve(83, 5, 4, parent, maps, 10, [choices[edge] for edge in parent],
                   repair_radius=perturbations, repair_start=minimum)
    assert result["status"] == "SAT"
    result["changed_placements"] = differences(choices, result["witness"])
    assert len(result["changed_placements"]) <= perturbations
    return {"seed": seed, "reversed": perturbations, "result": result}


def differences(previous, recovered):
    next_choice = choices_for(recovered)
    return [[edge, old, next_choice[edge]] for edge, old in previous.items()
            if old >= 0 and next_choice[edge] != old]


def radius_zero(maps, source, added):
    pairs = [tuple(pair) for pair in source["pairs"]]
    unused = [i for i, pair in enumerate(pairs) if pair == (-1, -1)]
    consistent = 0
    for i, direction in product(unused, (added, added[::-1])):
        tested = pairs.copy()
        tested[i] = direction
        active = [(maps[j], pair) for j, pair in enumerate(tested) if pair != (-1, -1)]
        _, path = closure(83, 9, [row[0] for row in active], [row[1] for row in active])
        consistent += path is None
    return {"trials": 2 * len(unused), "collision_free": consistent}


def main(widen):
    prefix = "repair16_wide" if widen else "repair16"
    minimum, maximum, cap = (5, 7, 60) if widen else (0, 4, 45)
    if widen:
        controls = [test_control(5, 106711, 5)]
        previous = json.loads((RESULTS / "repair16_eye.json").read_text())
        assert len(previous["cases"]) == 2 and all(r["result"]["status"] == "UNSAT" for r in previous["cases"])
    else:
        controls = [test_control(i, 106701 + i, 0) for i in range(4)]
    save(prefix + "_controls", {"cases": controls, "finished": utc()})
    maps, hashes = load_maps()
    report = json.loads((RESULTS / "proper16_eye.json").read_text())
    assert hashes == report["inputs"]
    results = []
    for case in report["cases"]:
        known = case["result"]
        if known["status"] != "SAT":
            continue
        mirror = tuple(map(tuple, case["transposed_edges"]))
        source = known["witness"]
        for pair in known["augment"]["candidates"]:
            added = tuple(pair)
            graph = tuple(sorted(mirror + (added,)))
            original = choices_for(source)
            original[added] = -1
            base = radius_zero(maps, source, added)
            result = solve(83, 5, 4, graph, maps, cap, [original[edge] for edge in graph],
                           repair_radius=maximum, repair_start=minimum)
            assert (result["repair_subsets"][0] == 1) == (minimum == 0)
            if result["status"] == "SAT":
                result["changed_placements"] = differences(original, result["witness"])
                assert len(result["changed_placements"]) == result["repair_radius"]
                assert bool(base["collision_free"]) or result["repair_radius"] > 0
            results.append({"removed": case["removed"], "added": added, "direct_zero_radius": base,
                            "result": result})
            save(prefix + "_eye", {"cases": results, "finished": utc(), "inputs": hashes})
            if result["status"] == "SAT":
                return


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--wide", action="store_true")
    main(parser.parse_args().wide)
