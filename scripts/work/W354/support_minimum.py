"""Reproduce the exact chart-free support minima and split-product checks."""

import json
import os
import random
import resource
import subprocess
import time
from itertools import product
from pathlib import Path

from cardinality import raw_peak, regenerate_plant
from screen import BULK, PERIODS, RESULTS, inputs, matched_packet, set_cpu_limit, utc, write_receipt

SEED = 202612053544
BUDGET = 400
SOURCE = Path(__file__).with_suffix(".cpp")
EXE = BULK / "support_minimum"
FLAGS = ["-std=c++17", "-O3", "-Wall", "-Wextra", "-Wpedantic"]


def total_cpu():
    own = resource.getrusage(resource.RUSAGE_SELF)
    children = resource.getrusage(resource.RUSAGE_CHILDREN)
    return own.ru_utime + own.ru_stime + children.ru_utime + children.ru_stime


def run_child(command, start_cpu, data=None, budget=BUDGET):
    remaining = int(budget - (total_cpu() - start_cpu))
    if remaining <= 0:
        raise TimeoutError("chart-free support CPU budget reached")

    def limit_child():
        _, inherited_hard = resource.getrlimit(resource.RLIMIT_CPU)
        if inherited_hard != resource.RLIM_INFINITY:
            limit = min(remaining, inherited_hard)
        else:
            limit = remaining
        resource.setrlimit(resource.RLIMIT_CPU, (limit, limit))

    child_env = dict(os.environ, TMPDIR=str(BULK))
    return subprocess.run(command, input=data, text=True, capture_output=True,
                          check=True, env=child_env, preexec_fn=limit_child)


def native(mode, cases, caps, start_cpu):
    packet = [str(len(cases))]
    for (period, tapes), cap in zip(cases, caps):
        packet.append(f"{period} {len(tapes)} {cap}")
        packet.extend(" ".join(map(str, (len(tape), *tape))) for tape in tapes)
    output = run_child([str(EXE), mode], start_cpu, "\n".join(packet) + "\n")
    rows = [list(map(int, row.split())) for row in output.stdout.splitlines()]
    assert len(rows) == len(cases)
    return rows


def check_menu(primary, physical, start_cpu):
    assert len(primary) == len(physical)
    optima = native("optimize", primary, [0] * len(primary), start_cpu)
    replays = native("replay", physical, [row[1] for row in optima], start_cpu)
    receipt = []
    for (period, tapes), opt, replay in zip(physical, optima, replays):
        common, minimum, prefix_checks, pruned, improved, *starts = opt
        passed, visited, domain, *split_starts = replay
        assert passed == 1
        assert len(starts) == len(split_starts) == len(tapes)
        assert starts[0] == split_starts[0] == 0
        assert all(0 <= start < period for start in starts + split_starts)
        assert domain == period ** (len(tapes) - 1) == visited == pruned + improved
        assert raw_peak(tapes, period, (0,) * len(tapes)) == common
        assert raw_peak(tapes, period, starts) == raw_peak(tapes, period, split_starts) == minimum
        receipt.append({
            "period": period, "common": common, "independent": minimum, "starts": starts,
            "split_witness": split_starts, "tuple_count": visited,
            "prefix_checks": prefix_checks, "pruned_tuples": pruned, "record_improvements": improved,
        })
    return receipt


def qualify_tiny(start_cpu):
    rng = random.Random(SEED)
    cases = []
    for _ in range(192):
        palette = rng.randrange(2, 8)
        period = rng.randrange(2, 5)
        tapes = [tuple(rng.randrange(palette) for _ in range(rng.randrange(1, 9)))
                 for _ in range(rng.randrange(2, 6))]
        cases.append((period, tapes))
    results = check_menu(cases, cases, start_cpu)
    enumerated = 0
    for (period, tapes), row in zip(cases, results):
        all_starts = product(range(period), repeat=len(tapes) - 1)
        peaks = [raw_peak(tapes, period, (0, *starts)) for starts in all_starts]
        assert min(peaks) == row["independent"] and peaks[0] == row["common"]
        enumerated += len(peaks)
    return enumerated


def qualify_plants(main, start_cpu):
    cases = [(row["period"], regenerate_plant(row)) for row in main["plants"]]
    optima = check_menu(cases, cases, start_cpu)
    for (period, tapes), planted, optimum in zip(cases, main["plants"], optima):
        assert raw_peak(tapes, period, planted["planted_origins"]) <= planted["width"]
        assert optimum["independent"] <= planted["width"]
    return optima


def full_menu(tapes):
    return [(period, tapes) for period in PERIODS]


def main():
    started = utc()
    start_cpu = total_cpu()
    wall_start = time.monotonic()
    set_cpu_limit(BUDGET)
    main_receipt = json.loads((RESULTS / "main.json").read_text())
    cardinality = json.loads((RESULTS / "cardinality.json").read_text())
    assert all(row["first_exclusion"] is not None for row in cardinality["eye"])
    try:
        assert not EXE.exists()
        build = run_child(["c++", *FLAGS, str(SOURCE), "-o", str(EXE)], start_cpu)
        assert not build.stderr
        tiny = qualify_tiny(start_cpu)
        plants = qualify_plants(main_receipt, start_cpu)
        print(f"{utc()} support optima qualified on {tiny} tiny tuples and {len(plants)} plants",
              flush=True)

        tapes, physical, _, hashes, _ = inputs()
        assert hashes == main_receipt["inputs"]
        controls = []
        for control in cardinality["histogram_controls"][:2]:
            seed = control["seed"]
            sample, attempts = matched_packet("histogram", tapes, seed)
            assert attempts == control["attempts"]
            table = check_menu(full_menu(sample), full_menu(sample), start_cpu)
            controls.append({"seed": seed, "attempts": attempts, "table": table})
        eye = check_menu(full_menu(tapes), full_menu(physical), start_cpu)
        assert all(row["independent"] > 30 for row in eye)
        result = {
            "started_utc": started, "finished_utc": utc(),
            "cpu_seconds": total_cpu() - start_cpu,
            "wall_seconds": time.monotonic() - wall_start,
            "seed": SEED, "budget_cpu": BUDGET, "compiler_flags": FLAGS,
            "tiny_cases": 192, "literal_tiny_tuples": tiny, "plants": plants,
            "matched_histogram_controls": controls, "eye": eye,
        }
        print(write_receipt("support_minimum.json", result), flush=True)
        for row in eye:
            print(row["period"], row["common"], row["independent"], row["tuple_count"])
        print(f"{result['cpu_seconds']:.3f} CPU s / {result['wall_seconds']:.3f} wall s")
    finally:
        EXE.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
