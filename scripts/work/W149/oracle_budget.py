"""Compare direct queries with a census when the legal starting chart is supplied."""

import argparse
import json
import os
import random
import resource
import signal
import subprocess
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from time import perf_counter, process_time

import run
import common as c
import opaque
from generate import rotation_control, swap_neighborhood

import audit
import model
import replay


NCASES = 16
CPU_PER_METHOD = 32


def data(stage):
    return run.GENERATED / f"oracle_budget_{stage}.json"


def receipt(stage):
    return run.RESULTS / f"oracle_budget_{stage}.json"


def uniform_packet(seeds):
    source = opaque.OpaqueSource(seeds, exponent=0)
    bodies, states = source.generate_tree()
    streams = [list(body.labels) for body in bodies]
    plant = streams[6:]
    minimum, swaps, histogram = swap_neighborhood(plant, source.chart, source.phase, opaque.PROTECT)
    body, a, b = random.Random(seeds[3]).choice(swaps)
    swapped = [row.copy() for row in plant]
    swapped[body][a], swapped[body][b] = swapped[body][b], swapped[body][a]
    rotated, record = rotation_control(plant, opaque.PROTECT - 19, random.Random(seeds[4]))
    arms = {"plant": plant, "swap": swapped, "rotation": rotated}
    truth = {"phase": source.phase, "chart": source.chart, "states": states, "ranks": source.groups,
             "classes": [row.classes for row in bodies], "seeds": seeds,
             "swap": {"edit": (body, a, b), "violations": minimum, "menu": histogram},
             "rotation": record,
             "profiles": {arm: opaque.profile_answers(values, source.chart, source.phase)
                          for arm, values in arms.items()}}
    return streams[:6], arms, truth


def generate():
    start, wall = c.utc(), perf_counter()
    protocol = run.GENERATED / "oracle_budget_protocol.md"
    with protocol.open("xb") as f:
        f.write(run.NOTE.read_bytes())
    frozen = {"protocol": c.record(protocol),
              "sources": {str(p.relative_to(run.ROOT)): c.record(p)
                          for p in run.source_paths() + [run.SCRIPTS / "oracle_budget.py", run.SCRIPTS / "replay.py"]}}
    c.save(receipt("freeze"), {"utc": c.utc(), **frozen})
    tasks, answers = {}, {}
    for case in range(NCASES):
        key = f"u{case:02d}"
        training, arms, truth = uniform_packet(run.seeds(case, "oracle_budget"))
        tasks[key] = {"training": training, "phase": truth["phase"], "chart": c.prior.canonical(truth["chart"]),
                      "query": [{arm: run.slice_queries(body, phase) for arm, body in arms.items()}
                                for phase in range(3)]}
        answers[key] = {"arms": arms, "truth": truth}
    c.save(data("tasks"), tasks)
    c.save(data("answers"), answers)
    c.save(receipt("inputs"), {"began_utc": start, "sealed_utc": c.utc(), "wall_seconds": perf_counter() - wall,
           "freeze": c.record(receipt("freeze")), "files": {p: c.record(data(p)) for p in ("tasks", "answers")}})


def load(stage, files):
    c.verify(data(stage), files[stage])
    return c.load(data(stage))


def inputs():
    manifest = c.load(receipt("inputs"))
    c.verify(receipt("freeze"), manifest["freeze"])
    frozen = c.load(receipt("freeze"))
    c.verify(run.GENERATED / "oracle_budget_protocol.md", frozen["protocol"])
    for name, metadata in frozen["sources"].items():
        c.verify(run.ROOT / name, metadata)
    return manifest["files"]


def enumerate_training(training, phase, known, deadline):
    charts = [tuple(known)]
    labels, clauses, _ = model.sat_search.model(c.SIZES, training, phase)
    with model.solver_for(clauses) as solver:
        solver.add_clause([-literal for literal in model.literals(labels, known)])
        while True:
            status = model.search(solver, [], deadline)
            if status is not True:
                return {"status": "complete" if status is False else "unknown", "charts": charts}
            if len(charts) >= 512:
                return {"status": "limit", "charts": charts}
            chart = model.chart_from_model(labels, solver.get_model())
            charts.append(chart)
            solver.add_clause([-literal for literal in model.literals(labels, chart)])


def worker():
    resource.setrlimit(resource.RLIMIT_CPU, (67, 68))
    row = json.load(sys.stdin)
    training, phase, known, query = (row[name] for name in ("training", "phase", "chart", "query"))
    start = process_time()
    direct = run.exact_forecast(training, query, phase, start + CPU_PER_METHOD, {phase: known})
    direct_cpu = process_time() - start
    start = process_time()
    census = enumerate_training(training, phase, known, min(start + CPU_PER_METHOD, 66))
    record = {"direct": direct, "census": census, "direct_cpu_seconds": direct_cpu,
              "census_cpu_seconds": process_time() - start, "cpu_seconds": process_time()}
    print(json.dumps(record), flush=True)


