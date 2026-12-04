"""Generate and seal W242 forecasts under matched process CPU budgets."""

import argparse
import json
import os
import resource
import signal
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from time import perf_counter, process_time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "W219"))

import conditional
import plant
import shared as s
import solve
import two_sided

NOTE = s.ROOT / "notes/work/WORK_W242.md"
GENERATED = s.ROOT / "generated/work_W242"
RESULTS = s.ROOT / "results/work/W242"
COHORT = "W242_main"
METHODS = ("plain", "spectral")
CAPS = {**dict.fromkeys(METHODS, 25), "joint": 27}


def bulk(name):
    return GENERATED / f"{name}.json"


def receipt(name):
    return RESULTS / f"{name}.json"


def source_records(paths):
    return {str(path.relative_to(s.ROOT)): s.record(path) for path in paths}


def freeze():
    started = s.utc()
    protocol = GENERATED / "protocol.md"
    with protocol.open("xb") as dst:
        dst.write(NOTE.read_bytes())
    inherited = s.source_manifest()
    extra = source_records([Path(__file__), HERE.parent / "W067/spectral.py",
                            HERE.parent / "W049/screen.py"])
    s.save(receipt("freeze"), {"utc": started, "protocol": s.record(protocol),
                              "sources": {**inherited, **extra}, "caps": CAPS})


def inputs():
    committed = s.load(receipt("inputs"))
    pinned = s.checked(receipt("freeze"), committed["freeze"])
    assert s.record(GENERATED / "protocol.md") == pinned["protocol"]
    for path, digest in pinned["sources"].items():
        assert s.record(s.ROOT / path) == digest, path
    return committed["files"]


def generate():
    freeze()
    begin, wall = s.utc(), perf_counter()
    conditional.COHORT = COHORT
    tasks, answers = {}, {}
    for case in range(s.CASES):
        key = f"{case:02d}"
        task, answer = plant.packet(case, COHORT)
        tasks[key] = None
        answers[key] = answer
        if task is None:
            continue
        compatible = conditional.reemit(task, answer, case)
        if compatible is None:
            answer["reserve_unavailable"] = True
            continue
        arms, witnesses, unique = compatible
        tasks[key] = {"training": task["training"], "arms": arms}
        answer.update(rival_charts=witnesses, special_glyphs=unique)
    files = {"tasks": tasks, "answers": answers}
    for name, value in files.items():
        s.save(bulk(name), value)
    s.save(receipt("inputs"), {
        "began": begin, "sealed": s.utc(), "wall_seconds": perf_counter() - wall,
        "freeze": s.record(receipt("freeze")),
        "files": {name: s.record(bulk(name)) for name in files},
        "enrolled": sum(task is not None for task in tasks.values()),
    })
    print(f"Generated {sum(task is not None for task in tasks.values())}/{s.CASES} fresh sets")


def spectral_starts(training, serial):
    import spectral

    start = process_time()
    basis = spectral.null_space(spectral.np.ones((1, sum(s.SIZES))))
    result = []
    for phase in range(3):
        menu, bank = spectral.phase_menu(training, phase, serial, basis)
        candidates = sorted(bank, key=lambda row: (row[1], row[0]))
        if menu["verified_candidates"]:
            filtered = [
                (chart, score) for chart, score in candidates
                if spectral.base.valid(spectral.base.split_score(training, phase, tuple(map(int, chart))))
            ]
            assert len(filtered) == menu["verified_candidates"]
        else:
            filtered = candidates
        chart, loss = filtered[0]
        result.append({"chart": chart, "loss": loss, "candidates": len(bank),
                       "legal_candidates": menu["verified_candidates"]})
    return result, process_time() - start


def set_hint(solver, labels, chart):
    solver.set_phases([var if cls == value else -var
                       for row, value in zip(labels, map(int, chart)) for cls, var in enumerate(row)])


