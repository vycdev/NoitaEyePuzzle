"""Run the independent compiled cover with physical replay in every terminal."""

import argparse
from collections import Counter
from itertools import combinations_with_replacement, product
import json
from math import prod
import os
import random
import subprocess
import time

from phase_breaks import physical_cohort, physical_graphs
from screen import ROOT, SEED, read_input, save, utc

BULK = ROOT / "generated/work_W068"
EXECUTABLE = BULK / "fast_phase"
SOURCE = ROOT / "scripts/work/W068/fast_phase.cpp"
CAP_SECONDS = 300
MENUS = ("third", "twoquarter")
ORIENTED = "oriented_half"


def representatives(menu):
    if menu == ORIENTED:
        return list(range(8))
    if menu == "third":
        return list(range(6))
    pairs = tuple(combinations_with_replacement(range(4), 2))
    result = []
    for first, last in pairs:
        weak = (first, last)
        if first == last:
            weak = (2, 3) if first == 3 else (first, first + 1)
        result.extend(2 * pairs.index(weak) + parity for parity in (0, 1))
    return result


def run(bodies, graphs, labels, menu, threshold):
    width = {"third": 3, "twoquarter": 4, ORIENTED: 8}[menu]
    packet = [len(bodies), len(labels), width, threshold, CAP_SECONDS]
    for raw, options in zip(bodies, graphs):
        packet.extend([len(raw), *raw])
        for option in options:
            packet.append(len(option))
            for left, right in option:
                packet.extend((left, right))
    output = subprocess.check_output([EXECUTABLE], input=" ".join(map(str, packet)), text=True, cwd=ROOT)
    summary = {}
    histogram = {}
    for line in output.splitlines():
        field, value, *extra = line.split()
        if field == "unresolved":
            if int(extra[0]):
                histogram[int(value)] = int(extra[0])
        else:
            summary[field] = int(value)
    return {**summary, "unresolved_cohorts": histogram}


def input_graphs(bodies, labels, menu):
    if menu != ORIENTED:
        return physical_graphs(bodies, labels, menu)
    forwards = physical_graphs(bodies, labels, "half")
    backwards = physical_graphs(tuple(body[::-1] for body in bodies), labels, "half")
    return [forward + backward for forward, backward in zip(forwards, backwards)]


def controls(menus):
    seed = SEED + (7 if ORIENTED in menus else 4)
    rng = random.Random(seed)
    labels = tuple(range(5))
    checked = 0
    for _ in range(8):
        bodies = [tuple(rng.choice(labels) for _ in range(rng.randrange(12, 21))) for _ in range(3)]
        for menu in menus:
            graphs = input_graphs(bodies, labels, menu)
            result = run(bodies, graphs, labels, menu, 3)
            options = Counter(representatives(menu))
            by_size = Counter()
            for case in product(options, repeat=len(bodies)):
                size = len(physical_cohort(graphs, labels, case))
                by_size[size] += prod(options[choice] for choice in case)
                checked += 1
            assert result["width5"] == sum(n for size, n in by_size.items() if size >= 3)
            assert result["width34"] == sum(n for size, n in by_size.items() if size >= 2)
            assert result["unresolved_cohorts"] == {size: n for size, n in by_size.items() if size < 3}
            assert result["cap"] == 0
    return {"seed": seed, "physical_tiny_full_choices": checked}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("breaks", "oriented"), nargs="?", default="breaks")
    stage = parser.parse_args().stage
    menus = (ORIENTED,) if stage == "oriented" else MENUS
    start = utc()
    begin = time.perf_counter()
    env = dict(os.environ, TMPDIR=str(BULK))
    subprocess.run(["clang++", "-std=c++17", "-O3", str(SOURCE), "-o", str(EXECUTABLE)],
                   cwd=ROOT, env=env, check=True)
    control_report = controls(menus)
    print(json.dumps(control_report), flush=True)
    bodies, physical = read_input()
    labels = tuple(range(83))
    results = {}
    for menu in menus:
        clock = time.perf_counter()
        summary = run(bodies, input_graphs(physical, labels, menu), labels, menu, 31)
        results[menu] = {"seconds": time.perf_counter() - clock, **summary}
        print(json.dumps({menu: results[menu]}, sort_keys=True), flush=True)
        if menu == "third" and summary["width5"] == summary["plan"]:
            break
    name = "oriented_phase.json" if stage == "oriented" else "fast_phase.json"
    save(name, {"start_utc": start, "end_utc": utc(), "wall_seconds": time.perf_counter() - begin,
                "cap_seconds_per_menu": CAP_SECONDS, "controls": control_report, "results": results})


if __name__ == "__main__":
    main()
