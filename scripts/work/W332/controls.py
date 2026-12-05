"""Exhaustive small fields and fresh support-matched F83 controls."""

import itertools
import random
import time
from functools import lru_cache

from replay import ArrowForest, used_labels, verify_witness
from run332 import PRIMITIVE, load_menus, native, save, slope_proof, verify_slope_proof
from orbits import collisions, components_union

SEED = 20261205332
TINY_BUDGET = 180
PLANT_BUDGET = 30


def injections(p, domain):
    return [dict(zip(domain, images)) for images in itertools.permutations(range(p), len(domain))]


def tiny_groups():
    sparse5 = [arrows for size in range(3) for domain in itertools.combinations(range(5), size)
               for arrows in injections(5, domain)]
    yield "F5 all pairs with at most two arrows each", 5, itertools.product(sparse5, repeat=2), 2
    yield "F7 all pairs on the two prescribed domains", 7, itertools.product(
        injections(7, (0, 1)), injections(7, (1, 2))), 2
    yield "F7 all four-arrow injections on the prescribed domain", 7, (
        (arrows,) for arrows in injections(7, (0, 1, 2, 3))), 1


@lru_cache(maxsize=None)
def charts(p, anchors):
    rest = [label for label in range(p) if label not in anchors]
    out = []
    for values in itertools.permutations(range(len(anchors), p)):
        chart = [None] * p
        for value, label in enumerate(anchors):
            chart[label] = value
        for label, value in zip(rest, values):
            chart[label] = value
        out.append(chart)
    return out


@lru_cache(maxsize=None)
def literal_masks(p, anchors, arrows):
    """For each slope return the mask of gauge-normalized bijections that work."""
    masks = [0] * p
    for i, chart in enumerate(charts(p, anchors)):
        for a in range(1, p):
            offsets = {(chart[y] - a * chart[x]) % p for x, y in arrows}
            if len(offsets) <= 1:
                masks[a] |= 1 << i
    return masks


def meet(bits):
    hit = bits[0]
    for other in bits[1:]:
        hit &= other
    return hit


def tiny():
    report = {}
    proof_examples = []
    counts = dict.fromkeys("ICEW", 0)
    for name, p, source, generators in tiny_groups():
        start = time.process_time()
        slopes = list(itertools.product(range(1, p), repeat=generators))
        cases = [dict(enumerate(arrows)) for arrows in source]
        results, cpu = native([(p, maps, slopes, True) for maps in cases], TINY_BUDGET)
        feasible = 0
        checked = 0
        branches_replayed = 0
        for maps, result in zip(cases, results):
            assert result["complete"]
            anchors = tuple(used_labels(maps)[:2])
            masks = [literal_masks(p, anchors, tuple(arrows.items())) for arrows in maps.values()]
            admissible = [meet([legal[a] for legal, a in zip(masks, slope)]) for slope in slopes]
            assert bool(result["witness"]) == any(admissible)
            for i, entry in enumerate(result["ledger"]):
                assert not admissible[i]
                counts[entry[0]] += 1
                if entry[0] == "E":
                    ArrowForest(p, maps).check_rejection(slopes[i], entry, float("inf"))
                    branches_replayed += 1
                    if len(proof_examples) < 8:
                        proof_examples.append({"prime": p, "arrows": maps, "slopes": slopes[i], "entry": entry})
                checked += 1
            if result["witness"]:
                verify_witness(p, maps, result["witness"])
                assert list(slopes[len(result["ledger"])]) == result["witness"]["slopes"]
                feasible += 1
                counts["W"] += 1
            else:
                assert len(result["ledger"]) == len(slopes)
        report[name] = {"cases": len(cases), "feasible": feasible, "excluded": len(cases) - feasible,
                        "negative_slope_calls_checked": checked, "finite_branch_proofs": branches_replayed,
                        "native_cpu_seconds": cpu, "python_cpu_seconds": time.process_time() - start}
    return report, counts, proof_examples


