"""Paired exact identifiability with copied glyphs crossed with Zipf skew."""

import argparse
import bisect
import itertools
import json
import random
import resource
import signal
import subprocess
import sys
from collections import Counter
from time import perf_counter, process_time

import common as c
import opaque as op
import weighted as w
from certify import enumerate_charts
from grade import common_prefix, independent_score, packed_profiles, unanimous


COHORT = "factorial"
PACKETS = 64
MENUS = ("independent_uniform", "independent_zipf", "shared_uniform", "shared_zipf")


def emit(traces, groups, uniforms, exponent, shared):
    weights = [[(i + 1) ** -exponent for i in range(len(group))] for group in groups]

    def extend(prefix, body, end, siblings=()):
        out = prefix.copy()
        for p in range(len(out), end):
            cls = traces[body][p]
            banned = {out[-1]} if out else set()
            if p == len(prefix):
                banned.update(siblings)
            pairs = [(x, f) for x, f in zip(groups[cls], weights[cls]) if x not in banned]
            limit = tuple(itertools.accumulate(f for _, f in pairs))
            which = bisect.bisect(limit, uniforms[body][p] * limit[-1], 0, len(limit) - 1)
            out.append(pairs[which][0])
        return out

    if not shared:
        return [extend([], i, length) for i, length in enumerate(c.LENGTHS)]
    root_cut, group_cut, long_cut = op.CUTS
    root = extend([], 0, root_cut)
    results = [None] * len(c.LENGTHS)
    prior_siblings = []
    for first, second, held in c.GROUPS:
        medium = extend(root, first, group_cut, prior_siblings)
        prior_siblings.append(medium[root_cut])
        long = extend(medium, first, long_cut)
        results[second] = extend(medium, second, c.LENGTHS[second], [long[group_cut]])
        results[first] = extend(long, first, c.LENGTHS[first])
        results[held] = extend(long, held, c.LENGTHS[held], [results[first][long_cut]])
    return results


def generate():
    wall, start = perf_counter(), c.utc()
    snapshot = c.GENERATED / "factorial_protocol.md"
    with snapshot.open("xb") as f:
        f.write(c.NOTE.read_bytes())
    earlier = c.load(c.receipt("exact_rank", "freeze"))["sources"]
    for name, metadata in earlier.items():
        c.verify(c.ROOT / name, metadata)
    freeze = c.receipt(COHORT, "freeze")
    c.save(freeze, {"utc": c.utc(), "sources": {**earlier, "scripts/work/W104/factorial.py": c.record(c.SCRIPTS / "factorial.py")},
                    "protocol": c.record(snapshot)})
    training, holdout = {}, {}
    for serial in range(PACKETS):
        seeds = [104005000 + 16 * serial + role for role in range(4)]
        src = op.OpaqueSource(seeds, 0.6)
        latent, _ = src.generate_tree()
        traces = [state.classes for state in latent]
        rng = random.Random(seeds[3])
        uniforms = [[rng.random() for _ in range(size)] for size in c.LENGTHS]
        samples = {}
        for name in MENUS:
            samples[name] = emit(traces, src.groups, uniforms, 0.6 if name.endswith("zipf") else 0,
                                 name.startswith("shared"))
        packet = f"p{serial:02d}"
        training[packet] = {"phase": src.phase, "chart": src.chart,
                            "cells": {name: data[:6] for name, data in samples.items()}}
        holdout[packet] = {"traces": traces, "seeds": seeds, "cells": {name: data[6:] for name, data in samples.items()}}
    stages = {"training": training, "holdout": holdout}
    for name, data in stages.items():
        c.save(c.datafile(COHORT, name), data)
    c.save(c.receipt(COHORT, "inputs"), {"started_utc": start, "ended_utc": c.utc(),
           "wall_seconds": perf_counter() - wall, "freeze": c.record(freeze),
           "files": {name: c.record(c.datafile(COHORT, name)) for name in stages}})
    print(f"Generated {PACKETS} matched class trees and {PACKETS * len(MENUS)} label packets", flush=True)


def worker(task):
    resource.setrlimit(resource.RLIMIT_CPU, (c.BUDGET, c.BUDGET + 1))
    chart = c.prior.canonical(task["chart"])
    output = {}
    for name, train in task["cells"].items():
        start = process_time()
        result = enumerate_charts(c.SIZES, train, task["phase"], [chart], min(start + 10.75, 44.25))
        witnesses = [chart, *result["extra"]]
        output[name] = {"status": result["status"], "cpu_seconds": process_time() - start,
                        "chart_set": ["".join(map(str, h)) for h in sorted(witnesses)]}
    print(json.dumps({"cells": output, "cpu_seconds": process_time()}), flush=True)


def run_worker(item):
    key, payload = item
    result = subprocess.run([sys.executable, "-B", str(c.SCRIPTS / "factorial.py"), "worker"],
                            input=json.dumps(payload), text=True, capture_output=True, check=False)
    if result.returncode == -signal.SIGXCPU:
        return key, {"status": "unknown", "cap": "SIGXCPU", "cpu_seconds": c.BUDGET, "cells": {}}
    if result.returncode:
        raise RuntimeError(f"{key} failed with {result.returncode} {result.stderr}")
    return key, json.loads(result.stdout)