def forecast(sizes, training, windows, deadline, hints=None):
    rows, phases = [], []
    try:
        for phase in range(3):
            start = process_time()
            labels, clauses, top = solve.sat_search.model(sizes, training, phase)
            solver = solve.w149.solver_for(clauses)
            phases.append((phase, labels, solver, top))
            solver.configure({"lucky": 0})
            if hints is not None:
                set_hint(solver, labels, hints[phase]["chart"])
            row = solve.phase_start(sizes, training, phase, labels, solver, deadline)
            row["start_cpu"] = process_time() - start
            row["start_stats"] = solver.accum_stats()
            rows.append(row)
        open_phases = [item for item in phases if rows[item[0]]["status"] != "unsat"]
        open_phases.sort(key=lambda item: (rows[item[0]]["witness"] is None, item[0]))
        fallback = next((row["witness"] for row in rows if row["witness"]), None)
        for i, (phase, labels, solver, top) in enumerate(open_phases):
            now = process_time()
            end = now + max(0, deadline - now) / (len(open_phases) - i)
            row = rows[phase]
            encoder = solve.LinkClauses(labels, top, solver)
            two_sided.individual(windows[phase], row, labels, encoder, solver, end, fallback)
            row["query_cpu"] = process_time() - now
            row["end_stats"] = solver.accum_stats()
        return {"predictions": two_sided.predict(rows, len(windows[0])), "phases": rows}
    finally:
        for _, _, solver, _ in phases:
            solver.delete()


def joint_forecast(training, arms, deadline):
    phases = []
    for phase in range(3):
        windows = s.queries(arms, phase)
        labels, clauses, top = solve.sat_search.model(s.SIZES, training, phase)
        results = {}
        with solve.w149.solver_for(clauses) as solver:
            encoder = solve.LinkClauses(labels, top, solver)
            for i, arm in enumerate(s.ARMS):
                now = process_time()
                share = max(0, deadline - now) / (9 - (phase * 3 + i))
                results[arm] = two_sided.joint(windows[i * 12:(i + 1) * 12],
                                               labels, encoder, solver, now + share)
        phases.append(results)
    return {"phases": phases}


def child(mode):
    resource.setrlimit(resource.RLIMIT_CPU, (CAPS[mode], CAPS[mode]))
    payload = json.load(sys.stdin)
    training, arms = payload["training"], payload["arms"]
    if mode == "joint":
        data = joint_forecast(training, arms, 26.7)
    else:
        hints, hint_cpu = (spectral_starts(training, payload["serial"])
                           if mode == "spectral" else (None, 0.0))
        data = forecast(s.SIZES, training, [s.queries(arms, p) for p in range(3)], 24.7, hints)
        data.update(hints=hints, hint_cpu=hint_cpu)
    json.dump({**data, "cpu_seconds": process_time()}, sys.stdout, separators=(",", ":"))


def launch(mode, payload, cap, script=Path(__file__)):
    env = {**os.environ, "TMPDIR": str(GENERATED), "OPENBLAS_NUM_THREADS": "1",
           "OMP_NUM_THREADS": "1", "VECLIB_MAXIMUM_THREADS": "1", "MKL_NUM_THREADS": "1"}
    result = subprocess.run([sys.executable, "-B", str(script), mode], input=json.dumps(payload),
                            env=env, text=True, capture_output=True)
    if result.returncode in {-signal.SIGXCPU, -signal.SIGKILL}:
        return {"hard_cap": True, "cpu_seconds": cap}
    if result.returncode:
        raise RuntimeError(f"{mode}/{payload.get('serial')} exited {result.returncode}\n{result.stderr}")
    return json.loads(result.stdout)


def run_packet(item):
    key, task = item
    if task is None:
        return key, {"unavailable": True}
    serial = int(key)
    ordered = METHODS if serial % 2 == 0 else METHODS[::-1]
    result = {mode: launch(mode, {**task, "serial": serial}, CAPS[mode])
              for mode in (*ordered, "joint")}
    print(key, " ".join(f"{mode}={row['cpu_seconds']:.2f}s" for mode, row in result.items()), flush=True)
    return key, result


def run():
    begin, wall = s.utc(), perf_counter()
    tasks = s.checked(bulk("tasks"), inputs()["tasks"])
    with ThreadPoolExecutor(max_workers=2) as pool:
        rows = dict(pool.map(run_packet, tasks.items()))
    sealed = s.utc()
    s.save(bulk("forecasts"), {"began": begin, "sealed": sealed,
                               "wall_seconds": perf_counter() - wall, "packets": rows})
    s.save(receipt("seal"), {"utc": sealed, "forecasts": s.record(bulk("forecasts"))})


def forecasts():
    return s.checked(bulk("forecasts"), s.load(receipt("seal"))["forecasts"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("generate", "run", *CAPS))
    stage = parser.parse_args().stage
    if stage in CAPS:
        child(stage)
    else:
        {"generate": generate, "run": run}[stage]()
