"""Isolate feasibility, direct links and enumeration with matched supplied inputs."""
import argparse
import json
import os
import resource
import signal
import subprocess
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from time import perf_counter, process_time

import shared as s
import check
import plant
import solve
from experiment import canonical
from independent import role_profile
from run import FiniteTimeout, finite_timeout, finite_w104


COHORT = "bootstrap"
MODES = ("phase_only", "supplied_direct", "supplied_census")


def path(name, compact=False):
    return (s.RESULTS if compact else s.GENERATED) / f"{COHORT}_{name}.json"


def generate():
    start, wall = s.utc(), perf_counter()
    protocol = s.GENERATED / "bootstrap_protocol.md"
    with protocol.open("xb") as stream:
        stream.write(s.NOTE.read_bytes())
    sources = s.source_manifest()
    for name in ("spectral", "ambiguity"):
        source = s.HERE.parent / "W067" / f"{name}.py"
        sources[str(source.relative_to(s.ROOT))] = s.record(source)
    s.save(path("freeze", True), {"utc": s.utc(), "protocol": s.record(protocol), "sources": sources})
    tasks, truth = {}, {}
    for case in range(s.CASES):
        key = f"{case:02d}"
        item, truth[key] = plant.packet(case, COHORT)
        tasks[key] = item
        if item is not None:
            item["known_phase"] = truth[key]["phase"]
            item["start_witness"] = canonical(truth[key]["chart"])
            item["serial"] = case
    s.save(path("tasks"), tasks)
    s.save(path("answers"), truth)
    s.save(path("inputs", True), {"began": start, "sealed": s.utc(), "wall_seconds": perf_counter() - wall,
           "freeze": s.record(path("freeze", True)), "tasks": s.record(path("tasks")),
           "answers": s.record(path("answers"))})
    print(f"Generated {sum(item is not None for item in tasks.values())}/{s.CASES} bootstrap sets")


def input_receipt():
    receipt = s.load(path("inputs", True))
    freeze = s.checked(path("freeze", True), receipt["freeze"])
    for filename, digest in freeze["sources"].items():
        assert s.record(s.ROOT / filename) == digest, filename
    assert s.record(s.GENERATED / "bootstrap_protocol.md") == freeze["protocol"]
    return receipt


def finite(training, serial, absolute_cap):
    start = process_time()
    allowance = min(9, absolute_cap - start)
    if allowance <= 0:
        return {"status": "unrun", "cpu_seconds": 0}
    signal.signal(signal.SIGPROF, finite_timeout)
    signal.setitimer(signal.ITIMER_PROF, allowance)
    try:
        menu = finite_w104.finite_menu(serial, training)
    except FiniteTimeout:
        menu = {"status": "unknown", "phases": []}
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
    duration = process_time() - start
    if duration > allowance:
        return {"status": "unknown", "cpu_seconds": duration}
    return {"cpu_seconds": duration, **menu}


def one_method(training, phase, windows, mode, supplied):
    start = process_time()
    labels, clauses, top = solve.sat_search.model(s.SIZES, training, phase)
    deadline = start + 16
    with solve.w149.solver_for(clauses) as solver:
        if mode == "phase_only":
            status, chart = solve.full_status(solver, labels, min(deadline, start + 4))
        else:
            assert check.literal_legal_chart(s.SIZES, training, phase, supplied)
            status = "sat"
            chart = "".join(map(str, supplied))
        row = {"phase": phase, "status": status, "witness": chart}
        if mode == "supplied_census":
            solve.census(windows, labels, solver, row, deadline)
        else:
            solve.direct(windows, labels, solver, top, row, deadline)
    return {"phase": row, "forecast": solve.merged([row], len(windows)),
            "cpu_seconds": process_time() - start}


def worker():
    resource.setrlimit(resource.RLIMIT_CPU, (60, 60))
    task = json.load(sys.stdin)
    training, phase = task["training"], task["known_phase"]
    windows = s.queries(task["arms"], phase)
    # The finite search sees only the six training bodies, before chart-assisted comparisons.
    menu = finite(training, task["serial"], 10.1)
    result = {mode: one_method(training, phase, windows, mode, task["start_witness"]) for mode in MODES}
    json.dump({"methods": result, "finite": menu, "cpu_seconds": process_time()},
              sys.stdout, separators=(",", ":"))


def run_job(pair):
    key, task = pair
    if task is None:
        return key, {"unavailable": True}
    env = {**os.environ, "TMPDIR": str(s.GENERATED), "OPENBLAS_NUM_THREADS": "1",
           "OMP_NUM_THREADS": "1", "VECLIB_MAXIMUM_THREADS": "1"}
    run = subprocess.run([sys.executable, "-B", __file__, "worker"], input=json.dumps(task), env=env,
                         text=True, capture_output=True)
    if run.returncode in {-signal.SIGXCPU, -signal.SIGKILL}:
        output = {"hard_cap": True, "cpu_seconds": 60}
    elif run.returncode:
        raise RuntimeError(f"Bootstrap case {key}: {run.returncode}\n{run.stderr}")
    else:
        output = json.loads(run.stdout)
    print(f"Bootstrap {key}: {output['cpu_seconds']:.2f} CPU s", flush=True)
    return key, output


def run():
    start, wall = s.utc(), perf_counter()
    tasks = s.checked(path("tasks"), input_receipt()["tasks"])
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = dict(pool.map(run_job, tasks.items()))
    s.save(path("forecasts"), {"began": start, "sealed": s.utc(), "wall_seconds": perf_counter() - wall,
                              "packets": results})
    s.save(path("seal", True), {"sealed": s.utc(), "forecasts": s.record(path("forecasts"))})


