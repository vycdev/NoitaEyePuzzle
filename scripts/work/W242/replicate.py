"""Fresh matched replication of the spectral and projected-split proof schedules."""

import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from time import perf_counter

import work as w
import check
import conditional
import plant
import shared as s
import two_sided
import verify

COHORT = "W242_split_replica"
METHODS = ("plain", "spectral", "split")


def bulk(name):
    return w.bulk(f"replica_{name}")


def receipt(name):
    return w.receipt(f"replica_{name}")


def generate():
    begin, wall = s.utc(), perf_counter()
    protocol = w.GENERATED / "replica_protocol.md"
    with protocol.open("xb") as dst:
        dst.write(w.NOTE.read_bytes())
    sources = w.source_records([w.HERE / x for x in ("work.py", "replicate.py", "split.py", "verify.py")]
                                + [w.HERE.parent / "W067/spectral.py"])
    freeze = {"utc": begin, "note": s.record(protocol), "source": {**s.source_manifest(), **sources},
              "cohort": COHORT, "cases": s.CASES, "cap": 25}
    s.save(receipt("freeze"), freeze)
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
    s.save(receipt("inputs"), {"began": begin, "sealed": s.utc(), "wall_seconds": perf_counter()-wall,
                               "freeze": s.record(receipt("freeze")), "enrolled": sum(x is not None for x in tasks.values()),
                               "files": {name: s.record(bulk(name)) for name in files}})
    print(f"Generated {sum(x is not None for x in tasks.values())}/{s.CASES} fresh replication sets", flush=True)


def inputs():
    receipt_data = s.load(receipt("inputs"))
    freeze = s.checked(receipt("freeze"), receipt_data["freeze"])
    assert s.record(w.GENERATED / "replica_protocol.md") == freeze["note"]
    for path, digest in freeze["source"].items():
        assert s.record(s.ROOT / path) == digest
    return receipt_data["files"]


def run_job(item):
    key, task = item
    serial = int(key)
    shift = serial % len(METHODS)
    methods = (*METHODS[shift:], *METHODS[:shift])
    payload = {**task, "serial": serial}
    result = {}
    for mode in methods:
        if mode == "split":
            result[mode] = w.launch("child", payload, 25, script=w.HERE / "split.py")
        else:
            result[mode] = w.launch(mode, payload, 25)
    print(f"Fresh {key}: " + " ".join(f"{mode}={out['cpu_seconds']:.2f}" for mode, out in result.items()), flush=True)
    return key, result


def run():
    begin, wall = s.utc(), perf_counter()
    tasks = s.checked(bulk("tasks"), inputs()["tasks"])
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = dict(pool.map(run_job, ((key, task) for key, task in tasks.items() if task is not None)))
    sealed = s.utc()
    s.save(bulk("forecasts"), {"began": begin, "sealed": sealed, "wall_seconds": perf_counter()-wall,
                               "packets": results})
    s.save(receipt("seal"), {"utc": sealed, "forecasts": s.record(bulk("forecasts"))})


def forecasts():
    return s.checked(bulk("forecasts"), s.load(receipt("seal"))["forecasts"])


def valid_models(result, training, windows, answer, checks):
    phases = result.get("phases", [])
    for p, row in enumerate(phases):
        if row["status"] == "unsat":
            assert p != answer["phase"]
        # Also recompute the all-phase classification from the stored phase proofs.
        individual = row.get("individual")
        if individual is None:
            continue
        individual["ruled_out"] = {int(i): v for i, v in individual["ruled_out"].items()}
        for witness in individual["observations"]:
            chart = tuple(map(int, witness["chart"]))
            assert check.literal_legal_chart(s.SIZES, training, p, chart)
            assert witness["values"] == [int(check.literal_link(chart, win)) for win in windows[p]]
            checks["witnesses"] += 1
    if phases:
        assert two_sided.predict(phases, 36) == result["predictions"]


