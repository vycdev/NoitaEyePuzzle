"""Fresh two-sided individual-link forecasts with a separate joint veto."""
import argparse
import itertools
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


COHORT = "two_sided"


def path(name, compact=False):
    return (s.RESULTS if compact else s.GENERATED) / f"{COHORT}_{name}.json"


def generate():
    start, wall = s.utc(), perf_counter()
    protocol = s.GENERATED / "two_sided_protocol.md"
    with protocol.open("xb") as stream:
        stream.write(s.NOTE.read_bytes())
    sources = s.source_manifest()
    s.save(path("freeze", True), {"utc": s.utc(), "protocol": s.record(protocol), "sources": sources})
    tasks, truth = {}, {}
    for case in range(s.CASES):
        key = f"{case:02d}"
        tasks[key], truth[key] = plant.packet(case, COHORT)
    s.save(path("tasks"), tasks)
    s.save(path("answers"), truth)
    s.save(path("inputs", True), {"began": start, "sealed": s.utc(), "wall_seconds": perf_counter() - wall,
           "freeze": s.record(path("freeze", True)), "tasks": s.record(path("tasks")),
           "answers": s.record(path("answers"))})
    print(f"Generated {sum(item is not None for item in tasks.values())}/{s.CASES} fresh matched sets")


def input_receipt():
    receipt = s.load(path("inputs", True))
    freeze = s.checked(path("freeze", True), receipt["freeze"])
    for filename, digest in freeze["sources"].items():
        assert s.record(s.ROOT / filename) == digest, filename
    assert s.record(s.GENERATED / "two_sided_protocol.md") == freeze["protocol"]
    return receipt


def individual(windows, row, labels, encoder, solver, deadline, fallback):
    initial = row["witness"]
    proposal_chart = initial or fallback
    proposal = ([solve.link(window, tuple(map(int, proposal_chart))) for window in windows]
                if proposal_chart else [True] * len(windows))
    remaining = set(range(len(windows)))
    observations = []
    observed_values = [set() for _ in windows]
    if initial is not None:
        for i, value in enumerate(proposal):
            observed_values[i].add(value)
        observations.append({"chart": initial, "values": list(map(int, proposal))})
    ruled_out = {}
    batches = []
    while remaining and process_time() < deadline:
        keys = sorted(remaining)
        scope = encoder.fresh()
        disagreements = [encoder.bad(windows[i]) * (1 if proposal[i] else -1) for i in keys]
        solver.add_clause([-scope, *disagreements])
        reply = solve.w149.search(solver, [scope], deadline)
        batches.append({"queried": keys, "status": solve.w149.sat_outcome(reply)})
        if reply is False:
            ruled_out = {i: int(not proposal[i]) for i in keys}
            break
        if reply is None:
            break
        encoded = solve.chart_string(labels, solver)
        chart = tuple(map(int, encoded))
        values = [solve.link(window, chart) for window in windows]
        observations.append({"chart": encoded, "values": list(map(int, values))})
        differs = {i for i in keys if proposal[i] != values[i]}
        assert differs
        remaining.difference_update(differs)
        for i, value in enumerate(values):
            observed_values[i].add(value)
    row["individual"] = {"batches": batches, "ruled_out": ruled_out,
                         "observations": observations,
                         "observed_values": [sorted(map(int, values)) for values in observed_values]}


def predict(phases, count):
    feasible = any(row["witness"] or row.get("individual", {}).get("observations") for row in phases)
    states = []
    for index in range(count):
        open_rows = [row.get("individual", {}) for row in phases if row["status"] != "unsat"]
        values = set(itertools.chain.from_iterable(
            row["observed_values"][index] for row in open_rows if "observed_values" in row))
        forbidden = [row.get("ruled_out", {}).get(index) for row in open_rows]
        if len(values) == 2:
            states.append("variable")
        elif feasible and forbidden and None not in forbidden and len(set(forbidden)) == 1:
            states.append("forced_false" if forbidden[0] == 1 else "forced_true")
        else:
            states.append("unknown")
    return states


def joint(windows, labels, encoder, solver, deadline):
    activation = encoder.fresh()
    for window in windows:
        solver.add_clause([-activation, -encoder.bad(window)])
    reply = solve.w149.search(solver, [activation], deadline)
    return {"status": solve.w149.sat_outcome(reply),
            "chart": solve.chart_string(labels, solver) if reply is True else None}


