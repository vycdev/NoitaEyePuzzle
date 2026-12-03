"""Enumerate exact training charts at an evaluator-supplied phase."""

import argparse
import itertools
import json
import resource
import signal
import subprocess
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from time import perf_counter, process_time

import common as c
from grade import accepts, independent_score, matching_cells, packed_profiles, unanimous
from pysat.solvers import Cadical195
from sat_search import Capped, ask, model, truth_table_check


MAX_ADDITIONAL = 128


def enumerate_charts(sizes, bodies, phase, blocked=(), deadline=44.75, max_additional=MAX_ADDITIONAL):
    variables, clauses, _ = model(sizes, bodies, phase)
    charts = set(map(tuple, blocked))
    assert len(charts) == len(blocked)
    extra = []

    def block(chart):
        return [-row[cls] for row, cls in zip(variables, chart)]

    clauses.extend(block(chart) for chart in sorted(charts))
    with Cadical195(bootstrap_with=clauses) as solver:
        solver.configure({"seed": 67067})
        status = "chart_cap"
        try:
            for _ in range(max_additional):
                if not ask(solver, [], deadline):
                    status = "complete"
                    break
                facts = set(solver.get_model())
                chart = tuple(next(cls for cls, var in enumerate(row) if var in facts) for row in variables)
                assert chart not in charts
                extra.append(chart)
                charts.add(chart)
                solver.add_clause(block(chart))
        except Capped:
            status = "cpu_cap"
        return {"status": status, "extra": extra, **solver.accum_stats()}


def tiny():
    import ambiguity

    checked, enumerated = 0, 0
    for serial, (sizes, bodies) in enumerate(c.prior.tiny_cases()):
        if serial % 7:
            continue
        phase = serial % 3
        expected = [chart for chart in itertools.product(range(3), repeat=sum(sizes))
                    if tuple(chart.count(k) for k in range(3)) == sizes
                    and (sizes[0] != sizes[1] or c.prior.canonical(chart) == chart)
                    and c.prior.valid(c.prior.split_score(bodies, phase, chart))]
        blocked = expected[::2]
        actual = enumerate_charts(sizes, bodies, phase, blocked, process_time() + 3, len(expected) + 1)
        assert actual["status"] == "complete"
        assert set(actual["extra"]) | set(blocked) == set(expected)
        assert all(ambiguity.prefix_identity(ambiguity.triplet_labels(bodies, phase), chart)
                   for chart in actual["extra"])
        checked += 1
        enumerated += len(expected)
    return {"tiny_censuses": checked, "tiny_charts": enumerated, **truth_table_check()}


def task(payload):
    resource.setrlimit(resource.RLIMIT_CPU, (c.BUDGET, c.BUDGET + 1))
    result = enumerate_charts(c.SIZES, payload["bodies"], payload["phase"], payload["blocked"])
    print(json.dumps({**result, "cpu_seconds": process_time()}), flush=True)


def run_worker(item):
    packet, payload = item
    result = subprocess.run([sys.executable, "-B", str(c.SCRIPTS / "certify.py"), "worker"],
                            input=json.dumps(payload), text=True, capture_output=True, check=False)
    if result.returncode == -signal.SIGXCPU:
        return packet, {"status": "cpu_cap", "cpu_seconds": c.BUDGET, "extra": [], "hard": True}
    if result.returncode:
        raise RuntimeError(f"{packet} failed with {result.returncode} {result.stderr}")
    return packet, json.loads(result.stdout)


def training_items():
    original_grade = c.load(c.receipt("main", "grade"))["packets"]
    original_selection = c.load(c.receipt("main", "selection"))["packets"]
    train_path = c.datafile("main", "training")
    c.verify(train_path, c.load(c.receipt("main", "inputs"))["files"]["training"])
    training = c.load(train_path)
    items = {}
    for packet, report in original_grade.items():
        phase = report["true_phase"]
        finite = original_selection[packet].get("phases", [])
        known = {tuple(map(int, chart)) for row in finite if row["phase"] == phase for chart in row["legal"]}
        known.add(tuple(report["true_chart"]))
        items[packet] = {"bodies": training[packet], "phase": phase, "blocked": sorted(known)}
    return items