def plant(rng, ids, supports, case):
    naming = list(range(83))
    rng.shuffle(naming)
    common = {0: 1, 1: 1, 4: PRIMITIVE, 5: PRIMITIVE**2 % 83,
              6: pow(PRIMITIVE, 6, 83), 7: pow(PRIMITIVE, 5, 83)}
    common_b = rng.randint(1, 82)
    shared = rng.sample(range(83), 2)
    maps = {}
    slopes = []
    intercepts = []
    for slot, (g, n) in enumerate(zip(ids, supports)):
        if case in (2, 3) or (case in (6, 7) and slot % 2 == 0):
            a, b = 82, rng.randrange(83)
            x = next(x for x in rng.sample(range(83), 83) if (a * x + b) % 83 != x)
            anchors = [x, (a * x + b) % 83]
        else:
            a, b = common[case], common_b
            anchors = shared
        selected = anchors + rng.sample([x for x in range(83) if x not in anchors], n - 2)
        maps[g] = {naming[x]: naming[(a * x + b) % 83] for x in selected}
        slopes.append(a)
        intercepts.append(b)

    coordinates = [naming.index(label) for label in range(83)]
    first, second = used_labels(maps)[:2]
    origin = coordinates[first]
    scale = pow((coordinates[second] - origin) % 83, -1, 83)
    witness = {"coordinates": [scale * (x - origin) % 83 for x in coordinates], "slopes": slopes,
               "intercepts": [scale * ((a - 1) * origin + b) % 83 for a, b in zip(slopes, intercepts)]}
    verify_witness(83, maps, witness)
    return maps, witness


def adversary(rng, ids, supports, cycle_length):
    naming = list(range(83))
    rng.shuffle(naming)
    boundary = 82 - cycle_length
    common = [0, 2]
    maps = {}
    for slot, (g, n) in enumerate(zip(ids, supports)):
        special = cycle_length + 1 if slot == 0 else 0
        candidates = [x for x in range(0, boundary - 1, 2 if slot == 0 else 1) if x not in common]
        selected = common + rng.sample(candidates, n - special - len(common))
        maps[g] = {naming[x]: naming[x + 1] for x in selected}
    maps[ids[0]][naming[boundary]] = naming[boundary]
    vertices = naming[boundary + 1:]
    maps[ids[0]].update(zip(vertices, vertices[1:] + vertices[:1]))
    return maps


def fixed_cycle(length):
    return {0: {0: 0, **{x: x % length + 1 for x in range(1, length + 1)}}}


def large_control(maps, expected, require_no_word=False, planted=None):
    start = time.process_time()
    paths_checked = None
    if require_no_word:
        groups, edges = components_union(83, maps, start + PLANT_BUDGET)
        assert not collisions(83, groups)
        paths_checked = edges
    slopes, paths, factor_sizes = slope_proof(maps, start + PLANT_BUDGET)
    verify_slope_proof(maps, slopes, paths, start + PLANT_BUDGET)
    (result,), cpu = native([(83, maps, slopes, True)], PLANT_BUDGET)
    assert result["complete"] and bool(result["witness"]) == expected
    if planted is not None:
        assert tuple(planted["slopes"]) in slopes
    verified = 0
    if expected:
        verify_witness(83, maps, result["witness"])
    else:
        assert len(result["ledger"]) == len(slopes)
        forest = ArrowForest(83, maps)
        for slope, entry in zip(slopes, result["ledger"]):
            forest.check_rejection(slope, entry, start + PLANT_BUDGET)
            verified += 1
    return {"feasible": expected, "arrow_counts": [len(arrows) for arrows in maps.values()],
            "triple_edges_checked_without_collision": paths_checked, "modular_factor_sizes": factor_sizes,
            "slope_tuples": len(slopes), "counts": result["counts"], "verified_rejections": verified,
            "native_cpu_seconds": cpu, "python_cpu_seconds": time.process_time() - start}


def run_controls():
    tiny_report, counts, examples = tiny()
    print({"tiny_groups": tiny_report, "tiny_counts": counts}, flush=True)
    rng = random.Random(SEED)
    matched = {}
    for name, maps in load_menus().items():
        ids = list(maps)
        supports = [len(arrows) for arrows in maps.values()]
        positive = []
        negative = []
        for case in range(8):
            arrows, witness = plant(rng, ids, supports, case)
            positive.append(large_control(arrows, True, planted=witness))
        for case in range(4):
            length = (3, 5)[case % 2]
            arrows = adversary(rng, ids, supports, length)
            assert list(map(len, arrows.values())) == supports
            negative.append({"cycle_length": length, **large_control(arrows, False, require_no_word=True)})
        matched[name] = {"positive": positive, "negative": negative}
        print({"qualified_matched_profile": name}, flush=True)
    cycles = {length: large_control(fixed_cycle(length), length != 3, require_no_word=True)
              for length in (3, 2, 41)}
    save("controls.json", {"qualified": True, "seed": SEED, "tiny": tiny_report,
                           "tiny_slope_calls_by_kind": counts, "tiny_branch_examples": examples,
                           "matched": matched, "standalone_cycles": cycles})
    print({"qualified": True, "tiny_cases": sum(row["cases"] for row in tiny_report.values()),
           "matched_cases": sum(len(a["positive"]) + len(a["negative"]) for a in matched.values()),
           "standalone_cases": len(cycles)}, flush=True)
