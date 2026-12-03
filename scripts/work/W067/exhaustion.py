"""Probe fixed-phase chart completeness after removing known local witnesses."""

import argparse
import itertools
import json
import math
import resource
import signal
import subprocess
import sys
from collections import Counter
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from time import perf_counter, process_time

from pysat.solvers import Cadical195

import ambiguity
import experiment as base
from sat_search import Capped, ask, model


BUDGET = 45


def remaining(sizes, bodies, phase, blocked, deadline):
    variables, clauses, _ = model(sizes, bodies, phase)
    clauses.extend([-row[c] for row, c in zip(variables, chart)] for chart in blocked)
    with Cadical195(bootstrap_with=clauses) as solver:
        solver.configure({"seed": 67067})
        try:
            if ask(solver, [], deadline):
                facts = set(solver.get_model())
                chart = [next(c for c, var in enumerate(row) if var in facts) for row in variables]
                result = {"status": "extra_chart", "chart": chart}
            else:
                result = {"status": "exhausted", "chart_count": len(blocked)}
        except Capped:
            result = {"status": "unknown"}
        return {**result, **solver.accum_stats()}


def worker(budget):
    resource.setrlimit(resource.RLIMIT_CPU, (math.ceil(budget), math.ceil(budget) + 1))
    payload = json.load(sys.stdin)
    result = remaining(payload["sizes"], payload["bodies"], payload["phase"], payload["blocked"], budget)
    print(json.dumps({**result, "cpu_seconds": process_time()}), flush=True)


def tiny():
    cases, removed = 0, 0
    for serial, (sizes, bodies) in enumerate(base.tiny_cases()):
        if serial % 7:
            continue
        phase = serial % 3
        valid = [
            chart for chart in itertools.product(range(3), repeat=sum(sizes))
            if tuple(chart.count(c) for c in range(3)) == sizes
            and (sizes[0] != sizes[1] or chart == base.canonical(chart))
            and base.valid(base.split_score(bodies, phase, chart))
        ]
        blocked = valid if cases % 2 == 0 else valid[::2]
        result = remaining(sizes, bodies, phase, blocked, process_time() + 3)
        expected = set(valid) - set(blocked)
        assert result["status"] == ("extra_chart" if expected else "exhausted")
        if expected:
            assert tuple(result["chart"]) in expected
        removed += len(blocked)
        cases += 1
    return {"blocked_tiny_cases": cases, "tiny_chart_blocks": removed}


def run(item):
    child = subprocess.run(
        [sys.executable, "-B", str(Path(__file__)), "worker", str(BUDGET)],
        input=json.dumps(item), text=True, capture_output=True, check=False,
    )
    if child.returncode == -signal.SIGXCPU and not child.stdout.strip():
        return {"status": "unknown", "cpu_seconds": BUDGET, "hard_cpu_signal": True}
    if child.returncode != -signal.SIGXCPU:
        child.check_returncode()
    return json.loads(child.stdout)


def queries():
    radius = base.load_json(base.RESULTS / "ambiguity.json")
    items = {}
    for dataset, prefix in (("original", ""), ("fresh", "fresh_")):
        training = base.load_json(base.GENERATED / f"{prefix}training.json")
        for packet, summary in radius[dataset].items():
            if summary["arm"] != "plant":
                continue
            phase = summary["phase"]
            blocked = [[int(c) for c in row["chart"]] for row in summary["witnesses"]]
            assert len(blocked) == summary["training_witnesses"]
            assert len({tuple(chart) for chart in blocked}) == len(blocked)
            for chart in blocked:
                assert base.valid(base.split_score(training[packet], phase, chart))
                assert tuple(chart.count(c) for c in range(3)) == base.SIZES
                assert base.canonical(chart) == tuple(chart)
            items[packet] = {"sizes": base.SIZES, "bodies": training[packet], "phase": phase, "blocked": blocked}
    assert len(items) == 16
    return items


def select():
    started, wall = base.utc(), perf_counter()
    tests = tiny()
    items = queries()
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = dict(zip(items, pool.map(run, items.values())))
    path = base.RESULTS / "exhaustion_selection.json"
    base.save_json(path, {
        "started_utc": started, "sealed_utc": base.utc(), "wall_seconds": perf_counter() - wall,
        "known_witness_receipt_sha256": base.digest(base.RESULTS / "ambiguity.json"),
        "original_training_sha256": base.digest(base.GENERATED / "training.json"),
        "fresh_training_sha256": base.digest(base.GENERATED / "fresh_training.json"),
        "cpu_seconds_per_packet": BUDGET, "tiny": tests, "packets": results,
    })
    base.save_json(base.RESULTS / "exhaustion_seal.json",
                   {"selection_sha256": base.digest(path), "sealed_utc": base.utc()})
    print(f"Sealed {len(results)} chart-exhaustion queries", flush=True)


def grade():
    path = base.RESULTS / "exhaustion_selection.json"
    seal = base.load_json(base.RESULTS / "exhaustion_seal.json")
    assert seal["selection_sha256"] == base.digest(path)
    selection = base.load_json(path)
    assert selection["known_witness_receipt_sha256"] == base.digest(base.RESULTS / "ambiguity.json")
    assert selection["original_training_sha256"] == base.digest(base.GENERATED / "training.json")
    assert selection["fresh_training_sha256"] == base.digest(base.GENERATED / "fresh_training.json")
    items = queries()
    counts, records = Counter(), {}
    for dataset, prefix in (("original", ""), ("fresh", "fresh_")):
        holdout = base.load_json(base.GENERATED / f"{prefix}holdout.json")
        answers = base.load_json(base.GENERATED / f"{prefix}answers.json")
        for packet in selection["packets"].keys() & answers.keys():
            record = selection["packets"][packet].copy()
            status, item = record["status"], items[packet]
            counts[f"{dataset}_{status}"] += 1
            counts[status] += 1
            if status == "exhausted":
                assert record["chart_count"] == len(item["blocked"])
                counts["globally_unique_at_phase"] += record["chart_count"] == 1
            elif status == "extra_chart":
                chart, bodies, phase = record["chart"], item["bodies"], item["phase"]
                truth = answers[packet]["chart"]
                changed = ambiguity.distance(chart, truth)
                assert len(changed) > 2
                assert chart not in item["blocked"]
                assert tuple(chart.count(c) for c in range(3)) == base.SIZES
                assert base.canonical(chart) == tuple(chart)
                assert base.valid(base.split_score(bodies, phase, chart))
                assert ambiguity.prefix_identity(ambiguity.triplet_labels(bodies, phase), chart)
                score = base.split_score(holdout[packet], phase, chart)
                assert base.valid(score) == ambiguity.prefix_identity(
                    ambiguity.triplet_labels(holdout[packet], phase), chart
                )
                record.update(holdout=score, distance=len(changed), changed_labels=changed)
                counts["extra_chart_passes"] += base.passes(score)
            records[packet] = record
    assert len(records) == 16
    base.save_json(base.RESULTS / "exhaustion_grade.json", {
        "graded_utc": base.utc(), "counts": dict(counts), "packets": records,
    })
    print(dict(counts), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("worker", "select", "grade"))
    parser.add_argument("budget", type=float, nargs="?")
    args = parser.parse_args()
    {"worker": lambda: worker(args.budget), "select": select, "grade": grade}[args.command]()
