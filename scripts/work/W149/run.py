"""Generate, select and seal the W149 synthetic qualification."""

import argparse
import hashlib
import importlib.util
import json
import os
import resource
import signal
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from time import perf_counter, process_time

ROOT = Path(__file__).resolve().parents[3]
SCRIPTS = ROOT / "scripts/work/W149"
PRIOR = ROOT / "scripts/work/W104"
GENERATED = ROOT / "generated/work_W149"
RESULTS = ROOT / "results/work/W149"
NOTE = ROOT / "notes/work/WORK_W149.md"
ROLES = ("chart", "trace", "emit", "swap", "rotation")
sys.path.insert(0, str(PRIOR))

import common as c
import opaque

finite_spec = importlib.util.spec_from_file_location("finite_w104", PRIOR / "select.py")
finite_w104 = importlib.util.module_from_spec(finite_spec)
finite_spec.loader.exec_module(finite_w104)


def source_paths():
    return [SCRIPTS / f"{name}.py" for name in ("run", "model", "audit")] + [
        PRIOR / f"{name}.py" for name in
        ("common", "generate", "opaque", "grade", "predict", "weighted", "select", "phase_certify")
    ] + [c.W067 / f"{name}.py" for name in ("experiment", "spectral", "ambiguity", "sat_search")] + [
        ROOT / "scripts/work/W049/screen.py"
    ]


def inputs():
    receipt = c.load(RESULTS / "inputs.json")
    c.verify(GENERATED / "protocol.md", receipt["protocol"])
    frozen = receipt["sources"]
    correction_path = RESULTS / "source_correction.json"
    if correction_path.exists():
        correction = c.load(correction_path)
        assert correction["original"] == {name: frozen[name] for name in correction["updates"]}
        frozen = {**frozen, **correction["updates"]}
    for name, metadata in frozen.items():
        c.verify(ROOT / name, metadata)
    return receipt["files"]


def load_input(name, files):
    path = GENERATED / f"{name}.json"
    c.verify(path, files[name])
    return c.load(path)


def seeds(case, cohort="main"):
    return [int.from_bytes(hashlib.sha256(f"W149/{cohort}/{case}/{role}".encode()).digest()[:8], "big")
            for role in ROLES]


def slice_queries(arm_bodies, phase):
    first = opaque.PROTECT + (phase - opaque.PROTECT) % 3
    return [
        [(p, body[p:p + 3]) for p in range(first, first + 36, 3)]
        for body in arm_bodies
    ]


def generate():
    start, wall = c.utc(), perf_counter()
    files = ("training", "queries", "phase_oracle", "answers")
    payload = {name: {} for name in files}
    protocol = GENERATED / "protocol.md"
    with protocol.open("xb") as handle:
        handle.write(NOTE.read_bytes())
    frozen = {str(path.relative_to(ROOT)): c.record(path) for path in source_paths()}
    for serial in range(16):
        packet = f"p{serial:02d}"
        training, arms, truth = opaque.make_packet(seeds(serial))
        payload["training"][packet] = training
        payload["queries"][packet] = [
            {arm: slice_queries(bodies, phase) for arm, bodies in arms.items()} for phase in range(3)
        ]
        payload["phase_oracle"][packet] = truth["phase"]
        payload["answers"][packet] = {"arms": arms, "truth": truth}
    for name, rows in payload.items():
        c.save(GENERATED / f"{name}.json", rows)
    c.save(RESULTS / "inputs.json", {"began_utc": start, "sealed_utc": c.utc(),
           "wall_seconds": perf_counter() - wall, "protocol": c.record(protocol),
           "sources": frozen, "files": {name: c.record(GENERATED / f"{name}.json") for name in files}})
    print("Sealed 16 three-arm synthetic packets", flush=True)


class FiniteTimeout(Exception):
    pass


def finite_timeout(*_):
    raise FiniteTimeout


def choose(packet):
    import model

    resource.setrlimit(resource.RLIMIT_CPU, (67, 68))
    start = process_time()
    signal.signal(signal.SIGPROF, finite_timeout)
    signal.setitimer(signal.ITIMER_PROF, 12)
    try:
        finite = finite_w104.finite_menu(packet["serial"], packet["training"])
    except FiniteTimeout:
        finite = {"status": "unknown", "selected": None, "phases": []}
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
    finite["cpu_seconds"] = process_time() - start
    if finite["cpu_seconds"] >= 12:
        finite = {"status": "unknown", "selected": None, "phases": [], "cpu_seconds": finite["cpu_seconds"]}
    hints = {row["phase"]: tuple(map(int, row["legal"][0])) for row in finite["phases"] if row["legal"]}
    phases = [
        model.phase_decision(packet["training"], p, hints.get(p), min(65.5, process_time() + 18))
        for p in range(3)
    ]
    witnesses = [row for row in phases if row["status"] == "sat"]
    certified = (witnesses[0]["phase"] if len(witnesses) == 1
                 and sum(row["status"] == "unsat" for row in phases) == 2 else None)
    return {"finite": finite, "phases": phases, "certified_phase": certified}


