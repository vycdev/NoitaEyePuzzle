"""Attainable randomization ranks when weaker charts hold coverage fixed."""
from fractions import Fraction
from itertools import combinations, product
from math import prod
from time import perf_counter

import coverage
import replay
import seam_transfer as main


def build_routes(bodies, rows, tapes, physical, independent):
    alternatives = {}
    for width in range(1, 13):
        for tolerance in range(4):
            a = main.geometry(bodies, rows, width, tolerance)
            b = replay.sites_at(physical, independent, width, tolerance)
            reference = {s.key: s for s in b if s.split != "crossed"}
            for split in ("train", "held"):
                settings = [s for s in a if s.passage.split == split]
                alternative = [s for s in b if s.split == split]
                assert [s.key for s in settings] == [s.key for s in alternative]
                mapped = {}
                for s in settings:
                    profiles = {}
                    oracle = reference[s.key]
                    assert s.shifts == oracle.shifts
                    for shift in s.shifts:
                        ours = coverage.primary_support(bodies, s, width, 1, shift)
                        other = coverage.direct_certificate(tapes, oracle, width, 1, shift)[0]
                        assert ours == other
                        profiles[shift] = ours
                    mapped[s.key] = profiles
                alternatives[width, tolerance, split] = (settings, alternative, mapped)
    return alternatives


def distinct_components(settings, groups, defaults, train_only=False):
    if train_only:
        return bool({s.passage.name for s in settings if all(defaults[s.key][0])})
    eligible = [
        {s.passage.name for s in block if s.passage.split == "held" and all(defaults[s.key][0])}
        for block, _ in groups
    ]
    return any(a != b for x, y in combinations(eligible, 2) for a, b in product(x, y))


def same_cover(items, observed, project):
    return [project(x) for x in items] == [project(x) for x in observed]


def block_counts(groups, mapped):
    counts = []
    for group, menu in groups:
        exact, same_eligibility = [], []
        native = [mapped[s.key][0] for s in group]
        for shift in menu:
            moved = [mapped[s.key][shift] for s in group]
            if same_cover(moved, native, all):
                same_eligibility.append(shift)
            if moved == native:
                exact.append(shift)
        counts.append({"settings": [s.key for s in group], "all": menu,
                       "matching_eligibility": same_eligibility, "matching_counts": exact})
    return counts


def direct_counts(settings, groups, mapped):
    native = tuple(mapped[s.key][0] for s in settings)
    choices = [tuple((members, shift) for shift in menu) for members, menu in groups]
    geometry = eligibility = count_vectors = 0
    for selection in product(*choices):
        found = [None] * len(settings)
        for indices, shift in selection:
            for i in indices:
                found[i] = mapped[settings[i].key][shift]
        geometry += 1
        eligibility += same_cover(found, native, all)
        count_vectors += tuple(found) == native
    return geometry, eligibility, count_vectors


def run():
    start = perf_counter()
    bodies = main.load_eye()
    rows = main.read_atlas()
    tapes, physical, independent = replay.independent_inputs()
    routes = build_routes(bodies, rows, tapes, physical, independent)
    output = []
    comparisons = 0
    for wt, wh, tolerance in product(range(1, 13), range(1, 13), range(4)):
        training, alt_train, tm = routes[wt, tolerance, "train"]
        held, alt_held, hm = routes[wh, tolerance, "held"]
        active, reference = training + held, alt_train + alt_held
        groups = main.components(active)
        merged = {**tm, **hm}
        comparisons += 1
        if not (distinct_components(training, groups, merged, train_only=True)
                and distinct_components(active, groups, merged)):
            continue
        block = block_counts(groups, merged)
        counts = tuple(prod(len(item[key]) for item in block)
                       for key in ("all", "matching_eligibility", "matching_counts"))
        independent_groups = replay.seam_components(reference)
        assert direct_counts(reference, independent_groups, merged) == counts
        assert counts[0] >= counts[1] >= counts[2] >= 1
        output.append({
            "training_width": wt, "held_width": wh, "tolerance": tolerance,
            "counts_geometry_eligibility_counts": counts,
            "floors_geometry_eligibility_counts": list(map(str, (Fraction(1, n) for n in counts))),
            "scorable_native": {split: [s.key for s in items if all(merged[s.key][0])]
                                for split, items in (("train", training), ("held", held))},
            "blocks": block,
        })
    summary = {"designs": comparisons, "viable_coverage": len(output),
               "can_reach_05_geometry_only": sum(v["counts_geometry_eligibility_counts"][0] >= 20
                                                for v in output),
               "can_reach_05_same_eligibility": sum(v["counts_geometry_eligibility_counts"][1] >= 20
                                                   for v in output),
               "can_reach_05_same_counts": sum(v["counts_geometry_eligibility_counts"][2] >= 20
                                              for v in output)}
    main.write("displacement_floor.json", {"summary": summary, "retained": output,
                                           "seconds": perf_counter() - start, "finished_utc": main.utc()})
    print(summary)


if __name__ == "__main__":
    run()
