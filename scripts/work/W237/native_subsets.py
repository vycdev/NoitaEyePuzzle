"""Re-run the same weight menu with two independent native enumerations."""

from argparse import ArgumentParser
import json
import math
from pathlib import Path
import resource
import subprocess
import time

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "results/work/W237"
BINARY = ROOT / "generated/work_W237/weights_count"


def read(name):
    return json.loads((OUT / f"{name}.json").read_text())


def data(candidates, values, demand):
    lines = [f"{len(candidates)} {len(demand)} 14", " ".join(map(str, demand))]
    lines.extend(" ".join(str(weights[a]) for weights in values) for a in candidates)
    return "\n".join(lines) + "\n"


def evaluate(candidates, values, demand):
    inputs = data(candidates, values, demand)
    result = subprocess.run([str(BINARY)], input=inputs, capture_output=True, text=True, check=True)
    tested = math.comb(len(candidates), 14)
    direct, split = map(int, result.stdout.split())
    assert direct == split
    return tested, direct


def cpu():
    child = resource.getrusage(resource.RUSAGE_CHILDREN)
    return time.process_time() + child.ru_utime + child.ru_stime


def main():
    parser = ArgumentParser()
    parser.add_argument("--utc", required=True, help="UTC from date -u")
    args = parser.parse_args()
    start = cpu()
    small = evaluate(list(range(16)), [[1] * 16, [1] * 12 + [0] * 4], [14, 12])
    assert small == (120, 6)
    eye = read("weights_eye")["strict"]
    checked = read("replay_weights")["rows"][0]["data"]
    assert checked["strict"]["bound"] >= 38
    tight = read("relaxed_tight")["decisions"]["3"]
    replayed = read("replay_tight")["rows"][0]["data"]
    assert len(replayed["weight_cuts"]["3"]) == len(tight["weight_cuts"])
    certs = [eye, *tight["weight_cuts"]]
    values = [cert["weights"] for cert in certs]
    demand = [cert["total"] - 24 * cert["max_strict"] for cert in certs]
    base = values[0]
    ranked = sorted(range(len(base)), key=lambda a: (-base[a], a))
    possible = [a for a in range(len(base))
                if base[a] + sum(base[b] for b in [v for v in ranked if v != a][:13]) >= demand[0]]
    menu, survivors = evaluate(possible, values, demand)
    elapsed = round(cpu() - start, 6)
    receipt = {"utc": args.utc, "eligible_labels": possible, "tested_subsets": menu,
               "weight_conditions": len(certs), "surviving_subsets": survivors,
               "independent_count": survivors, "cpu_seconds": elapsed}
    with (OUT / "weight_subsets_eye.json").open("x", encoding="utf-8") as handle:
        json.dump(receipt, handle, separators=(",", ":"), sort_keys=True)
        handle.write("\n")
    print(receipt, flush=True)


if __name__ == "__main__":
    main()
