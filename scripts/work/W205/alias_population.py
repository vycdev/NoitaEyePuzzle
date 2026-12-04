"""Replay the exact four-pair calibration risks over the entire affine menu."""

import argparse
import hashlib
import math
import os
import resource
import subprocess
import time
from fractions import Fraction
from pathlib import Path

from atlas import pair_catalog
from common import KNOWN, codes, file_pin, load, save, verified_menu
from datasets import ENDPOINTS, WITNESSES, reference_cases
from study import BULK, NOTE, RESULTS, pins


SOURCE = Path(__file__).with_suffix(".cpp")


def write_array(out, values):
    out.write(" ".join(map(str, values)) + "\n")


def make_input(path, menu, cases, verse, choices):
    with path.open("x", encoding="ascii") as out:
        write_array(out, [len(menu)])
        for case in cases:
            horizon = case["horizon"]
            write_array(out, [horizon])
            for name in ("actual", "wrong"):
                write_array(out, codes(case[name][:horizon]))
        for options in choices:
            write_array(out, [len(options)])
            for start in options:
                write_array(out, codes(verse[start:start + KNOWN]))
        for schedule in menu:
            write_array(out, schedule)


def ratio(numerator, denominator):
    f = Fraction(numerator, denominator)
    return [f.numerator, f.denominator]


def work():
    measured = resource.getrusage(resource.RUSAGE_CHILDREN)
    return measured.ru_utime + measured.ru_stime


def count(path, cases, menu, pools, atlas, transfer):
    total = math.prod(len(pool) for pool in pools)
    evidence = {row["case"]: row for row in atlas["records"]}
    summaries = []
    for case in cases:
        idx = case["index"]
        row = evidence[idx]
        assert row["horizon"] == case["horizon"]
        samples = {tuple(sample["schedule"]): sample for sample in row["schedules"]}
        summaries.append({"case": idx, "horizon": case["horizon"], "exact_samples": samples,
                          "verified": 0, "intrinsic": 0, "nonzero": 0,
                          "value_sum": 0, "maximum_numerator": 0, "maximum_schedule": None,
                          "original_numerator": None})
    lines = 0
    with path.open(encoding="ascii") as frozen:
        for line in frozen:
            columns = list(map(int, line.split()))
            assert len(columns) == 1 + 9 * len(cases) and columns[0] == lines
            schedule = menu[lines]
            for j, (case, item) in enumerate(zip(cases, summaries)):
                support_size, *seen = columns[1 + 9 * j:1 + 9 * (j + 1)]
                assert all(0 <= n <= len(pool) for n, pool in zip(seen, pools))
                assert support_size < 0 or 2 <= support_size <= 83
                numerator = math.prod(seen) if support_size >= 0 else 0
                item["intrinsic"] += support_size >= 0
                item["nonzero"] += numerator > 0
                item["value_sum"] += numerator
                if numerator > item["maximum_numerator"]:
                    item["maximum_numerator"] = numerator
                    item["maximum_schedule"] = schedule
                if schedule in item["exact_samples"]:
                    sample = item["exact_samples"][schedule]
                    assert support_size == sample["support_size"]
                    assert ratio(numerator, total) == sample["probability_ratio"]
                    item["verified"] += 1
                if schedule == case["planted"]:
                    old = transfer["prepare"]["conditional_design"][str(case["index"])]
                    assert ratio(numerator, total) == old["probability_ratio"]
                    item["original_numerator"] = numerator
            lines += 1
    entire = lines == len(menu)
    for summary in summaries:
        if entire:
            row = evidence[summary["case"]]
            assert summary["intrinsic"] == row["compatible"][str(summary["horizon"])]
            assert summary["verified"] == len(summary["exact_samples"])
        del summary["exact_samples"]
        numerator = summary["value_sum"]
        missing = len(menu) - lines
        summary["uniform_probability_lower"] = ratio(numerator, len(menu) * total)
        summary["uniform_probability_upper"] = ratio(numerator + missing * total, len(menu) * total)
        summary["uniform_probability"] = float(Fraction(numerator, len(menu) * total)) if entire else None
        summary["maximum_probability"] = float(Fraction(summary["maximum_numerator"], total))
        if summary["original_numerator"] is not None:
            summary["original_probability"] = float(Fraction(summary["original_numerator"], total))
            summary["original_share_of_probability_mass_distinct_schedule"] = float(
                Fraction(summary["original_numerator"], numerator)
            ) if numerator else None
    return lines, summaries


def run(utc):
    began = time.process_time()
    before_children = work()
    menu = verified_menu("FI30")
    verse, pools, original = reference_cases(load(WITNESSES), load(ENDPOINTS), menu)
    cases = list(pair_catalog(original))
    assert len(cases) == 4
    inputs = BULK / "population-input.txt"
    results = BULK / "population-counts.txt"
    binary = BULK / "alias_population"
    make_input(inputs, menu, cases, verse, pools)
    environment = {**os.environ, "TMPDIR": str(BULK)}
    subprocess.run(["clang++", "-std=c++17", "-Wall", "-Wextra", "-O3", str(SOURCE), "-o", str(binary)],
                   check=True, env=environment)
    with inputs.open("rb") as source, results.open("xb") as target:
        subprocess.run([str(binary)], stdin=source, stdout=target, check=True, env=environment)
    atlas = RESULTS / "atlas.json"
    transfer = RESULTS / "transfer.json"
    completed, summaries = count(results, cases, menu, pools, load(atlas), load(transfer))
    fixed = NOTE.read_text().split("### Follow-up 11", 1)[1].split("\n### Follow-up 10", 1)[0]
    parent_cpu = time.process_time() - began
    child_cpu = work() - before_children
    save(RESULTS / "population.json", {
        "utc": utc, "protocol": hashlib.sha256(fixed.encode()).hexdigest(),
        "source": file_pin(SOURCE), "program": file_pin(Path(__file__)), "shared": pins(),
        "atlas": file_pin(atlas), "transfer": file_pin(transfer), "input": file_pin(inputs),
        "compiled_result": file_pin(results), "schedule_count": len(menu),
        "completed": completed, "unknown": len(menu) - completed, "summaries": summaries,
        "cpu_seconds": parent_cpu + child_cpu, "parent_cpu_seconds": parent_cpu, "child_cpu_seconds": child_cpu,
    })
    print(f"Population checked {completed}/{len(menu)} representatives in {parent_cpu + child_cpu:.2f} CPU seconds")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--utc", required=True)
    run(parser.parse_args().utc)
