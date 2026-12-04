"""Measure exact recurrence claims conditional on the registered shape schedule."""

import argparse
import json
import resource
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from time import perf_counter, process_time

import work as w
import check
import independent as ind
import shared as s
import solve
import two_sided
import verify

CAP = 25
MODES = ("spectral", "independent")


class EqualityEncoding(ind.EqualityLinks):
    def bad(self, window):
        return -self.link(window)


def shapes(window):
    return [(triple, i in (0, len(window) - 1)) for i, triple in enumerate(window)]


def shape_legal(window, chart):
    return all(max(check.profile(chart, triple)) == (2 if imperf else 1)
               for triple, imperf in shapes(window))


def constrain_shape(solver, encoding, windows, mode):
    marked = set()
    for window in windows:
        for triple, imperf in shapes(window):
            key = tuple(sorted(triple)), imperf
            if key in marked:
                continue
            marked.add(key)
            if mode == "independent":
                eq = encoding.equal_pairs(triple)
                if imperf:
                    solver.add_clause(eq)
                    solver.add_clause([-bit for bit in eq])
                else:
                    for bit in eq:
                        solver.add_clause([-bit])
            else:
                kinds = encoding.kinds(triple)
                if imperf:
                    solver.add_clause([-kinds[0]])
                    solver.add_clause([-kinds[1]])
                else:
                    solver.add_clause([kinds[0]])


def forecast_arm(sizes, training, windows, mode, hints, deadline):
    phases = []
    opened = []
    try:
        for phase in range(3):
            if mode == "spectral":
                labels, clauses, top = solve.sat_search.model(sizes, training, phase)
                solver = solve.w149.solver_for(clauses)
                encoding = solve.LinkClauses(labels, top, solver)
                w.set_hint(solver, labels, hints[phase]["chart"])
            else:
                labels, clauses, _ = ind.deterministic_model(sizes, training, phase)
                solver = ind.Glucose42(bootstrap_with=clauses)
                encoding = EqualityEncoding(labels, solver.nof_vars(), solver)
            opened.append((phase, labels, solver, encoding))
            constrain_shape(solver, encoding, windows[phase], mode)
            status, chart = solve.full_status(solver, labels, min(deadline, process_time() + 0.6))
            phases.append({"phase": phase, "status": status, "witness": chart})
        possible = [item for item in opened if phases[item[0]]["status"] != "unsat"]
        possible.sort(key=lambda item: (phases[item[0]]["witness"] is None, item[0]))
        fallback = next((r["witness"] for r in phases if r["witness"]), None)
        for i, (phase, labels, solver, encoder) in enumerate(possible):
            now = process_time()
            share = max(0, deadline - now) / (len(possible) - i)
            two_sided.individual(windows[phase], phases[phase], labels, encoder, solver, now + share, fallback)
        return {"predictions": two_sided.predict(phases, len(windows[0])), "phases": phases}
    finally:
        for _, _, solver, _ in opened:
            solver.delete()


def child(mode):
    resource.setrlimit(resource.RLIMIT_CPU, (CAP, CAP))
    task = json.load(sys.stdin)
    training, arms = task["training"], task["arms"]
    hints = w.spectral_starts(training, task["serial"])[0] if mode == "spectral" else None
    windows = [verify.direct_windows(arms, p) for p in range(3)]
    result = {}
    for i, arm in enumerate(s.ARMS):
        now = process_time()
        end = now + max(0, 24.7 - now) / (3 - i)
        result[arm] = forecast_arm(s.SIZES, training, [t[i*12:(i+1)*12] for t in windows],
                                   mode, hints, end)
    json.dump({"arms": result, "cpu_seconds": process_time()}, sys.stdout, separators=(",", ":"))


def run_packet(item):
    key, task = item
    methods = MODES if int(key) % 2 == 0 else MODES[::-1]
    result = {mode: w.launch(mode, {**task, "serial": int(key)}, CAP, script=w.HERE / "shapes.py")
              for mode in methods}
    print(f"Shapes {key}: " + " ".join(f"{k}={v['cpu_seconds']:.2f}" for k, v in result.items()), flush=True)
    return key, result


