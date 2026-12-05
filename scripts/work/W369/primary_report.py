"""Compare the two implementations and summarize the frozen primary screen."""

import csv
import hashlib
import json
import math
from pathlib import Path
import statistics
import sys


NAMES = ("shared mixture", "fixed law", "equal weight")
INTS = ("repeat", "larger", "ties", "max_repeat", "at_max", "moved_cells")
FLOATS = ("log_p_slow", "log_p_fast", "log_p_fixed", "log_lr")


def read_table(path):
    with open(path, newline="") as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


def fraction(rows, predicate):
    return sum(map(predicate, rows))


def wilson(successes, n):
    z = 1.959963984540054
    estimate = successes / n
    denominator = 1 + z * z / n
    center = (estimate + z * z / (2 * n)) / denominator
    half_width = z * math.sqrt(estimate * (1 - estimate) / n + z * z / (4 * n * n)) / denominator
    return [max(0.0, center - half_width), min(1.0, center + half_width)]


def repeat_call(row):
    return 1 + int(row["larger"]) + int(row["ties"]) <= 10


def describe(rows, cutoff):
    def forward(row):
        return float(row["log_lr"]) > cutoff

    n = len(rows)
    hits_f = fraction(rows, forward)
    hits_r = fraction(rows, repeat_call)
    only_f = fraction(rows, lambda row: forward(row) and not repeat_call(row))
    only_r = fraction(rows, lambda row: repeat_call(row) and not forward(row))
    return {
        "n": n,
        "forward_calls": hits_f,
        "forward_rate_interval": wilson(hits_f, n),
        "repeat_calls": hits_r,
        "repeat_rate_interval": wilson(hits_r, n),
        "forward_only": only_f,
        "repeat_only": only_r,
        "difference": only_f - only_r,
        "both": hits_f - only_f,
        "range_log_lr": [min(float(row["log_lr"]) for row in rows), max(float(row["log_lr"]) for row in rows)],
        "mean_repeat_p": statistics.mean((1 + int(row["larger"]) + int(row["ties"])) / 200 for row in rows),
        "median_repeat_p": statistics.median((1 + int(row["larger"]) + int(row["ties"])) / 200 for row in rows),
        "repeat_hist": {k: fraction(rows, lambda row: int(row["repeat"]) == k) for k in range(1, 9)},
        "ties_median": statistics.median(int(row["ties"]) for row in rows),
        "no_attainable_repeat_call": fraction(rows, lambda row: int(row["at_max"]) > 10),
        "mean_suffix_movement": statistics.mean(int(row["moved_cells"]) / (811 * 199) for row in rows),
        "range_suffix_movement": [
            min(int(row["moved_cells"]) / (811 * 199) for row in rows),
            max(int(row["moved_cells"]) / (811 * 199) for row in rows),
        ],
        "coverage_rejections": sum(int(row["attempts"]) - 1 for row in rows),
    }


def main():
    primary, replay, packet_binary, output = sys.argv[1:]
    rows = read_table(primary)
    second = read_table(replay)
    assert len(rows) == len(second) == 288
    error = 0
    for original, rebuilt in zip(rows, second):
        assert all(original[key] == rebuilt[key] for key in INTS), (original, rebuilt)
        error = max(error, *(abs(float(original[key]) - float(rebuilt[key])) for key in FLOATS))
    assert error <= 1e-10, error

    fixed_cal = [float(row["log_lr"]) for row in rows if row["arm"] == "1" and row["phase"] == "0"]
    assert len(fixed_cal) == 32
    cutoff = sorted(fixed_cal)[30]
    groups = {}
    for arm, name in enumerate(NAMES):
        for phase in (0, 1):
            subset = [row for row in rows if row["arm"] == str(arm) and row["phase"] == str(phase)]
            assert set(int(row["index"]) for row in subset) == set(range(32 if phase == 0 else 64))
            groups[f"{name}/{['calibration', 'holdout'][phase]}"] = describe(subset, cutoff)

    mix = [row for row in rows if row["arm"] == "0" and row["phase"] == "1"]
    physical = Path(packet_binary)
    assert physical.stat().st_size == 1036 * 288 * 200
    hasher = hashlib.sha256()
    with physical.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            hasher.update(block)
    sha256 = hasher.hexdigest()
    fixed_results = groups["fixed law/holdout"]
    passed = (fixed_results["forward_calls"] <= 4 and fixed_results["repeat_calls"] <= 4
              and groups["shared mixture/holdout"]["difference"] >= 20)
    output_data = {
        "pass": passed,
        "log_lr_cutoff": cutoff,
        "replay_max_difference": error,
        "surrogates": 288 * 199,
        "verified_panels": 288 * 200 * 9,
        "bulk": {"bytes": physical.stat().st_size, "sha256": sha256},
        "groups": groups,
        "heldout_mixture_components": {
            name: describe([row for row in mix if row["component"] == str(i)], cutoff)
            for i, name in enumerate(("slow", "fast"))
        },
    }
    Path(output).write_text(json.dumps(output_data, indent=2) + "\n")


if __name__ == "__main__":
    main()
