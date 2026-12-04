"""Holdout-compatible rivals with the original uniform training generator."""
import argparse
import hashlib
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
from math import floor
from time import perf_counter, process_time

import shared as s
import check
import plant
import solve
import two_sided
from experiment import canonical


COHORT = "natural_compatible"
PROTECTED = 21


def path(name, compact=False):
    return (s.RESULTS if compact else s.GENERATED) / f"{COHORT}_{name}.json"


def reemit(task, answer, serial):
    actual, phase = answer["chart"], answer["phase"]
    rng = Random(int.from_bytes(hashlib.sha256(
        f"W219/{COHORT}/{serial}/{answer['attempt']}/reserve".encode()).digest()[:8], "big"))
    original = task["arms"]["plant"]
    trace = [[actual[g] for g in body] for body in original]
    exposed = {glyph for body in original for glyph in body[:PROTECTED]}
    common = [[g for g, value in enumerate(actual) if value == cls] for cls in range(3)]
    targets = [[g for g in common[cls] if g not in exposed] for cls in range(3)]
    for pool in targets:
        rng.shuffle(pool)
    unique = {}
    for body, record in enumerate(answer["edits"]):
        operations = [record["swap"], *record["rotation"]]
        for pos in sorted(set(itertools.chain.from_iterable(operations))):
            cls = trace[body][pos]
            if not targets[cls]:
                return None
            glyph = targets[cls].pop()
            unique[body, pos] = glyph
            common[cls].remove(glyph)
    if min(map(len, common)) < 3:
        return None
    emitted = []
    for bi, body in enumerate(original):
        stream = body[:PROTECTED]
        for pos in range(PROTECTED, len(body)):
            cls = trace[bi][pos]
            if (bi, pos) in unique:
                glyph = unique[bi, pos]
            else:
                glyph = rng.choice([glyph for glyph in common[cls] if glyph != stream[-1]])
            stream.append(glyph)
        emitted.append(stream)
    arms = {"plant": emitted}
    alt = {}
    for arm in s.ARMS[1:]:
        witness = actual.copy()
        changed = [body.copy() for body in emitted]
        touched = set()
        for bi, record in enumerate(answer["edits"]):
            operations = [record["swap"]] if arm == "swap" else record["rotation"]
            for left, right in operations:
                a, b = changed[bi][left], changed[bi][right]
                assert a not in touched and b not in touched and a != b
                touched.update((a, b))
                changed[bi][left], changed[bi][right] = b, a
                witness[a], witness[b] = witness[b], witness[a]
        assert [[witness[glyph] for glyph in body] for body in changed] == trace
        assert check.literal_legal_chart(s.SIZES, changed, phase, canonical(witness))
        alt[arm] = canonical(witness)
        arms[arm] = changed
    return arms, alt, len(unique)


def generate():
    start, wall = s.utc(), perf_counter()
    protocol = s.GENERATED / "natural_compatible_protocol.md"
    with protocol.open("xb") as stream:
        stream.write(s.NOTE.read_bytes())
    s.save(path("freeze", True), {"utc": s.utc(), "protocol": s.record(protocol), "sources": s.source_manifest()})
    tasks, oracles, answers = {}, {}, {}
    for case in range(s.CASES):
        key = f"{case:02d}"
        task, answer = plant.packet(case, COHORT)
        tasks[key] = None
        answers[key], oracles[key] = answer, None
        if task is None:
            continue
        compatible = reemit(task, answer, case)
        if compatible is None:
            answer["reserve_unavailable"] = True
            continue
        arms, witnesses, unique = compatible
        tasks[key] = {"training": task["training"], "arms": arms}
        answers[key] = {**answer, "rival_baseline_witnesses": witnesses, "special_glyphs": unique}
        oracles[key] = {"phase": answer["phase"], "chart": canonical(answer["chart"])}
    stages = {"tasks": tasks, "oracle": oracles, "answers": answers}
    for name, value in stages.items():
        s.save(path(name), value)
    s.save(path("inputs", True), {"began": start, "sealed": s.utc(), "wall_seconds": perf_counter() - wall,
           "freeze": s.record(path("freeze", True)), "files": {name: s.record(path(name)) for name in stages}})
    print(f"Generated {sum(item is not None for item in tasks.values())}/{s.CASES} holdout-compatible sets")