def tiny():
    sizes = (2, 2, 2)
    base = [[0, 1, 0, 0, 1, 2, 0, 1, 2, 2, 1, 2], [1, 0, 0, 0, 1, 2], [0, 1, 2, 2, 2, 0]]
    win = tuple(s.triplets(base[0], 0))
    broken = (*win[:-1], (0, 1, 0))
    optional = (*win[:-1], (3, 1, 3))
    alternate = (*win[:-1], (0, 3, 0))
    pool = check.chart_pool(sizes)
    tally = Counter()
    for training in ([], base):
        for windows in ([win], [win, broken], [win, optional], [win, alternate], [win, (*win[:-1], (2, 2, 2))]):
            feasible = [chart for phase in range(3) for chart in pool
                        if check.literal_legal_chart(sizes, training, phase, chart)
                        and all(shape_legal(window, chart) for window in windows)]
            expected = []
            for window in windows:
                flags = {check.literal_link(chart, window) for chart in feasible}
                expected.append({frozenset(): "unknown", frozenset({True}): "forced_true",
                                 frozenset({False}): "forced_false", frozenset({False, True}): "variable"}[frozenset(flags)])
            hints = [{"chart": "".join(map(str, pool[i]))} for i in range(3)]
            for mode in MODES:
                result = forecast_arm(sizes, training, [windows] * 3, mode, hints, process_time() + 2)
                assert expected == result["predictions"], (mode, expected, result)
                tally.update(expected)
    return dict(tally)


def run():
    begin, wall = s.utc(), perf_counter()
    tasks = s.checked(w.bulk("tasks"), w.inputs()["tasks"])
    protocol = w.GENERATED / "shapes_protocol.md"
    with protocol.open("xb") as dst:
        dst.write(w.NOTE.read_bytes())
    s.save(w.receipt("shapes_freeze"), {"utc": begin, "note": s.record(protocol),
                                       "source": s.record(w.HERE / "shapes.py"), "cap": CAP})
    verification = tiny()
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = dict(pool.map(run_packet, ((key, task) for key, task in tasks.items() if task is not None)))
    sealed = s.utc()
    s.save(w.bulk("shapes"), {"began": begin, "sealed": sealed, "wall_seconds": perf_counter()-wall,
                              "tiny": verification, "packets": results})
    s.save(w.receipt("shapes_seal"), {"utc": sealed, "forecasts": s.record(w.bulk("shapes"))})


def grade():
    begin, wall = s.utc(), perf_counter()
    files = w.inputs()
    tasks, truth = [s.checked(w.bulk(name), files[name]) for name in ("tasks", "answers")]
    sealed = s.checked(w.bulk("shapes"), s.load(w.receipt("shapes_seal"))["forecasts"])
    totals = {mode: {arm: Counter() for arm in s.ARMS} for mode in MODES}
    audit, packets = Counter(), {}
    for key, packet in sealed["packets"].items():
        task, answer = tasks[key], truth[key]
        chart, windows, actual = verify.replay_positions(key, task, answer, audit)
        phase = answer["phase"]
        assert all(shape_legal(win, chart) for win in windows[phase])
        baseline = {}
        for mode, result in packet.items():
            baseline[mode] = {}
            for i, arm in enumerate(s.ARMS):
                current = result.get("arms", {}).get(arm, {})
                states = current.get("predictions", ["unknown"] * 12)
                for row in current.get("phases", []):
                    p = row["phase"]
                    if row["status"] == "unsat":
                        assert p != phase
                    nominated = windows[p][i*12:(i+1)*12]
                    for item in row.get("individual", {}).get("observations", []):
                        found = tuple(map(int, item["chart"]))
                        assert check.literal_legal_chart(s.SIZES, task["training"], p, found)
                        assert all(shape_legal(win, found) for win in nominated)
                        assert [int(check.literal_link(found, win)) for win in nominated] == item["values"]
                        audit["witnesses"] += 1
                for state, flag in zip(states, actual[i*12:(i+1)*12]):
                    assert (state != "forced_true" or flag) and (state != "forced_false" or not flag)
                totals[mode][arm].update(states)
                totals[mode][arm]["eight_positive"] += states.count("forced_true") >= 8
                baseline[mode][arm] = states
        for arm in s.ARMS:
            for a, b in zip(*(baseline[mode][arm] for mode in MODES)):
                assert a == b or a == "unknown" or b == "unknown", (key, arm, a, b)
                audit["resolved_agreements"] += a == b and a != "unknown"
        packets[key] = {"predictions": baseline, "cpu": {mode: row["cpu_seconds"] for mode, row in packet.items()}}
    s.save(w.receipt("shapes_grade"), {"began": begin, "ended": s.utc(), "wall_seconds": perf_counter()-wall,
                                        "forecast_wall_seconds": sealed["wall_seconds"], "tiny": sealed["tiny"],
                                        "totals": totals, "audit": dict(audit), "packets": packets})
    print(totals, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("run", "grade", *MODES))
    stage = parser.parse_args().stage
    if stage in MODES:
        child(stage)
    else:
        {"run": run, "grade": grade}[stage]()