def audit_sample(labels, traces, chart, phase, shared):
    assert tuple(map(len, labels)) == c.LENGTHS
    assert [[chart[x] for x in body] for body in labels] == traces
    for body in labels:
        assert all(a != b for a, b in zip(body, body[1:]))
    if shared:
        group_ids = {i: k for k, group in enumerate(c.GROUPS) for i in group}
        long = {frozenset((a, b)) for a, _, b in c.GROUPS}
        for i, j in itertools.combinations(range(len(labels)), 2):
            cut = op.CUTS[0 if group_ids[i] != group_ids[j] else 2 if frozenset((i, j)) in long else 1]
            assert common_prefix(labels[i], labels[j]) == cut
    profile = packed_profiles(labels, phase, chart)
    result = independent_score(labels, phase, chart, profile)
    assert result["illegal"] == result["broken"] == 0


def grade():
    import ambiguity

    start, wall = c.utc(), perf_counter()
    seal = c.receipt(COHORT, "selection")
    c.verify(seal, c.load(c.receipt(COHORT, "selection_seal"))["selection"])
    readout = c.load(seal)["packets"]
    inputs = c.load(c.receipt(COHORT, "inputs"))["files"]
    raw = {}
    for stage in ("training", "holdout"):
        path = c.datafile(COHORT, stage)
        c.verify(path, inputs[stage])
        raw[stage] = c.load(path)
    score = {name: Counter() for name in MENUS}
    pairs = {f"{a}/{b}": Counter() for a, b in ((MENUS[0], MENUS[1]), (MENUS[2], MENUS[3]),
                                                     (MENUS[0], MENUS[2]), (MENUS[1], MENUS[3]))}
    rows = {}
    for packet, report in readout.items():
        training, holdout = (raw[name][packet] for name in ("training", "holdout"))
        phase, true_chart = training["phase"], training["chart"]
        expected = c.prior.canonical(true_chart)
        traces = holdout["traces"]
        row = {}
        rows[packet] = row
        for name in MENUS:
            train = training["cells"][name]
            test = holdout["cells"][name]
            audit_sample(train + test, traces, true_chart, phase, name.startswith("shared"))
            cell = report["cells"].get(name, {"status": "hard_cap", "chart_set": []})
            charts = [tuple(map(int, key)) for key in cell["chart_set"]]
            windows = ambiguity.triplet_labels(train, phase)
            assert len(charts) == len(set(charts))
            for chart in charts:
                assert tuple(chart.count(k) for k in range(3)) == c.SIZES
                assert c.prior.canonical(chart) == chart
                assert ambiguity.prefix_identity(windows, chart)
                valid = independent_score(train, phase, chart, packed_profiles(train, phase, chart))
                assert valid["illegal"] == valid["broken"] == 0
            status = cell["status"]
            outcomes = score[name]
            outcomes[status] += 1
            row[name] = {"status": status, "charts": len(charts)}
            if status != "complete":
                continue
            assert expected in charts
            forecasts = [packed_profiles(test, phase, chart) for chart in charts]
            truths = packed_profiles(test, phase, expected)
            agreed = unanimous(forecasts, test)
            assert all(tuple(x) in set(map(tuple, truth)) for shared, truth in zip(agreed, truths) for x in shared)
            count, total = sum(map(len, agreed)), sum(map(len, truths))
            unique, profile_changed = len(charts) == 1, count != total
            row[name].update(unique=unique, changes_profile=profile_changed,
                             unanimous=count, positions=total)
            outcomes["unique"] += unique
            outcomes["changes_profile"] += profile_changed
            outcomes["charts"] += len(charts)
            outcomes["unanimous"] += count
            outcomes["positions"] += total
        for key, summary in pairs.items():
            a, b = key.split("/")
            if row[a]["status"] == row[b]["status"] == "complete":
                summary[f"unique_{int(row[a]['unique'])}/{int(row[b]['unique'])}"] += 1
                summary[f"profile_change_{int(row[a]['changes_profile'])}/{int(row[b]['changes_profile'])}"] += 1
            else:
                summary["unresolved"] += 1
    c.save(c.receipt(COHORT, "grade"), {
        "started_utc": start, "ended_utc": c.utc(), "wall_seconds": perf_counter() - wall,
        "counts": {name: dict(value) for name, value in score.items()},
        "paired": {name: dict(value) for name, value in pairs.items()}, "packets": rows,
    })
    print({name: dict(value) for name, value in score.items()}, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("generate", "select", "worker", "grade"))
    stage = parser.parse_args().stage
    if stage == "worker":
        worker(json.load(sys.stdin))
    else:
        w.COHORT = COHORT
        w.run_worker = run_worker
        {"generate": generate, "select": w.select, "grade": grade}[stage]()