def select():
    began, wall = c.utc(), perf_counter()
    tests = tiny()
    inputs = training_items()
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = dict(pool.map(run_worker, inputs.items()))
    path = c.receipt("census", "charts")
    c.save(path, {
        "began_utc": began, "sealed_utc": c.utc(), "wall_seconds": perf_counter() - wall,
        "source": c.record(c.SCRIPTS / "certify.py"), "tiny": tests,
        "training": c.record(c.datafile("main", "training")), "packets": results,
    })
    c.save(c.receipt("census", "seal"), {"charts": c.record(path), "utc": c.utc()})
    print(f"Sealed {len(results)} chart censuses", flush=True)


def grade():
    import ambiguity

    began, wall = c.utc(), perf_counter()
    path = c.receipt("census", "charts")
    c.verify(path, c.load(c.receipt("census", "seal"))["charts"])
    sealed = c.load(path)
    training = training_items()
    raw = {}
    inputs = c.load(c.receipt("main", "inputs"))["files"]
    for name in ("holdout", "answers"):
        data = c.datafile("main", name)
        c.verify(data, inputs[name])
        raw[name] = c.load(data)
    totals, results = Counter(), {}
    for key, result in sealed["packets"].items():
        task = training[key]
        phase, bodies = task["phase"], task["bodies"]
        charts = [*task["blocked"], *map(tuple, result["extra"])]
        assert len(set(charts)) == len(charts)
        windows = ambiguity.triplet_labels(bodies, phase)
        assert all(tuple(chart.count(k) for k in range(3)) == c.SIZES for chart in charts)
        assert all(c.prior.canonical(chart) == chart for chart in charts)
        for chart in charts:
            assert ambiguity.prefix_identity(windows, chart)
            score = independent_score(bodies, phase, chart, packed_profiles(bodies, phase, chart))
            assert score["illegal"] == score["broken"] == 0
        truth = raw["answers"][key]
        assert phase == truth["phase"] and c.prior.canonical(truth["chart"]) in charts
        unseen = set(range(sum(c.SIZES))) - set(itertools.chain.from_iterable(bodies))
        observed = sorted(set(range(sum(c.SIZES))) - unseen)
        distinct_observed = len({tuple(chart[i] for i in observed) for chart in charts})
        row = {"status": result["status"], "charts": len(charts), "known": len(task["blocked"]),
               "new_charts": len(result["extra"]), "unseen_labels": sorted(unseen),
               "observed_charts": distinct_observed, "arms": {}}
        results[key] = row
        totals[result["status"]] += 1
        for arm, test in raw["holdout"][key].items():
            true_profiles = truth["profiles"][arm]
            profiles = [packed_profiles(test, phase, chart) for chart in charts]
            agreed_profiles = unanimous(profiles, test)
            scores = [independent_score(test, phase, chart, p) for chart, p in zip(charts, profiles)]
            possible = sum(map(accepts, scores))
            exact = sum(p == true_profiles for p in profiles)
            legal_inexact = sum(accepts(score) and p != true_profiles for score, p in zip(scores, profiles))
            matched = matching_cells(agreed_profiles, true_profiles)
            consensus = sum(map(len, agreed_profiles))
            assert matched == consensus
            slots = [[r[0] for r in p] for p in agreed_profiles]
            disputed = [[r[0] for r in p if r[0] not in agreed] for p, agreed in zip(true_profiles, slots)]
            row["arms"][arm] = {"accepted_charts": possible, "exact_charts": exact,
                                "legal_wrong_charts": legal_inexact, "agreed_starts": slots,
                                "disputed_starts": disputed, "consensus": consensus,
                                "positions": sum(map(len, true_profiles))}
            totals[f"{arm}_any_accepted"] += bool(possible)
            if result["status"] == "complete":
                totals[f"{arm}_certified_consensus"] += consensus
                totals[f"{arm}_certified_positions"] += sum(map(len, true_profiles))
    c.save(c.receipt("census", "grade"), {
        "began_utc": began, "ended_utc": c.utc(), "wall_seconds": perf_counter() - wall,
        "totals": dict(totals), "packets": results,
    })
    print(dict(totals), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("select", "worker", "grade"))
    stage = parser.parse_args().stage
    if stage == "worker":
        task(json.load(sys.stdin))
    else:
        {"select": select, "grade": grade}[stage]()