def grade():
    begin, wall = s.utc(), perf_counter()
    forecasts = s.checked(path("forecasts"), s.load(path("seal", True))["forecasts"])
    files = input_receipt()
    tasks, answers = [s.checked(path(name), files[name]) for name in ("tasks", "answers")]
    audited, totals, packets = Counter(), {mode: Counter() for mode in MODES}, {}
    for key, result in forecasts["packets"].items():
        task, truth = tasks[key], answers[key]
        if task is None or "hard_cap" in result:
            audited["unresolved_packets"] += 1
            continue
        training, arms = task["training"], task["arms"]
        phase, true_chart = truth["phase"], task["start_witness"]
        assert phase == task["known_phase"] and tuple(true_chart) == canonical(truth["chart"])
        assert truth["seeds"] == plant.seed_set(int(key), truth["attempt"], COHORT)
        assert check.literal_legal_chart(s.SIZES, training + arms["plant"], phase, true_chart)
        windows = s.queries(arms, phase)
        expected = [check.literal_link(true_chart, window) for window in windows]
        assert expected.count(False) == 6 and all(expected[:12])
        menu = result["finite"]
        audited["finite_menu_" + menu["status"]] += 1
        for row in menu["phases"]:
            p = row["phase"]
            audited["finite_menu_candidates"] += row["union"]
            for string in row["legal"]:
                chart = tuple(map(int, string))
                assert check.literal_legal_chart(s.SIZES, training, p, chart)
                audited["finite_legal_witnesses"] += 1
            audited["finite_generating_phase_witness"] += p == phase and bool(row["legal"])
        packet = {"finite": menu, "phase": phase, "attempt": truth["attempt"], "cpu_seconds": result["cpu_seconds"]}
        comparison = {}
        for mode, example in result["methods"].items():
            row, pred = example["phase"], example["forecast"]
            chart_strings = set(row.get("charts", []))
            if row["witness"]:
                chart_strings.add(row["witness"])
            chart_strings.update(w["chart"] for w in row.get("violations", []))
            assert all(check.literal_legal_chart(s.SIZES, training, phase, tuple(map(int, value)))
                       for value in chart_strings)
            for witness in row.get("violations", []):
                chart = tuple(map(int, witness["chart"]))
                for i in witness["violates"]:
                    assert not check.literal_link(chart, windows[i])
                    audited["link_counterexample_replays"] += 1
            audited["chart_witness_replays"] += len(chart_strings)
            plant_forced = pred[:12].count("forced")
            counts = totals[mode]
            counts["witnesses"] += bool(chart_strings)
            counts["multiple_charts"] += len(chart_strings) >= 2
            counts["eight_plant_links"] += plant_forced >= 8
            counts["complete_census"] += row.get("census") == "complete"
            counts["novel_plant_forced"] += sum(value == "forced" and i % 4 != 0
                                                for i, value in enumerate(pred[:12]))
            counts["unknown"] += pred.count("unknown")
            for serial, arm in enumerate(s.ARMS):
                sub = pred[serial * 12:(serial + 1) * 12]
                counts[f"{arm}_forced"] += sub.count("forced")
            assert all(value != "forced" or truth_value for value, truth_value in zip(pred, expected))
            comparison[mode] = {"states": pred, "cpu_seconds": example["cpu_seconds"],
                                "charts": len(chart_strings), "census": row.get("census")}
        direct = comparison["supplied_direct"]
        census = comparison["supplied_census"]
        for a, b in zip(direct["states"], census["states"]):
            assert {a, b} != {"forced", "counterexample"}
            audited["exact_decision_agreement"] += a == b and a != "unknown"
        audited["direct_eight_with_incomplete_census"] += (direct["states"][:12].count("forced") >= 8
                                                           and census["census"] != "complete")
        chart_strings = sorted(set(result["methods"]["supplied_census"]["phase"]["charts"])
                               | {w["chart"] for w in result["methods"]["supplied_direct"]["phase"]["violations"]})
        ambiguous_roles = []
        for i, state in enumerate(direct["states"][:12]):
            if state == "forced" and i % 4:
                signatures = {}
                for chart in chart_strings:
                    value = str(role_profile(tuple(map(int, chart)), windows[i]))
                    if value not in signatures:
                        signatures[value] = chart
                if len(signatures) >= 2:
                    ambiguous_roles.append({"index": i, "witnesses_by_profile": signatures})
        audited["forced_novel_role_ambiguity"] += len(ambiguous_roles)
        if len(chart_strings) >= 2 and "forced" in direct["states"][:12]:
            audited["direct_forced_with_multiple_legal_charts"] += 1
            packet["multiplicity_witnesses"] = chart_strings[:2]
        packet.update(comparison=comparison, ambiguous_roles=ambiguous_roles)
        packets[key] = packet
    s.save(path("grade", True), {"began": begin, "ended": s.utc(), "wall_seconds": perf_counter() - wall,
           "forecast_wall_seconds": forecasts["wall_seconds"], "audited": dict(audited),
           "totals": {mode: dict(count) for mode, count in totals.items()}, "packets": packets})
    print({mode: dict(count) for mode, count in totals.items()}, dict(audited), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("generate", "run", "worker", "grade"))
    {"generate": generate, "run": run, "worker": worker, "grade": grade}[parser.parse_args().stage]()