def finite_forecast(selection, queries):
    import model

    finite = selection.get("finite", {})
    pick = finite.get("selected")
    if pick is None:
        return None
    phase = pick["phase"]
    charts = finite["phases"][phase]["legal"]
    rows = {}
    for arm, queried in queries[phase].items():
        bodies = []
        for body in queried:
            unanimous = []
            for start, triple in body:
                profiles = {model.counts(triple, tuple(map(int, text))) for text in charts}
                if len(profiles) == 1:
                    unanimous.append([start, *profiles.pop()])
            bodies.append(unanimous)
        rows[arm] = bodies
    return {"phase": phase, "arms": rows}


def query_multisets(queries, phase):
    return sorted({tuple(sorted(triple)) for bodies in queries[phase].values()
                   for body in bodies for _, triple in body})


def exact_forecast(training, queries, phase, deadline, hints):
    import model

    triples = query_multisets(queries, phase)
    probe = model.certify(c.SIZES, training, phase, triples, deadline, hints.get(phase))
    answers = {triples[i]: model.counts(triples[i], probe["chart"]) for i in probe["certified"]}
    rows = {
        arm: [[[p, *answers[tuple(sorted(triple))]] for p, triple in body
               if tuple(sorted(triple)) in answers] for body in bodies]
        for arm, bodies in queries[phase].items()
    }
    return {"phase": phase, "probe": probe, "arms": rows}


def forecast(packet):
    resource.setrlimit(resource.RLIMIT_CPU, (22, 23))
    selection, training, queries = (packet[key] for key in ("selection", "training", "queries"))
    exact_phase = selection.get("certified_phase")
    phase_oracle = packet["phase_oracle"]
    hints = {row["phase"]: row["chart"] for row in selection.get("phases", []) if row["status"] == "sat"}
    finite = finite_forecast(selection, queries)
    deadline = 21.5
    exact = None
    if exact_phase is not None:
        end = deadline if exact_phase == phase_oracle else (process_time() + deadline) / 2
        exact = exact_forecast(training, queries, exact_phase, end, hints)
    oracle = (exact if exact is not None and exact_phase == phase_oracle else
              exact_forecast(training, queries, phase_oracle, deadline, hints))
    return {"finite": finite, "exact": exact, "supplied_phase": oracle,
            "shared_exact_call": exact is not None and exact_phase == phase_oracle}


def worker(stage):
    ram = 5 * 1024 ** 3
    # macOS does not implement an effective RLIMIT_AS for this Python process.
    if sys.platform != "darwin":
        resource.setrlimit(resource.RLIMIT_AS, (ram, ram))
    packet = json.load(sys.stdin)
    result = {"choose": choose, "forecast": forecast}[stage](packet)
    cpu = process_time()
    limit = {"choose": 67, "forecast": 22}[stage]
    if cpu >= limit:
        result = {"cap": "measured"}
    print(json.dumps({**result, "cpu_seconds": cpu}), flush=True)


def run_packet(stage, item):
    key, payload = item
    numerical_threads = dict.fromkeys(("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS",
                                      "VECLIB_MAXIMUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"), "1")
    env = {**os.environ, **numerical_threads, "TMPDIR": str(GENERATED)}
    result = subprocess.run([sys.executable, "-B", __file__, stage + "_worker"], input=json.dumps(payload),
                            capture_output=True, text=True, env=env, check=False)
    if result.returncode == -signal.SIGXCPU:
        row = {"cap": "SIGXCPU", "cpu_seconds": {"choose": 67, "forecast": 22}[stage]}
    elif result.returncode:
        raise RuntimeError(f"{key} {stage} exited with {result.returncode}\n{result.stderr}")
    else:
        row = json.loads(result.stdout)
    print(f"{stage} {key} {row['cpu_seconds']:.2f} CPU s", flush=True)
    return key, row


def run_stage(stage):
    start, wall = c.utc(), perf_counter()
    manifest = inputs()
    training = load_input("training", manifest)
    if stage == "choose":
        jobs = {key: {"serial": int(key[1:]), "training": body} for key, body in training.items()}
    else:
        seal = c.load(RESULTS / "choose_seal.json")
        path = GENERATED / "choose.json"
        c.verify(path, seal["artifact"])
        selections = c.load(path)["packets"]
        queries = load_input("queries", manifest)
        phases = load_input("phase_oracle", manifest)
        jobs = {key: {"training": body, "selection": selections[key],
                      "queries": queries[key], "phase_oracle": phases[key]} for key, body in training.items()}
    with ThreadPoolExecutor(max_workers=2) as pool:
        rows = dict(pool.map(lambda job: run_packet(stage, job), jobs.items()))
    if stage == "forecast":
        assert all(selections[key]["cpu_seconds"] + rows[key]["cpu_seconds"] < 90 for key in rows)
    path = GENERATED / f"{stage}.json"
    c.save(path, {"began_utc": start, "sealed_utc": c.utc(), "wall_seconds": perf_counter() - wall,
                  "cpu_seconds": sum(row["cpu_seconds"] for row in rows.values()), "packets": rows})
    c.save(RESULTS / f"{stage}_seal.json", {"artifact": c.record(path), "utc": c.utc()})
    print(f"Sealed {stage} output", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("generate", "choose", "forecast", "choose_worker", "forecast_worker"))
    stage = parser.parse_args().stage
    if stage == "generate":
        generate()
    elif stage.endswith("_worker"):
        worker(stage.split("_")[0])
    else:
        run_stage(stage)