def grade():
    begin, wall = s.utc(), perf_counter()
    files = inputs()
    tasks, truth = [s.checked(bulk(name), files[name]) for name in ("tasks", "answers")]
    sealed = forecasts()
    previous = s.checked(w.bulk("answers"), w.inputs()["answers"])
    old_seeds = {seed for row in previous.values() for seed in row.get("seeds", [])}
    new_seeds = [seed for row in truth.values() for seed in row.get("seeds", [])]
    assert len(set(new_seeds)) == len(new_seeds) and not old_seeds.intersection(new_seeds)
    w.COHORT = COHORT
    totals = {mode: {arm: Counter() for arm in s.ARMS} for mode in METHODS}
    checked, packets = Counter(), {}
    for key, result in sealed["packets"].items():
        task, answer = tasks[key], truth[key]
        _, windows, actual = verify.replay_positions(key, task, answer, checked)
        row = {"phase": answer["phase"], "draws": answer["attempt"]+1, "methods": {}}
        for mode, run_result in result.items():
            valid_models(run_result, task["training"], windows, answer, checked)
            predictions = run_result.get("predictions", verify.UNKNOWN)
            for i, arm in enumerate(s.ARMS):
                states = predictions[i*12:(i+1)*12]
                scores = totals[mode][arm]
                scores.update(states)
                for state, flag in zip(states, actual[i*12:(i+1)*12]):
                    scores["false_positive"] += state == "forced_true" and not flag
                    scores["false_negative"] += state == "forced_false" and flag
                scores["eight_positive"] += states.count("forced_true") >= 8
                scores["eight_two_sided"] += states.count("forced_true") >= 8 and "forced_false" not in states
            stages = [{"status": r["status"], "witness": bool(r["witness"]),
                       "mask_attempts": len(r.get("mask_checks", []))} for r in run_result.get("phases", [])]
            row["methods"][mode] = {"predictions": predictions, "phase_rows": stages, "cpu": run_result["cpu_seconds"]}
        packets[key] = row
    split_eight = totals["split"]["plant"]["eight_positive"]
    gains = {mode: split_eight - totals[mode]["plant"]["eight_positive"] for mode in METHODS[:-1]}
    false = sum(totals["split"][arm]["false_positive"] for arm in s.ARMS[1:])
    qualified = split_eight >= 18 and min(gains.values()) >= 4 and false == 0
    s.save(receipt("grade"), {"began": begin, "ended": s.utc(), "wall_seconds": perf_counter()-wall,
                              "forecast_wall_seconds": sealed["wall_seconds"], "qualified": qualified,
                              "gains": gains, "totals": totals, "audited": dict(checked),
                              "disjoint_accepted_seeds": len(new_seeds), "packets": packets})
    print({"qualified": qualified, "gains": gains, "totals": totals}, flush=True)


def independent_replay():
    began, wall = s.utc(), perf_counter()
    tasks = s.checked(bulk("tasks"), inputs()["tasks"])
    sealed = forecasts()
    jobs = {}
    for key, result in sealed["packets"].items():
        winners = [row for row in result.values() if row.get("predictions", verify.UNKNOWN)[:12].count("forced_true") >= 8]
        if not winners:
            continue
        plan = []
        for p in range(3):
            rows = [winner["phases"][p] for winner in winners]
            projected = any(["projection", "unsat"] in row.get("attempts", [])
                            or row["status"] == "unsat" and row.get("projected_end") == "unsat" for row in rows)
            excluded = any(row["status"] == "unsat" for row in rows)
            batch = sorted({(int(i), val) for row in rows
                            for i, val in row.get("individual", {}).get("ruled_out", {}).items()})
            plan.append({"projected": projected, "empty": excluded, "batch": batch, "joint": []})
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
    s.save(receipt("proof"), {"began": began, "ended": s.utc(), "wall_seconds": perf_counter()-wall,
                              "cap": verify.REPLAY_CAP, "totals": dict(totals), "packets": results})
    print(dict(totals), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("generate", "run", "grade", "proof"))
    {"generate": generate, "run": run, "grade": grade, "proof": independent_replay}[parser.parse_args().stage]()
