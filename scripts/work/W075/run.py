"""Run W075's frozen controls and three-chart test from the repository root."""

import argparse
import hashlib
import json
import random
from collections import Counter, defaultdict
from itertools import combinations, combinations_with_replacement, permutations, product
from pathlib import Path
from time import process_time

from charts import add_equalities, color_three, solve_three
from verify import inverse, ordered_pair_certificate, replay


HISTORY = Path("results/passage_map_group_structure_20261029")
RESULTS = Path("results/work/W075")
DOMAIN_SIZES = (22, 20, 21, 22, 20, 25, 25, 25, 27, 23, 30, 25, 25, 25, 28, 25, 25, 27)


def load_eye():
    raw = (HISTORY / "EYE_STRUCTURE.json").read_bytes()
    structure = json.loads(raw)
    assert structure["maps"] == len(DOMAIN_SIZES)
    maps = []
    for index, row in enumerate(structure["map_structure"]):
        assert row["id"] == index
        arrows = [edge for path in row["paths"] for edge in zip(path, path[1:])]
        for cycle in row["cycles"]:
            arrows.extend(zip(cycle, cycle[1:] + cycle[:1]))
        assert len(arrows) == DOMAIN_SIZES[index]
        for side in zip(*arrows):
            assert len(set(side)) == len(arrows) and all(0 <= label < 83 for label in side)
        maps.append(tuple(sorted(arrows)))
    assert len(maps) == len(DOMAIN_SIZES)

    canonical = (HISTORY / "MAPS.json").read_bytes()
    forward = json.loads(canonical)
    assert len(forward) == len(maps)
    for index, (expanded, row) in enumerate(zip(maps, forward)):
        assert row["id"] == index and row["i"] < row["j"]
        assert dict(expanded) == dict(row["arrows"])
        assert len(expanded) == len(row["arrows"])
    hashes = {"EYE_STRUCTURE.json": hashlib.sha256(raw).hexdigest(),
              "MAPS.json": hashlib.sha256(canonical).hexdigest()}
    return maps, hashes


def order_four(deadline):
    """Independent existential oracle: explicitly enumerate all bijections."""
    alphabet = range(4)
    full_permutations = list(permutations(alphabet))
    compatible = defaultdict(int)
    for index, (first, second) in enumerate(product(full_permutations, repeat=2)):
        charts = (tuple(alphabet), first, second)
        invs = [inverse(chart) for chart in charts]
        for source, target in product(range(3), repeat=2):
            full = tuple((x, invs[target][charts[source][x]]) for x in alphabet)
            for length in range(5):
                for partial in combinations(full, length):
                    compatible[partial] |= 1 << index
    partials = sorted(compatible)
    assert len(partials) == 209
    full_maps = [partial for partial in partials if len(partial) == 4]
    counts = {}
    for length, choices in [(0, partials), (1, partials), (2, partials), (3, full_maps)]:
        rows = Counter()
        for maps in combinations_with_replacement(choices, length):
            mask = (1 << 576) - 1
            for arrows in maps:
                mask &= compatible[arrows]
            result = solve_three(4, maps, deadline - process_time())
            assert result["status"] == ("SAT" if mask else "UNSAT"), (maps, result)
            rows[result["status"]] += 1
            if mask:
                rows["replayed_arrows"] += replay(4, maps, result["witness"])
        counts[str(length)] = dict(rows)

    representatives = list(range(12))
    for arrows, pair in [(((0, 0), (1, 1)), (0, 1)), (((2, 0), (3, 1)), (0, 2)),
                         (((2, 2),), (1, 2))]:
        representatives = add_equalities(4, representatives, arrows, pair)
        assert representatives is not None
    assert color_three(4, representatives) is None
    return {"chart_tuples_in_oracle": 576, "partial_injections": len(partials),
            "by_map_count": counts, "collision_free_but_uncolorable": True}


def control_packets():
    rng = random.Random(75083)
    charts = [list(range(83)), rng.sample(range(83), 83), rng.sample(range(83), 83)]
    invs = [inverse(chart) for chart in charts]
    pairs = [(i, j) for i, j in product(range(3), repeat=2) if i != j] * 3
    planted, negative = [], []
    for index, ((i, j), length) in enumerate(zip(pairs, DOMAIN_SIZES)):
        planted.append(tuple((x, invs[j][charts[i][x]]) for x in sorted(rng.sample(range(83), length))))
        negative.append(tuple((x, (x + index + 1) % 83) for x in range(length)))
    return charts, pairs, planted, negative


def full_controls(deadline):
    charts, pairs, planted, negative = control_packets()
    plant_arrows = replay(83, planted, {"charts": charts, "pairs": pairs})
    positive = solve_three(83, planted, deadline - process_time())
    assert positive["status"] == "SAT"
    recovered_arrows = replay(83, planted, positive["witness"])
    assert recovered_arrows == plant_arrows
    rejected = solve_three(83, negative, deadline - process_time())
    assert rejected["status"] == "UNSAT"
    cert = ordered_pair_certificate(negative)
    assert not cert["compatible"] and all(cert["nonidentity"])
    return {"seed": 75083, "positive": positive, "negative": rejected,
            "plant_arrows_replayed": plant_arrows, "recovered_arrows_replayed": recovered_arrows,
            "negative_pair_conflicts": len(cert["conflicts"])}


def save(name, value):
    (RESULTS / name).write_text(json.dumps(value, indent=2) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("controls", "eye"))
    parser.add_argument("--cpu-s", default=60, type=float)
    args = parser.parse_args()
    start = process_time()
    deadline = start + args.cpu_s
    if args.stage == "controls":
        data = {"order_four": order_four(deadline), "order_83": full_controls(deadline)}
        name = "controls.json"
    else:
        controls = json.loads((RESULTS / "controls.json").read_text())
        assert controls["order_83"]["positive"]["status"] == "SAT"
        assert controls["order_83"]["negative"]["status"] == "UNSAT"
        maps, hashes = load_eye()
        result = solve_three(83, maps, deadline - process_time())
        certificate = ordered_pair_certificate(maps)
        if not certificate["compatible"] and all(certificate["nonidentity"]):
            certificate["minimum_charts"] = next(k for k in range(1, len(maps) + 2)
                                                 if k * (k - 1) >= len(maps))
            assert certificate["minimum_charts"] <= 3 or result["status"] != "SAT"
        if result["status"] == "SAT":
            result["replayed_arrows"] = replay(83, maps, result["witness"])
        data = {"input_sha256": hashes, "maps": len(maps), "arrows": sum(map(len, maps)),
                "three_chart_search": result, "ordered_pair_certificate": certificate}
        name = "eye_three.json"
    data["cpu_s"] = process_time() - start
    save(name, data)
    if args.stage == "eye":
        print(result["status"], result["counts"], "ordered pair bound", certificate.get("minimum_charts"))
    else:
        print(data["order_four"], "order 83 controls SAT/UNSAT")
    print(name, f"{data['cpu_s']:.3f} CPU s")


if __name__ == "__main__":
    main()
