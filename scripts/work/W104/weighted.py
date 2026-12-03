"""Compare four paired spectral proposals on fresh shared-opening packets."""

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
from random import Random
from time import perf_counter, process_time

import common as c
from generate import build_packet
from grade import accepts, check_construction, independent_score, matching_cells, packed_profiles, replay_selection
from predict import profile


COHORT = "weighted"
MENUS = ("original", "dedup", "frequency", "combined")
THREAD_VARS = ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "MKL_NUM_THREADS")


def generate():
    start, wall = c.utc(), perf_counter()
    snapshot = c.GENERATED / "weighted_protocol.md"
    with snapshot.open("xb") as f:
        f.write(c.NOTE.read_bytes())
    freeze = c.receipt(COHORT, "freeze")
    original = c.load(c.receipt("main", "freeze"))["sources"]
    for name, metadata in original.items():
        c.verify(c.ROOT / name, metadata)
    files = {**original, "scripts/work/W104/weighted.py": c.record(c.SCRIPTS / "weighted.py")}
    c.save(freeze, {"utc": c.utc(), "sources": files, "protocol": c.record(snapshot)})
    data = {stage: {} for stage in ("training", "holdout", "answers")}
    for i in range(c.PACKETS):
        seeds = [104002000 + 16 * i + role for role in range(5)]
        packet = f"p{i:02d}"
        for stage, item in zip(data.values(), build_packet(seeds)):
            stage[packet] = item
    for stage, values in data.items():
        c.save(c.datafile(COHORT, stage), values)
    c.save(c.receipt(COHORT, "inputs"), {"started_utc": start, "ended_utc": c.utc(),
           "wall_seconds": perf_counter() - wall, "freeze": c.record(freeze),
           "files": {stage: c.record(c.datafile(COHORT, stage)) for stage in data}})
    print(f"Generated {c.PACKETS} fresh packets for the four paired menus", flush=True)


def deduplicated_gram(bodies, phase):
    import numpy as np
    from spectral import INTERVALS, N

    result, totals = np.zeros((N, N)), []
    alphabet = np.eye(N)
    for size in INTERVALS:
        seen, rows = set(), []
        length = 3 * size
        for body in bodies:
            for end in range(phase + length, len(body) + 1, 3):
                prefix = bytes(body[:end])
                if prefix in seen:
                    continue
                seen.add(prefix)
                rows.append(alphabet[body[end - length:end]].sum(axis=0))
        matrix = np.asarray(rows) - length / N
        result += matrix.T @ matrix / (size * len(rows))
        totals.append(len(rows))
    return result / len(INTERVALS), totals


def gram_replay(bodies, phase, dedup):
    import numpy as np
    from spectral import INTERVALS, N

    result, totals = np.zeros((N, N)), []
    for size in INTERVALS:
        count, products = 0, np.zeros((N, N))
        width = 3 * size
        longest = max(map(len, bodies))
        for end in range(phase + width, longest + 1, 3):
            previous = []
            for body in bodies:
                if end > len(body) or (dedup and any(old[:end] == body[:end] for old in previous)):
                    continue
                row = np.bincount(body[end - width:end], minlength=N) - width / N
                products += np.outer(row, row)
                count += 1
                previous.append(body)
        result += products / (size * count)
        totals.append(count)
    return result / len(INTERVALS), totals


def exposure(bodies, dedup):
    import numpy as np
    from spectral import N

    if not dedup:
        return np.bincount(list(itertools.chain.from_iterable(bodies)), minlength=N)
    histories = {bytes(body[:end]) for body in bodies for end in range(1, len(body) + 1)}
    return np.bincount([history[-1] for history in histories], minlength=N)


def alternative_candidates(q, basis, phase, serial, weights):
    import numpy as np
    from scipy.linalg import eigh
    import spectral

    projected = basis.T @ q @ basis
    if weights is None:
        eigenvalues, vectors = np.linalg.eigh(projected)
        metric = np.eye(len(vectors))
    else:
        metric = basis.T @ (weights[:, None] * basis)
        eigenvalues, vectors = eigh(projected, metric)
    residual = float(np.max(np.abs(projected @ vectors - (metric @ vectors) * eigenvalues)))
    assert residual < 1e-10
    candidates = {}
    for width in spectral.WIDTHS:
        embedding = basis @ vectors[:, :width]
        rng = np.random.default_rng(67069000 + 1000 * serial + 10 * phase + width)
        for _ in range(16):
            initial = spectral.cluster(embedding, rng)
            for chart in (initial, spectral.descend(q, initial)):
                key = c.prior.canonical(tuple(map(int, chart)))
                if key not in candidates:
                    candidates[key] = spectral.objective(q, chart)
    return candidates, residual


