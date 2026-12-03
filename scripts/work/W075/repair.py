"""Replay controls and repair the verified ten-chart Eye layout."""

import argparse
import json
import random
import subprocess
from collections import Counter
from itertools import combinations
from time import process_time

from construct import verify_partial
from run import DOMAIN_SIZES, load_eye, save
from seven import GENERATED, planted_maps
from triangles import RESULTS
from verify import replay


def merged_layouts(pairs):
    for keep, delete in combinations(range(10), 2):
        def compact(chart):
            if chart == delete:
                return keep
            return chart - (chart > delete)
        yield (keep, delete), [(compact(i), compact(j)) for i, j in pairs]


def native_candidates(maps, candidates, radius, cpu_s):
    lines = [f"83 {len(maps)} {radius} {len(candidates)} {cpu_s}"]
    for arrows in maps:
        lines += [str(len(arrows))] + [f"{x} {y}" for x, y in arrows]
    lines.extend(f"{a} {b}" for _, slots in candidates for a, b in slots)
    completed = subprocess.run([GENERATED / "repair"], input="\n".join(lines) + "\n", text=True,
                               capture_output=True, check=True, timeout=cpu_s + 120)
    result = json.loads(completed.stdout)
    if result["status"] == "SAT":
        witness = result["witness"]
        assert len(witness["charts"]) == 9
        assert verify_partial(83, 9, maps, witness["pairs"]) == len(maps)
        result["replayed_arrows"] = replay(83, maps, witness)
        merge, template = candidates[result["active_merge"]]
        changed = sum(list(old) != current for old, current in zip(template, witness["pairs"]))
        assert changed <= result["active_radius"] <= radius
        result["merged_charts"] = merge
        result["changed_assignments"] = changed
    return result


def native(maps, pairs, radius, cpu_s):
    return native_candidates(maps, list(merged_layouts(pairs)), radius, cpu_s)


def control(faults):
    seed = 75087 + faults
    rng = random.Random(seed)
    slots = rng.sample([(i, j) for i in range(4) for j in range(4, 9)], len(DOMAIN_SIZES))
    q = [list(range(83))] + [rng.sample(range(83), 83) for _ in range(8)]
    maps, planted = planted_maps(slots, DOMAIN_SIZES, q, rng, shared_colors=False)
    replay(83, maps, planted)
    degree = Counter(chart for pair in planted["pairs"] for chart in pair)
    split = min(degree, key=lambda chart: (-degree[chart], chart))
    pairs = list(planted["pairs"])
    incident = [i for i, (a, b) in enumerate(pairs) if split in (a, b)]
    for index in incident[::2]:
        pairs[index] = tuple(9 if c == split else c for c in pairs[index])
    for index in rng.sample(range(len(pairs)), faults):
        pairs[index] = pairs[index][::-1]
    result = native(maps, pairs, faults, 15)
    assert result["status"] == "SAT"
    return {"seed": seed, "split_chart": split, "perturbed": faults, **result}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("controls", "eye", "annealed"))
    args = parser.parse_args()
    start = process_time()
    if args.stage == "controls":
        rows = [control(faults) for faults in range(4)]
        save("repair_controls.json", {"rows": rows, "python_cpu_s": process_time() - start})
        print([(row["perturbed"], row["status"], row["changed_assignments"], row["cpu_s"]) for row in rows])
        return

    controls = json.loads((RESULTS / "repair_controls.json").read_text())
    assert len(controls["rows"]) == 4 and all(row["status"] == "SAT" for row in controls["rows"])
    maps, hashes = load_eye()
    if args.stage == "annealed":
        template = json.loads((RESULTS / "anneal_eye.json").read_text())["best_layout"]
        row = native_candidates(maps, [(None, template)], 10, 180)
        row.update(input_sha256=hashes, starting_layout=template, python_cpu_s=process_time() - start)
        save("repair_annealed.json", row)
        print(row["status"], row["completed_radius"], row["active_radius"],
              row["subsets"], f"{row['cpu_s']:.3f} CPU s")
        return
    construction = json.loads((RESULTS / "construct_eye.json").read_text())
    witness = next(row["witness"] for row in construction["rows"] if row["charts"] == 10 and row["status"] == "SAT")
    assert replay(83, maps, witness) == sum(map(len, maps))
    result = native(maps, witness["pairs"], 6, 240)
    save("repair_eye.json", {"input_sha256": hashes, "ten_chart_pairs": witness["pairs"],
                             **result, "python_cpu_s": process_time() - start})
    print(result["status"], result["completed_radius"], result["active_radius"], result["active_merge"],
          result["subsets"], f"{result['cpu_s']:.3f} CPU s")


if __name__ == "__main__":
    main()