def input_receipt():
    receipt = s.load(path("inputs", True))
    freeze = s.checked(path("freeze", True), receipt["freeze"])
    for filename, digest in freeze["sources"].items():
        assert s.record(s.ROOT / filename) == digest, filename
    assert s.record(s.GENERATED / "natural_compatible_protocol.md") == freeze["protocol"]
    return receipt["files"]


def joint_worker(training, arms):
    start = process_time()
    phase_results = []
    for phase in range(3):
        windows = s.queries(arms, phase)
        labels, clauses, top = solve.sat_search.model(s.SIZES, training, phase)
        decisions = {}
        with solve.w149.solver_for(clauses) as solver:
            encoder = solve.LinkClauses(labels, top, solver)
            for i, arm in enumerate(s.ARMS):
                now = process_time()
                share = max(0, start + 27 - now) / (9 - (phase * 3 + i))
                decisions[arm] = two_sided.joint(windows[i * 12:(i + 1) * 12],
                                                 labels, encoder, solver, now + share)
        phase_results.append(decisions)
    return {"phases": phase_results}


def oracle_worker(training, arms, oracle):
    start = process_time()
    phase, chart = oracle["phase"], oracle["chart"]
    assert check.literal_legal_chart(s.SIZES, training, phase, chart)
    windows = s.queries(arms, phase)
    labels, clauses, top = solve.sat_search.model(s.SIZES, training, phase)
    with solve.w149.solver_for(clauses) as solver:
        enc = solve.LinkClauses(labels, top, solver)
        row = {"phase": phase, "status": "sat", "witness": "".join(map(str, chart))}
        two_sided.individual(windows, row, labels, enc, solver, start + 27, None)
        return {"predictions": two_sided.predict([row], len(windows)), "query": row["individual"]}


def replay_worker(payload):
    from joint_ablation import joint
    phase = payload["phase"]
    end = 59 - payload["earlier_cpu"]
    schedule = payload["selected"]
    results = {}
    for step, arm in enumerate(schedule):
        index = 12 * s.ARMS.index(arm)
        windows = s.queries(payload["arms"], phase)[index:index + 12]
        now = process_time()
        share = min(5, max(0, end - now) / (len(schedule) - step))
        row = joint(payload["training"], phase, windows, now + share)
        if row["status"] == "sat":
            raise ValueError(f"Veto contradicted by alternate {arm} chart {row['chart']}")
        results[arm] = row["status"]
    return {"results": results}


def worker(which):
    payload = json.load(sys.stdin)
    if which == "replay":
        cap = max(1, floor(60 - payload["earlier_cpu"]))
        resource.setrlimit(resource.RLIMIT_CPU, (cap, cap))
        data = replay_worker(payload)
    else:
        resource.setrlimit(resource.RLIMIT_CPU, (30, 30))
        training, arms = payload["training"], payload["arms"]
        data = joint_worker(training, arms) if which == "joint" else oracle_worker(training, arms, payload["oracle"])
    json.dump({"cpu_seconds": process_time(), **data}, sys.stdout, separators=(",", ":"))


