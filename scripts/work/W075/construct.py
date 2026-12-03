"""Run the bounded chart construction and independently replay its outputs."""

import argparse
import json
import random
import subprocess
from time import process_time

from run import DOMAIN_SIZES, load_eye, save
from seven import GENERATED, planted_maps
from triangles import RESULTS
from verify import replay


def verify_partial(size, chart_count, maps, placement):
    adjacency = [[] for _ in range(size * chart_count)]
    used_slots = set()
    for arrows, pair in zip(maps, placement):
        if pair is None:
            continue
        i, j = pair
        assert 0 <= i < chart_count and 0 <= j < chart_count and i != j
        slot = tuple(sorted(pair))
        assert slot not in used_slots
        used_slots.add(slot)
        for x, y in arrows:
            a, b = size * i + x, size * j + y
            adjacency[a].append(b)
            adjacency[b].append(a)
    seen = set()
    for start in range(size * chart_count):
        if start in seen:
            continue
        pending = [start]
        seen.add(start)
        charts = set()
        while pending:
            node = pending.pop()
            chart = node // size
            assert chart not in charts
            charts.add(chart)
            for other in adjacency[node]:
                if other not in seen:
                    seen.add(other)
                    pending.append(other)
    return len(used_slots)


def native(k, maps, budget, anchors=None):
    seed = 75086 + k
    lines = [f"83 {k} {len(maps)} {budget} {seed}"]
    for arrows in maps:
        lines += [str(len(arrows))] + [f"{x} {y}" for x, y in arrows]
    if anchors is not None:
        lines += [f"{a} {b}" for a, b in [pair if pair is not None else (-1, -1) for pair in anchors]]
    completed = subprocess.run([GENERATED / "construct"], input="\n".join(lines) + "\n", text=True,
                               capture_output=True, check=True, timeout=budget + 90)
    result = json.loads(completed.stdout)
    assert verify_partial(83, k, maps, result["deepest_collision_free_assignment"]) == result["depth"]
    if result["status"] == "SAT":
        assert len(result["witness"]["charts"]) == k
        assert verify_partial(83, k, maps, result["witness"]["pairs"]) == len(maps)
        if anchors is not None:
            assert all(pair is None or list(pair) == actual
                       for pair, actual in zip(anchors, result["witness"]["pairs"]))
        result["replayed_arrows"] = replay(83, maps, result["witness"])
    return {"charts": k, "seed": seed, **result}


def constructive_plant(k):
    rng = random.Random(75086 + k)
    charts = [list(range(83))] + [rng.sample(range(83), 83) for _ in range(k - 1)]
    slots = rng.sample([(i, j) for i in range(k // 2) for j in range(k // 2, k)], len(DOMAIN_SIZES))
    return planted_maps(slots, DOMAIN_SIZES, charts, rng, shared_colors=k == 9)


def anchored(start):
    controls = json.loads((RESULTS / "construct_controls.json").read_text())
    positive = next(row["witness"] for row in controls["rows"] if row["charts"] == 12 and row["status"] == "SAT")
    maps, _ = constructive_plant(12)
    replay(83, maps, positive)
    prefix = positive["pairs"][:12]
    renamed = {chart: new for new, chart in enumerate(sorted(set(x for pair in prefix for x in pair)))}
    fixed = [tuple(renamed[x] for x in pair) for pair in prefix] + [None] * (len(maps) - len(prefix))
    control = native(12, maps, 15, anchors=fixed)
    assert control["status"] == "SAT"
    print("Anchored control", control["status"], control["replayed_arrows"], control["cpu_s"], flush=True)

    maps, hashes = load_eye()
    clique = json.loads((RESULTS / "four_chart_cliques.json").read_text())["rows"]
    chosen = next(row for row in clique if row["status"] == "SAT")
    anchors = [None] * len(maps)
    for index, pair in zip(chosen["maps"], chosen["witness"]["pairs"]):
        anchors[index] = pair
    result = native(9, maps, 180, anchors=anchors)
    save("anchored_nine.json", {"input_sha256": hashes, "fixed_pairs": anchors, "control": control,
                               "eye": result, "python_cpu_s": process_time() - start})
    print("Anchored Eye", result["status"], result["depth"], result["nodes"], result["cpu_s"], flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("controls", "eye", "anchored"))
    args = parser.parse_args()
    start = process_time()
    if args.stage == "anchored":
        anchored(start)
        return
    rows = []
    if args.stage == "controls":
        for k in (9, 12):
            maps, planted = constructive_plant(k)
            replay(83, maps, planted)
            result = native(k, maps, 30)
            rows.append(result)
            print(k, result["status"], result["depth"], result["cpu_s"], flush=True)
        save("construct_controls.json", {"rows": rows, "python_cpu_s": process_time() - start})
        assert any(row["status"] == "SAT" for row in rows)
        return

    controls = json.loads((RESULTS / "construct_controls.json").read_text())
    assert any(row["status"] == "SAT" for row in controls["rows"])
    maps, hashes = load_eye()
    for k in range(9, 14):
        result = native(k, maps, 60)
        rows.append(result)
        save("construct_eye.json", {"input_sha256": hashes, "rows": rows, "python_cpu_s": process_time() - start})
        print(k, result["status"], f"depth={result['depth']}", f"leaves={result['leaves']}",
              f"CPU={result['cpu_s']:.3f}s", flush=True)
        if result["status"] == "SAT":
            break


if __name__ == "__main__":
    main()