def forecast(task, start=None):
    if start is None:
        start = process_time()
    training = task["training"]
    windows = [s.queries(task["arms"], phase) for phase in range(3)]
    phases, open_items = [], []
    try:
        for phase in range(3):
            labels, clauses, top = solve.sat_search.model(s.SIZES, training, phase)
            solver = solve.w149.solver_for(clauses)
            encoder = solve.LinkClauses(labels, top, solver)
            row = solve.phase_start(s.SIZES, training, phase, labels, solver, start + 24)
            phases.append(row)
            open_items.append((row, labels, solver, encoder))
        possible = [item for item in open_items if item[0]["status"] != "unsat"]
        possible.sort(key=lambda item: (item[0]["witness"] is None, item[0]["phase"]))
        fallback = next((row["witness"] for row in phases if row["witness"]), None)
        for serial, (row, labels, solver, encoder) in enumerate(possible):
            now = process_time()
            share = max(0, start + 43 - now) / (len(possible) - serial)
            individual(windows[row["phase"]], row, labels, encoder, solver, now + share, fallback)
        predictions = predict(phases, len(windows[0]))
        schedule = list(itertools.product(enumerate(s.ARMS), possible))
        decisions = {arm: ["unsat" if row["status"] == "unsat" else "unknown" for row in phases]
                     for arm in s.ARMS}
        for serial, ((index, arm), (row, labels, solver, encoder)) in enumerate(schedule):
            now = process_time()
            share = max(0, start + 57 - now) / (len(schedule) - serial)
            phase = row["phase"]
            result = joint(windows[phase][index * 12:(index + 1) * 12], labels, encoder, solver, now + share)
            row.setdefault("joint", {})[arm] = result
            decisions[arm][phase] = result["status"]
        return {"predictions": predictions, "joint_phase_statuses": decisions, "phases": phases,
                "cpu_seconds": process_time()}
    finally:
        for _, _, solver, _ in open_items:
            solver.delete()


def tiny():
    sizes = (2, 2, 2)
    training = [[0, 1, 0, 0, 1, 2, 0, 1, 2, 2, 1, 2]]
    fixed = tuple(s.triplets(training[0], 0))
    windows = [fixed, ((0, 0, 0), *fixed[1:]), (*fixed[:-1], (3, 1, 3))]
    labels, clauses, top = solve.sat_search.model(sizes, training, 0)
    legal = [chart for chart in check.chart_pool(sizes)
             if check.literal_legal_chart(sizes, training, 0, chart)]
    counts = [sum(check.literal_link(c, w) for c in legal) for w in windows]
    assert counts[0] == len(legal) and counts[1] == 0 and 0 < counts[2] < len(legal)
    with solve.w149.solver_for(clauses) as solver:
        encoder = solve.LinkClauses(labels, top, solver)
        preliminary = solve.phase_start(sizes, training, 0, labels, solver, process_time() + 2)
        assert preliminary["status"] == "sat"
        individual(windows, preliminary, labels, encoder, solver, process_time() + 2, None)
        assert predict([preliminary], len(windows)) == ["forced_true", "forced_false", "variable"]
        assert joint([windows[0], windows[2]], labels, encoder, solver, process_time() + 2)["status"] == "sat"
        assert joint(windows, labels, encoder, solver, process_time() + 2)["status"] == "unsat"
    return {"balanced_training_charts": len(legal), "true_counts": counts,
            "statuses": predict([preliminary], len(windows)), "joint_checks": 2}


def worker():
    resource.setrlimit(resource.RLIMIT_CPU, (60, 60))
    task = json.load(sys.stdin)
    json.dump(forecast(task, start=0.0), sys.stdout, separators=(",", ":"))