def run_job(pair):
    key, (task, oracle) = pair
    if task is None:
        return key, {"unavailable": True}
    env = {**os.environ, "TMPDIR": str(s.GENERATED), "OPENBLAS_NUM_THREADS": "1",
           "OMP_NUM_THREADS": "1", "VECLIB_MAXIMUM_THREADS": "1"}
    def launch(which, payload, cap):
        run = subprocess.run([sys.executable, "-B", __file__, which], input=json.dumps(payload),
                             text=True, capture_output=True, env=env)
        if run.returncode in {-signal.SIGXCPU, -signal.SIGKILL}:
            return {"hard_cap": True, "cpu_seconds": cap}
        if run.returncode:
            raise RuntimeError(f"Case {key}/{which}: {run.returncode}\n{run.stderr}")
        return json.loads(run.stdout)

    results = {"joint": launch("joint", task, 30), "oracle": launch("oracle", {**task, "oracle": oracle}, 30)}
    selected = [arm for arm in s.ARMS[1:] if results["joint"].get("phases")
                and all(row[arm]["status"] == "unsat" for row in results["joint"]["phases"])]
    earlier = sum(row["cpu_seconds"] for row in results.values())
    if selected and earlier < 56:
        results["replay"] = launch("replay", {**task, "phase": oracle["phase"], "selected": selected,
                                             "earlier_cpu": earlier}, floor(60 - earlier))
    used = sum(row["cpu_seconds"] for row in results.values())
    print(f"Compatible {key}: {used:.2f} CPU s", flush=True)
    return key, results


def run():
    start, wall = s.utc(), perf_counter()
    files = input_receipt()
    tasks, oracles = [s.checked(path(stage), files[stage]) for stage in ("tasks", "oracle")]
    payload = {key: (task, oracles[key]) for key, task in tasks.items()}
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = dict(pool.map(run_job, payload.items()))
    s.save(path("forecasts"), {"began": start, "sealed": s.utc(), "wall_seconds": perf_counter() - wall,
                              "packets": results})
    s.save(path("seal", True), {"sealed": s.utc(), "forecasts": s.record(path("forecasts"))})


