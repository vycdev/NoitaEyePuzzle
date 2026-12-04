"""Partition exact two-sided queries by the projected size-27 class."""

import argparse
import json
import resource
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from random import Random
from time import perf_counter, process_time

import work as w
import check
import shared as s
import solve
import two_sided
import verify
from experiment import tiny_cases

CAP = 25


def exact_phase(sizes, training, phase, windows, hint, deadline):
    n = sum(sizes)
    row = {"phase": phase, "status": "unknown", "witness": None,
           "mask_checks": [], "projected_end": "unknown"}
    labels, clauses, top = solve.sat_search.model(sizes, training, phase)
    projection = solve.w149.projected_model(sizes, training, phase)
    observations = []
    observed_values = [set() for _ in windows]
    proposal = [solve.link(window, hint) for window in windows]
    remaining = set(range(len(windows)))
    ruled_out = {}

    def add_witness(chart):
        assert check.literal_legal_chart(sizes, training, phase, chart)
        row["status"] = "sat"
        encoding = "".join(map(str, chart))
        if row["witness"] is None:
            row["witness"] = encoding
        values = [int(solve.link(window, chart)) for window in windows]
        observations.append({"chart": encoding, "values": values})
        for i, value in enumerate(values):
            observed_values[i].add(value)
        remaining.difference_update(i for i, (a, b) in enumerate(zip(values, proposal)) if a != b)

    with solve.w149.solver_for(clauses) as full, solve.w149.solver_for(projection) as one_class:
        w.set_hint(full, labels, hint)
        one_class.set_phases([i + 1 if cls == 2 else -i - 1 for i, cls in enumerate(hint)])
        if check.literal_legal_chart(sizes, training, phase, hint):
            add_witness(hint)
        else:
            status, chart = solve.full_status(full, labels, min(deadline, process_time() + 0.75))
            row["start_status"] = status
            if status == "unsat":
                row["status"] = "unsat"
                row["individual"] = {"ruled_out": {}, "observations": [], "observed_values": [[] for _ in windows]}
                return row
            if status == "sat":
                witness = tuple(map(int, chart))
                proposal = [solve.link(window, witness) for window in windows]
                add_witness(witness)
        encoder = solve.LinkClauses(labels, top, full)
        while remaining and process_time() < deadline:
            reply = solve.w149.search(one_class, [], deadline)
            row["projected_end"] = solve.w149.sat_outcome(reply)
            if reply is False:
                if not row["mask_checks"]:
                    assert row["witness"] is None
                    row["status"] = "unsat"
                ruled_out = {i: int(not proposal[i]) for i in remaining}
                break
            if reply is None:
                break
            mask = sorted(x - 1 for x in one_class.get_model() if 1 <= x <= n)
            assert len(mask) == sizes[2]
            pins = [labels[g][2] for g in mask]
            outcomes = {"members": mask, "batches": []}
            row["mask_checks"].append(outcomes)
            if row["witness"] is None:
                result = solve.w149.search(full, pins, min(deadline, process_time() + 0.15))
                outcomes["training"] = solve.w149.sat_outcome(result)
                if result is False:
                    one_class.add_clause([-i - 1 for i in mask])
                    continue
                if result is True:
                    add_witness(tuple(map(int, solve.chart_string(labels, full))))
            while remaining and process_time() < deadline:
                query_set = sorted(remaining)
                activate = encoder.fresh()
                literals = [encoder.bad(windows[i]) * (1 if proposal[i] else -1) for i in query_set]
                full.add_clause([-activate, *literals])
                result = solve.w149.search(full, [*pins, activate], deadline)
                outcomes["batches"].append({"indices": query_set, "status": solve.w149.sat_outcome(result)})
                if result is not True:
                    break
                add_witness(tuple(map(int, solve.chart_string(labels, full))))
                assert set(query_set) != remaining
            if not outcomes["batches"] or outcomes["batches"][-1]["status"] != "unsat":
                break
            # This exact contradiction covers the mask for every smaller future disjunction.
            one_class.add_clause([-i - 1 for i in mask])
    row["individual"] = {"ruled_out": ruled_out, "observations": observations,
                         "observed_values": [sorted(values) for values in observed_values]}
    return row


