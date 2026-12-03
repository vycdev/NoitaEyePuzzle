"""Verify the bounded nine-chart search on plants and the saved passages."""

import argparse
import json
import random
import subprocess
from math import comb
from time import process_time

from construct import verify_partial
from repair import merged_layouts
from run import DOMAIN_SIZES, load_eye, save
from seven import GENERATED, planted_maps
from triangles import RESULTS
from verify import replay


def direct_cost(maps, pairs):
    slots = set()
    graph = [[] for _ in range(9 * 83)]
    for (a, b), arrows in zip(pairs, maps):
        assert 0 <= a < 9 and 0 <= b < 9 and a != b
        slot = tuple(sorted((a, b)))
        assert slot not in slots
        slots.add(slot)
        for x, y in arrows:
            i, j = a * 83 + x, b * 83 + y
            graph[i].append(j)
            graph[j].append(i)
    seen = set()
    excess = pressure = 0
    for index in range(len(graph)):
        if index in seen:
            continue
        group = [index]
        seen.add(index)
        for vertex in group:
            for other in graph[vertex]:
                if other not in seen:
                    group.append(other)
                    seen.add(other)
        excess += len(group) - len({v // 83 for v in group})
        pressure += comb(len(group), 2)
    return excess, pressure


def search(maps, starts, bound, seed):
    settings = [f"83 {len(maps)} {len(starts)} {bound} {seed}"]
    for arrows in maps:
        settings += [str(len(arrows))] + [f"{x} {y}" for x, y in arrows]
    for pairs in starts:
        settings += [f"{a} {b}" for a, b in [pair if pair is not None else (-1, -1) for pair in pairs]]
    run = subprocess.run([GENERATED / "anneal"], input="\n".join(settings) + "\n", text=True,
                         check=True, capture_output=True, timeout=bound + 120)
    row = json.loads(run.stdout)
    assert direct_cost(maps, row["best_layout"]) == (row["best_collisions"], row["best_vertex_pairs"])
    if row["status"] == "SAT":
        witness = row["witness"]
        assert verify_partial(83, 9, maps, witness["pairs"]) == len(maps)
        row["replayed_arrows"] = replay(83, maps, witness)
    return {"seed": seed, **row}


def controls():
    rows = []
    for seed in range(75092, 75095):
        rng = random.Random(seed)
        slots = rng.sample([(i, j) for i in range(4) for j in range(4, 9)], len(DOMAIN_SIZES))
        q = [list(range(83))] + [rng.sample(range(83), 83) for _ in range(8)]
        maps, planted = planted_maps(slots, DOMAIN_SIZES, q, rng, shared_colors=False)
        replay(83, maps, planted)
        perturbed = list(planted["pairs"])
        for i in rng.sample(range(len(perturbed)), 3):
            perturbed[i] = perturbed[i][::-1]
        random_slots = rng.sample([(i, j) for i in range(9) for j in range(i + 1, 9)], len(maps))
        starts = [perturbed, [(j, i) if rng.getrandbits(1) else (i, j) for i, j in random_slots]]
        row = search(maps, starts, 15, seed)
        assert row["status"] == "SAT"
        row["perturbed_initial_cost"] = direct_cost(maps, perturbed)
        rows.append(row)
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("controls", "eye"))
    args = parser.parse_args()
    start = process_time()
    if args.stage == "controls":
        rows = controls()
        save("anneal_controls.json", {"rows": rows, "python_cpu_s": process_time() - start})
        print([(row["seed"], row["perturbed_initial_cost"], row["status"], row["cpu_s"]) for row in rows])
        return

    controls_seen = json.loads((RESULTS / "anneal_controls.json").read_text())
    assert len(controls_seen["rows"]) == 3 and all(row["status"] == "SAT" for row in controls_seen["rows"])
    maps, hashes = load_eye()
    prior = json.loads((RESULTS / "construct_eye.json").read_text())["rows"]
    ten = next(row["witness"] for row in prior if row["charts"] == 10 and row["status"] == "SAT")
    assert replay(83, maps, ten) == sum(map(len, maps))
    partial = next(row["deepest_collision_free_assignment"] for row in prior if row["charts"] == 9)
    starts = [pairs for _, pairs in merged_layouts(ten["pairs"])] + [partial]
    result = search(maps, starts, 240, 75091)
    save("anneal_eye.json", {"input_sha256": hashes, "starting_templates": len(starts),
                             **result, "python_cpu_s": process_time() - start})
    print(result["status"], result["best_collisions"], result["evaluations"], f"{result['cpu_s']:.3f} CPU s")


if __name__ == "__main__":
    main()