def grade():
    begin, wall = s.utc(), perf_counter()
    forecasts = s.checked(path("forecasts"), s.load(path("seal", True))["forecasts"])
    files = input_receipt()
    tasks, oracles, answers = [s.checked(path(name), files[name]) for name in ("tasks", "oracle", "answers")]
    totals = {arm: Counter() for arm in s.ARMS}
    audit, packets = Counter(), {}
    for key, found in forecasts["packets"].items():
        task, answer, oracle = tasks[key], answers[key], oracles[key]
        if task is None:
            audit["unavailable"] += 1
            continue
        arms, training, phase = task["arms"], task["training"], oracle["phase"]
        planted = oracle["chart"]
        assert phase == answer["phase"]
        assert tuple(planted) == canonical(answer["chart"])
        assert check.literal_legal_chart(s.SIZES, training + arms["plant"], phase, planted)
        all_bodies = training + arms["plant"]
        assert tuple(map(len, all_bodies)) == s.LENGTHS
        family = {i: group for group, members in enumerate(s.GROUPS) for i in members}
        close = {frozenset((first, held)) for first, _, held in s.GROUPS}
        for i, j in itertools.combinations(range(len(all_bodies)), 2):
            want = 8 if family[i] != family[j] else 20 if frozenset((i, j)) in close else 14
            assert check.same_prefix(all_bodies[i], all_bodies[j]) == want
        special = set()
        for bi, edit in enumerate(answer["edits"]):
            operations = [edit["swap"], *edit["rotation"]]
            marks = set(itertools.chain.from_iterable(operations))
            special.update(arms["plant"][bi][pos] for pos in marks)
        counts = Counter(itertools.chain.from_iterable(arms["plant"]))
        assert len(special) == answer["special_glyphs"]
        assert all(counts[glyph] == 1 for glyph in special)
        audit["reserved_glyphs"] += len(special)
        true_windows = s.queries(arms, phase)
        for arm in s.ARMS[1:]:
            chart = answer["rival_baseline_witnesses"][arm]
            assert check.literal_legal_chart(s.SIZES, arms[arm], phase, chart)
            plant_trace = [[planted[g] for g in body] for body in arms["plant"]]
            rival_trace = [[chart[g] for g in body] for body in arms[arm]]
            swapped_names = [[1 - c if c < 2 else c for c in body] for body in rival_trace]
            assert plant_trace in (rival_trace, swapped_names)
            for bi, (changed, original) in enumerate(zip(arms[arm], arms["plant"])):
                assert changed[:PROTECTED] == original[:PROTECTED] and Counter(changed) == Counter(original)
                assert all(a != b for a, b in zip(changed, changed[1:]))
                assert [max(row) for row in check.complete_body(planted, changed, phase)] == [
                    max(row) for row in check.complete_body(planted, original, phase)]
                same_edits = original.copy()
                edit = answer["edits"][bi]
                for left, right in ([edit["swap"]] if arm == "swap" else edit["rotation"]):
                    same_edits[left], same_edits[right] = same_edits[right], same_edits[left]
                assert changed == same_edits
            audit["holdout_only_replays"] += 1
        for arm, status in found.get("replay", {}).get("results", {}).items():
            audit[f"{arm}_alternate_veto_{status}"] += 1
        scored = {}
        if found["oracle"].get("hard_cap"):
            audit["oracle_hard_cap"] += 1
        for obs in found["oracle"].get("query", {}).get("observations", []):
            chart = tuple(map(int, obs["chart"]))
            assert check.literal_legal_chart(s.SIZES, training, phase, chart)
            assert [int(check.literal_link(chart, win)) for win in true_windows] == obs["values"]
            audit["oracle_witnesses"] += 1
        if found["joint"].get("hard_cap"):
            audit["joint_hard_cap"] += 1
        for i, arm in enumerate(s.ARMS):
            start, stop = 12 * i, 12 * (i + 1)
            truth = [check.literal_link(planted, win) for win in true_windows[start:stop]]
            assert sum(truth) == (12 if i == 0 else 9)
            target = [] if i == 0 else [4 * b + edit["target"] for b, edit in enumerate(answer["edits"])]
            assert [j for j, flag in enumerate(truth) if not flag] == target
            decisions = []
            for p, rows in enumerate(found["joint"].get("phases", [])):
                row = rows[arm]
                if row["status"] == "sat":
                    chart = tuple(map(int, row["chart"]))
                    assert check.literal_legal_chart(s.SIZES, training, p, chart)
                    windows = s.queries(arms, p)[start:stop]
                    assert all(check.literal_link(chart, win) for win in windows)
                    audit["joint_witness_replays"] += 1
                decisions.append(row["status"])
            joint_score = "sat" if "sat" in decisions else "veto" if decisions == ["unsat"] * 3 else "unknown"
            assert not (i == 0 and joint_score == "veto")
            states = found["oracle"].get("predictions", ["unknown"] * 36)[start:stop]
            for state, oracle_link in zip(states, truth):
                assert state != "forced_true" or oracle_link
                assert state != "forced_false" or not oracle_link
            counts = totals[arm]
            counts.update(states)
            counts[f"joint_{joint_score}"] += 1
            counts["positive_count_threshold"] += states.count("forced_true") >= 8
            counts["two_sided_threshold"] += states.count("forced_true") >= 8 and "forced_false" not in states
            scored[arm] = {"joint_phases": decisions, "individual_states": states}
        packets[key] = {"phase": phase, "attempt": answer["attempt"], "arms": scored,
                        "special_glyphs": answer["special_glyphs"],
                        "cpu_seconds": sum(row["cpu_seconds"] for row in found.values())}
    passed = (totals["plant"]["joint_sat"] >= 18
              and min(totals[arm]["joint_veto"] for arm in s.ARMS[1:]) >= 22
              and not audit["unavailable"])
    output = {"began": begin, "ended": s.utc(), "wall_seconds": perf_counter() - wall,
              "forecast_wall_seconds": forecasts["wall_seconds"], "joint_threshold": passed,
              "audit": dict(audit), "totals": {arm: dict(x) for arm, x in totals.items()}, "packets": packets}
    s.save(path("grade", True), output)
    print({k: output[k] for k in ("joint_threshold", "audit", "totals")}, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("generate", "run", "grade", "joint", "oracle", "replay"))
    args = parser.parse_args()
    if args.stage in ("joint", "oracle", "replay"):
        worker(args.stage)
    else:
        {"generate": generate, "run": run, "grade": grade}[args.stage]()