def split_forecast(sizes, training, windows, hints, deadline):
    rows = [None] * 3
    ranked = sorted(range(3), key=lambda p: (not check.literal_legal_chart(sizes, training, p, hints[p]), p))
    for pos, phase in enumerate(ranked):
        start = process_time()
        allotted = max(0, deadline - start) / (3 - pos)
        row = exact_phase(sizes, training, phase, windows[phase], hints[phase], start + allotted)
        rows[phase] = {**row, "cpu_seconds": process_time() - start}
    return {"phases": rows, "predictions": two_sided.predict(rows, len(windows[0]))}


def child():
    resource.setrlimit(resource.RLIMIT_CPU, (CAP, CAP))
    task = json.load(sys.stdin)
    hints, hint_cpu = w.spectral_starts(task["training"], task["serial"])
    answer = split_forecast(s.SIZES, task["training"], [s.queries(task["arms"], p) for p in range(3)],
                            [tuple(map(int, h["chart"])) for h in hints], 24.7)
    json.dump({**answer, "hint_cpu": hint_cpu, "cpu_seconds": process_time()}, sys.stdout, separators=(",", ":"))


def run_packet(item):
    key, task = item
    result = w.launch("child", {**task, "serial": int(key)}, CAP, script=w.HERE / "split.py")
    print(f"Split {key}: {result['cpu_seconds']:.2f} CPU s", flush=True)
    return key, result


def tiny():
    rng = Random(242907)
    counts = Counter()
    fixed = [[0, 1, 0, 0, 1, 2, 0, 1, 2, 2, 1, 2], [1, 0, 0, 0, 1, 2], [0, 1, 2, 2, 2, 0]]
    win = tuple(s.triplets(fixed[0], 0))
    fixtures = [((2, 2, 2), fixed), *list(tiny_cases())[::2]]
    for sizes, training in fixtures:
        pool = check.chart_pool(sizes)
        windows = [[tuple(tuple(rng.choices(range(sum(sizes)), k=3)) for _ in range(length))
                    for length in (4, 6, 8, 10)] for _ in range(3)]
        if training is fixed:
            windows[0] = [win, ((0, 0, 0), *win[1:]), (*win[:-1], (3, 1, 3)), win]
        model = split_forecast(sizes, training, windows, [rng.choice(pool) for _ in range(3)],
                               process_time() + 3)
        legal = [[chart for chart in pool if check.literal_legal_chart(sizes, training, p, chart)]
                 for p in range(3)]
        for i, answer in enumerate(model["predictions"]):
            flags = {check.literal_link(chart, windows[p][i]) for p in range(3) for chart in legal[p]}
            assert answer == {frozenset(): "unknown", frozenset({True}): "forced_true",
                              frozenset({False}): "forced_false", frozenset({False, True}): "variable"}[frozenset(flags)]
            counts[answer] += 1
        counts["packets"] += 1
        counts["completed_projected_sweeps"] += sum(r["projected_end"] == "unsat" for r in model["phases"])
    return dict(counts)


def run():
    begin, wall = s.utc(), perf_counter()
    tasks = s.checked(w.bulk("tasks"), w.inputs()["tasks"])
    protocol = w.GENERATED / "split_protocol.md"
    with protocol.open("xb") as dst:
        dst.write(w.NOTE.read_bytes())
    s.save(w.receipt("split_freeze"), {"utc": begin, "note": s.record(protocol),
                                      "source": s.record(w.HERE / "split.py"), "cap": CAP})
    audits = tiny()
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = dict(pool.map(run_packet, ((key, task) for key, task in tasks.items() if task is not None)))
    sealed = s.utc()
    s.save(w.bulk("split"), {"began": begin, "sealed": sealed, "wall_seconds": perf_counter()-wall,
                             "tiny": audits, "packets": results})
    s.save(w.receipt("split_seal"), {"utc": sealed, "forecasts": s.record(w.bulk("split"))})