def run_job(pair):
    key, task = pair
    if task is None:
        return key, {"unavailable": True}
    env = {**os.environ, "TMPDIR": str(s.GENERATED), "OPENBLAS_NUM_THREADS": "1",
           "OMP_NUM_THREADS": "1", "VECLIB_MAXIMUM_THREADS": "1"}
    run = subprocess.run([sys.executable, "-B", __file__, "worker"], input=json.dumps(task), env=env,
                         text=True, capture_output=True)
    if run.returncode in {-signal.SIGXCPU, -signal.SIGKILL}:
        row = {"hard_cap": True, "cpu_seconds": 60}
    elif run.returncode:
        raise RuntimeError(f"Case {key}: {run.returncode}\n{run.stderr}")
    else:
        row = json.loads(run.stdout)
    print(f"Two-sided {key}: {row['cpu_seconds']:.2f} CPU s", flush=True)
    return key, row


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
    sealed = s.checked(path("forecasts"), s.load(path("seal", True))["forecasts"])
    files = input_receipt()
    audited = Counter()
    tiny_result = tiny()
    tasks, answers = [s.checked(path(name), files[name]) for name in ("tasks", "answers")]
    totals = {arm: Counter() for arm in s.ARMS}
    packets = {}
    for key, result in sealed["packets"].items():
        task, truth = tasks[key], answers[key]
        if task is None or "hard_cap" in result:
            audited["unresolved_packets"] += 1
            continue
        training, arms = task["training"], task["arms"]
        phase, truth_chart = truth["phase"], truth["chart"]
        assert truth["seeds"] == plant.seed_set(int(key), truth["attempt"], COHORT)
        canonical = truth_chart if check.is_canonical(truth_chart, s.SIZES) else [
            1 - c if c < 2 else c for c in truth_chart]
        assert check.literal_legal_chart(s.SIZES, training + arms["plant"], phase, canonical)
        for body_index, edit in enumerate(truth["edits"]):
            original = arms["plant"][body_index]
            for arm, pairs in (("swap", [edit["swap"]]), ("rotation", edit["rotation"])):
                source = original.copy()
                for a, b in pairs:
                    assert min(a, b) >= 21
                    source[a], source[b] = source[b], source[a]
                assert source == arms[arm][body_index]
                assert all(a != b for a, b in zip(source, source[1:]))
                assert [max(row) for row in check.complete_body(truth_chart, original, phase)] == [
                    max(row) for row in check.complete_body(truth_chart, source, phase)]
                cells = s.triplets(source, phase)
                assert [i for i, (a, b) in enumerate(s.PAIRS)
                        if not check.literal_link(truth_chart, cells[a:b + 1])] == [edit["target"]]
                audited["rival_body_edit_replays"] += 1
        windows = [s.queries(arms, p) for p in range(3)]
        for row in result["phases"]:
            p = row["phase"]
            for witness in row.get("individual", {}).get("observations", []):
                chart = tuple(map(int, witness["chart"]))
                assert check.literal_legal_chart(s.SIZES, training, p, chart)
                observed = [int(check.literal_link(chart, window)) for window in windows[p]]
                assert observed == witness["values"]
                audited["individual_witnesses"] += 1
                audited["individual_witness_links"] += len(observed)
            for serial, arm in enumerate(s.ARMS):
                call = row.get("joint", {}).get(arm, {})
                if call.get("status") == "sat":
                    chart = tuple(map(int, call["chart"]))
                    assert check.literal_legal_chart(s.SIZES, training, p, chart)
                    assert all(check.literal_link(chart, win) for win in windows[p][serial * 12:(serial + 1) * 12])
                    audited["joint_witnesses"] += 1
        packet = {}
        for serial, arm in enumerate(s.ARMS):
            start, stop = 12 * serial, 12 * (serial + 1)
            truth_values = [check.literal_link(truth_chart, w) for w in windows[phase][start:stop]]
            assert sum(truth_values) == (12 if arm == "plant" else 9)
            states = result["predictions"][start:stop]
            assert all((state != "forced_true" or value) and (state != "forced_false" or not value)
                       for state, value in zip(states, truth_values))
            status_counts = Counter(states)
            total = totals[arm]
            total.update(status_counts)
            if arm == "plant":
                total["beyond_opening_forced"] += sum(state == "forced_true" and i % 4 != 0
                                                      for i, state in enumerate(states))
            positive = status_counts["forced_true"] >= 8
            statuses = result["joint_phase_statuses"][arm]
            veto = statuses == ["unsat"] * 3
            feasible = "sat" in statuses
            both = status_counts["forced_false"] != 0
            assert not (veto and arm == "plant")
            assert not (feasible and both)
            total.update({"threshold_positive": positive,
                          "threshold_two_sided": positive and not both,
                          "threshold_joint": positive and not veto,
                          "individual_veto": both, "joint_veto": veto,
                          "joint_sat": feasible, "joint_unknown": not (veto or feasible),
                          "joint_veto_without_individual": veto and not both,
                          "positive_with_inconclusive_joint": positive and not (veto or feasible)})
            packet[arm] = {"states": states, "joint_phases": statuses, "oracle_true": sum(truth_values)}
        packets[key] = {"arms": packet, "generating_phase": phase, "attempt": truth["attempt"],
                        "cpu_seconds": result["cpu_seconds"]}
    passed = (totals["plant"]["threshold_two_sided"] >= 18
              and max(totals[arm]["threshold_two_sided"] for arm in s.ARMS[1:]) <= 2)
    s.save(path("grade", True), {"began": begin, "ended": s.utc(), "wall_seconds": perf_counter() - wall,
           "forecast_wall_seconds": sealed["wall_seconds"], "two_sided_threshold_met": passed,
           "totals": {arm: dict(count) for arm, count in totals.items()}, "audited": dict(audited), "tiny": tiny_result,
           "packets": packets})
    print({arm: dict(count) for arm, count in totals.items()}, dict(audited), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("generate", "run", "worker", "grade"))
    {"generate": generate, "run": run, "worker": worker, "grade": grade}[parser.parse_args().stage]()