def packet(job):
    key, payload = job
    process = subprocess.run([sys.executable, "-B", __file__, "worker"], input=json.dumps(payload),
                             capture_output=True, text=True, check=False,
                             env={**os.environ, "TMPDIR": str(run.GENERATED), "OMP_NUM_THREADS": "1"})
    if process.returncode == -signal.SIGXCPU:
        row = {"cap": "SIGXCPU", "cpu_seconds": 67}
    else:
        if process.returncode != 0:
            raise RuntimeError(f"{key} oracle comparison exited with {process.returncode}\n{process.stderr}")
        row = json.loads(process.stdout)
        if row["cpu_seconds"] >= 67:
            row = {"cap": "measured", "cpu_seconds": row["cpu_seconds"]}
    print(f"oracle profile comparison {key} {row['cpu_seconds']:.2f} CPU s", flush=True)
    return key, row


def compare():
    start, wall = c.utc(), perf_counter()
    file_manifest = inputs()
    tasks = load("tasks", file_manifest)
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = dict(pool.map(packet, tasks.items()))
    c.save(data("predictions"), {"began_utc": start, "sealed_utc": c.utc(),
                                 "wall_seconds": perf_counter() - wall, "packets": results})
    c.save(receipt("seal"), {"utc": c.utc(), "files": {"predictions": c.record(data("predictions"))}})


def grade():
    begin, wall = c.utc(), perf_counter()
    forecasts = load("predictions", c.load(receipt("seal"))["files"])
    manifest = inputs()
    tasks = load("tasks", manifest)
    answers = load("answers", manifest)
    results, totals = {}, Counter()
    for key, scored in forecasts["packets"].items():
        totals["cpu_seconds"] += scored["cpu_seconds"]
        if "cap" in scored:
            results[key] = {"cap": scored["cap"]}
            totals["caps"] += 1
            continue
        training, phase, start, queries = (tasks[key][name] for name in ("training", "phase", "chart", "query"))
        arms, truth = (answers[key][name] for name in ("arms", "truth"))
        opaque.audit_tree(training, arms, truth)
        assert tuple(start) == c.prior.canonical(truth["chart"]) and phase == truth["phase"]
        assert truth["seeds"] == run.seeds(int(key[1:]), "oracle_budget")
        audit.verify_queries(queries, arms)
        direct, census = scored["direct"], scored["census"]
        audit.replay_probe(training, queries, direct)
        charts = [tuple(values) for values in census["charts"]]
        assert len(charts) == len(set(charts))
        assert all(audit.valid_chart(c.SIZES, training, phase, key) for key in charts)
        actual = audit.reference(arms, phase, start)
        results[key] = row = {
            "phase": phase, "chart_status": census["status"], "chart_count": len(charts),
            "direct_batches": [x["status"] for x in direct["probe"]["batches"]],
            "direct_unresolved": len(direct["probe"]["unresolved"]),
            "direct_cpu_seconds": scored["direct_cpu_seconds"], "census_cpu_seconds": scored["census_cpu_seconds"],
            "arms": {},
        }
        totals["census_" + census["status"]] += 1
        totals["known_legal_charts"] += len(charts)
        totals["direct_resolved"] += row["direct_unresolved"] == 0
        for arm, profiles in direct["arms"].items():
            stats = audit.summarize_arm(profiles, actual[arm], True)
            assert stats["wrong_profiles"] == 0
            row["arms"][arm] = stats
            totals[f"direct_{arm}_profiles"] += stats["profiles"]
            totals[f"direct_{arm}_passes"] += stats["accept"]
            if census["status"] == "complete":
                inherited = replay.agreement(queries[phase][arm], charts)
                assert all(row in agreed for output, agreed in zip(profiles, inherited) for row in output)
                if not row["direct_unresolved"]:
                    assert inherited == profiles
        totals["grouped_coverage_18"] += row["arms"]["plant"]["profiles"] >= 18
        totals["grouped_18_with_census_incomplete"] += (row["arms"]["plant"]["profiles"] >= 18
                                                       and census["status"] != "complete")
    c.save(receipt("grade"), {
        "began_utc": begin, "ended_utc": c.utc(), "wall_seconds": perf_counter() - wall,
        "forecast_wall_seconds": forecasts["wall_seconds"], "totals": dict(totals), "packets": results})
    print(dict(totals), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("generate", "compare", "grade", "worker"))
    {"generate": generate, "compare": compare, "grade": grade, "worker": worker}[parser.parse_args().stage]()