def certify(raw, phase, bodies):
    import ambiguity

    center = min(raw, key=lambda chart: (raw[chart], chart))
    nearby = ambiguity.radius_two(center, c.SIZES)
    windows = ambiguity.triplet_labels(bodies, phase)
    legal = {chart for chart in raw.keys() | nearby if ambiguity.recurrence(windows, chart)}
    return {"phase": phase, "raw": len(raw), "nearby": len(nearby), "union": len(raw.keys() | nearby),
            "legal": ["".join(map(str, chart)) for chart in sorted(legal)],
            "center": "".join(map(str, center))}


def fit_packet(bodies, serial):
    import numpy as np
    from scipy.linalg import null_space
    import spectral

    assert tuple(map(len, bodies)) == c.LENGTHS[:6]
    basis = null_space(np.ones((1, spectral.N)))
    menus = {menu: [] for menu in MENUS}
    freq = 1 + exposure(bodies, False)
    freq_unique = 1 + exposure(bodies, True)
    check_freq = Counter(body[i] for j, body in enumerate(bodies) for i in range(len(body))
                         if not any(old[:i + 1] == body[:i + 1] for old in bodies[:j]))
    assert freq_unique.tolist() == [1 + check_freq[k] for k in range(spectral.N)]
    errors, residuals, intervals = [], [], []
    for phase in range(3):
        exact, bank = spectral.phase_menu(bodies, phase, serial, basis)
        raw = {tuple(map(int, text)): loss for text, loss in bank}
        menus["original"].append(certify(raw, phase, bodies))
        assert len(raw) == exact["unique_candidates"]
        q = spectral.gram(bodies, phase)
        q_unique, unique_rows = deduplicated_gram(bodies, phase)
        q_replayed, original_rows = gram_replay(bodies, phase, False)
        unique_replayed, replayed_rows = gram_replay(bodies, phase, True)
        assert replayed_rows == unique_rows
        intervals.append({"phase": phase, "original": original_rows, "unique": unique_rows})
        error = float(max(np.max(np.abs(q - q_replayed)), np.max(np.abs(q_unique - unique_replayed))))
        assert error < 1e-12
        errors.append(error)
        for menu, objective, weights in (("dedup", q_unique, None), ("frequency", q, freq),
                                         ("combined", q_unique, freq_unique)):
            raw, residual = alternative_candidates(objective, basis, phase, serial, weights)
            menus[menu].append(certify(raw, phase, bodies))
            residuals.append(residual)
    result = {}
    for label, phases in menus.items():
        picked = next(({"phase": row["phase"], "chart": row["legal"][0]} for row in phases if row["legal"]), None)
        result[label] = {"phases": phases, "selected": picked}
    return {"status": "finished", "menus": result, "gram_max_abs_error": max(errors),
            "projected_max_abs_residual": max(residuals), "interval_rows": intervals,
            "raw_training_exposures": int(freq.sum() - spectral.N),
            "unique_training_exposures": int(freq_unique.sum() - spectral.N)}


def worker(payload):
    resource.setrlimit(resource.RLIMIT_CPU, (c.BUDGET, c.BUDGET + 1))
    result = fit_packet(payload["bodies"], payload["serial"])
    used = process_time()
    if used >= c.BUDGET:
        result = {"status": "unknown", "cap": "measured"}
    print(json.dumps({**result, "cpu_seconds": used}), flush=True)


def run_worker(item):
    packet, bodies = item
    result = subprocess.run([sys.executable, "-B", str(c.SCRIPTS / "weighted.py"), "worker"],
                            input=json.dumps({"serial": int(packet[1:]), "bodies": bodies}), text=True,
                            capture_output=True, check=False, env={**os.environ, **dict.fromkeys(THREAD_VARS, "1")})
    if result.returncode == -signal.SIGXCPU:
        return packet, {"status": "unknown", "cap": "SIGXCPU", "cpu_seconds": c.BUDGET}
    if result.returncode:
        raise RuntimeError(f"{packet} failed with {result.returncode} {result.stderr}")
    return packet, json.loads(result.stdout)


def select():
    started, wall = c.utc(), perf_counter()
    path = c.datafile(COHORT, "training")
    c.verify(path, c.load(c.receipt(COHORT, "inputs"))["files"]["training"])
    training = c.load(path)
    with ThreadPoolExecutor(max_workers=2) as pool:
        rows = dict(pool.map(run_worker, training.items()))
    out = c.receipt(COHORT, "selection")
    c.save(out, {"started_utc": started, "sealed_utc": c.utc(), "wall_seconds": perf_counter() - wall,
                 "packets": rows, "training": c.record(path), "budget_cpu_seconds": c.BUDGET})
    c.save(c.receipt(COHORT, "selection_seal"), {"selection": c.record(out), "utc": c.utc()})
    print(f"Sealed four training-only selections on {len(rows)} packets", flush=True)