def grade():
    begin, wall = s.utc(), perf_counter()
    files = w.inputs()
    tasks, truth = [s.checked(w.bulk(name), files[name]) for name in ("tasks", "answers")]
    sealed = s.checked(w.bulk("split"), s.load(w.receipt("split_seal"))["forecasts"])
    totals = {arm: Counter() for arm in s.ARMS}
    audit, packets = Counter(), {}
    for key, result in sealed["packets"].items():
        task, answer = tasks[key], truth[key]
        _, windows, actual = verify.replay_positions(key, task, answer, audit)
        phases = []
        for p, row in enumerate(result.get("phases", [])):
            if row["status"] == "unsat":
                assert p != answer["phase"]
            phases.append({"status": row["status"], "masks": len(row["mask_checks"]),
                           "projected_end": row["projected_end"], "cpu_seconds": row["cpu_seconds"],
                           "polarity_proofs": len(row["individual"]["ruled_out"])})
            for obs in row["individual"]["observations"]:
                chart = tuple(map(int, obs["chart"]))
                assert check.literal_legal_chart(s.SIZES, task["training"], p, chart)
                assert [int(check.literal_link(chart, win)) for win in windows[p]] == obs["values"]
                audit["witnesses"] += 1
        predictions = result.get("predictions", verify.UNKNOWN)
        for i, arm in enumerate(s.ARMS):
            states = predictions[i*12:(i+1)*12]
            for state, flag in zip(states, actual[i*12:(i+1)*12]):
                assert (state != "forced_true" or flag) and (state != "forced_false" or not flag)
            totals[arm].update(states)
            totals[arm]["eight_positive"] += states.count("forced_true") >= 8
        packets[key] = {"predictions": predictions, "phase_rows": phases, "cpu_seconds": result["cpu_seconds"]}
    s.save(w.receipt("split_grade"), {"began": begin, "ended": s.utc(), "wall_seconds": perf_counter()-wall,
                                      "forecast_wall_seconds": sealed["wall_seconds"], "tiny": sealed["tiny"],
                                      "totals": totals, "audit": dict(audit), "packets": packets})
    print(totals, flush=True)


def confirm():
    begin, wall = s.utc(), perf_counter()
    tasks = s.checked(w.bulk("tasks"), w.inputs()["tasks"])
    sealed = s.checked(w.bulk("split"), s.load(w.receipt("split_seal"))["forecasts"])
    jobs = {}
    for key, result in sealed["packets"].items():
        plan = []
        for row in result.get("phases", []):
            blocked = row["individual"]["ruled_out"]
            plan.append({"projected": row["status"] == "unsat" and row["projected_end"] == "unsat",
                         "empty": row["status"] == "unsat",
                         "batch": sorted((int(i), val) for i, val in blocked.items()),
                         "joint": []})
        if any(phase["empty"] or phase["batch"] for phase in plan):
            jobs[key] = {**tasks[key], "serial": int(key), "plan": plan}
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = dict(pool.map(verify.replay_packet, jobs.items()))
    totals = Counter()
    for result in results.values():
        for row in result.get("phases", []):
            for field in ("projection", "empty", "batch"):
                if row.get(field, "not_claimed") != "not_claimed":
                    totals[f"{field}_{row[field]}"] += 1
        totals["hard_caps"] += result.get("hard_cap", False)
    s.save(w.receipt("split_proof"), {"began": begin, "ended": s.utc(),
                                      "wall_seconds": perf_counter()-wall, "totals": dict(totals),
                                      "packets": results})
    print(dict(totals), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("run", "grade", "confirm", "child"))
    {"run": run, "grade": grade, "confirm": confirm, "child": child}[parser.parse_args().stage]()