def predict():
    started, wall = c.utc(), perf_counter()
    selection = c.receipt(COHORT, "selection")
    c.verify(selection, c.load(c.receipt(COHORT, "selection_seal"))["selection"])
    holdout = c.datafile(COHORT, "holdout")
    c.verify(holdout, c.load(c.receipt(COHORT, "inputs"))["files"]["holdout"])
    blinded = c.load(holdout)
    chosen = c.load(selection)["packets"]
    predictions = {}
    for key, row in chosen.items():
        predictions[key] = {}
        for menu, menu_row in row.get("menus", {}).items():
            winner = menu_row["selected"]
            per_arm = {}
            for arm, bodies in blinded[key].items():
                per_arm[arm] = profile(bodies, winner["phase"], tuple(map(int, winner["chart"]))) if winner else None
            predictions[key][menu] = per_arm
    out = c.receipt(COHORT, "predictions")
    c.save(out, {"started_utc": started, "sealed_utc": c.utc(), "wall_seconds": perf_counter() - wall,
                 "selection": c.record(selection), "holdout": c.record(holdout), "packets": predictions})
    c.save(c.receipt(COHORT, "prediction_seal"), {"profiles": c.record(out), "utc": c.utc()})
    print(f"Sealed all paired profile predictions", flush=True)


def grade():
    started, wall = c.utc(), perf_counter()
    path = c.receipt(COHORT, "predictions")
    c.verify(path, c.load(c.receipt(COHORT, "prediction_seal"))["profiles"])
    readout = c.load(path)
    select_path = c.receipt(COHORT, "selection")
    c.verify(select_path, readout["selection"])
    selections = c.load(select_path)["packets"]
    inputs = c.load(c.receipt(COHORT, "inputs"))["files"]
    raw = {}
    for name in ("training", "holdout", "answers"):
        path = c.datafile(COHORT, name)
        c.verify(path, inputs[name])
        raw[name] = c.load(path)
    counters, rows = {menu: Counter() for menu in MENUS}, {}
    unknown = 0
    for key, selected in selections.items():
        training, arms, truth = (raw[name][key] for name in ("training", "holdout", "answers"))
        realized = check_construction(training, arms, truth)
        rows[key] = {"status": selected["status"], "true_phase": truth["phase"], "audited_control_scores": realized}
        if selected["status"] == "unknown":
            unknown += 1
            continue
        true_candidate = (truth["phase"], "".join(map(str, c.prior.canonical(truth["chart"]))))
        items = {}
        for name, menu in selected["menus"].items():
            choices = replay_selection(training, menu)
            counters[name]["true_in_menu"] += true_candidate in choices
            counters[name]["nonempty"] += bool(choices)
            counters[name]["distinct_witnesses"] += len(choices)
            items[name] = {"true_in_menu": true_candidate in choices, "witnesses": len(choices), "arms": {}}
            if not choices:
                continue
            chosen = menu["selected"]
            phase, chart = chosen["phase"], tuple(map(int, chosen["chart"]))
            for arm, bodies in arms.items():
                replay = packed_profiles(bodies, phase, chart)
                assert replay == readout["packets"][key][name][arm]
                score = independent_score(bodies, phase, chart, replay)
                exact = phase == truth["phase"] and replay == truth["profiles"][arm]
                passed = accepts(score) and (arm != "plant" or exact)
                counters[name][arm] += passed
                counters[name][f"{arm}_observable"] += accepts(score)
                counters[name][f"{arm}_matched_profiles"] += matching_cells(replay, truth["profiles"][arm])
                items[name]["arms"][arm] = {**score, "exact": exact, "pass": passed}
            counters[name]["plant_pass_with_true_in_menu"] += items[name]["arms"]["plant"]["pass"] and true_candidate in choices
        rows[key]["menus"] = items
    aim = counters["combined"]
    if aim["plant"] >= 12 and max(aim["swap"], aim["rotation"]) + unknown <= 1:
        verdict = "TOOL"
    elif aim["plant"] + unknown < 12 or max(aim["swap"], aim["rotation"]) > 1:
        verdict = "NOTHING"
    else:
        verdict = "UNCLEAR"
    c.save(c.receipt(COHORT, "grade"), {
        "started_utc": started, "ended_utc": c.utc(), "wall_seconds": perf_counter() - wall,
        "combined_verdict": verdict, "unknown": unknown, "counts": {name: dict(value) for name, value in counters.items()},
        "packets": rows,
    })
    print(verdict, {name: dict(value) for name, value in counters.items()}, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("generate", "select", "worker", "predict", "grade"))
    stage = parser.parse_args().stage
    if stage == "worker":
        worker(json.load(sys.stdin))
    else:
        {"generate": generate, "select": select, "predict": predict, "grade": grade}[stage]()
