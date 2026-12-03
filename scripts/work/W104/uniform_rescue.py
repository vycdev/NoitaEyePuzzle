"""Independent exact follow-up on a fixed subset of capped uniform cells."""

import argparse
import itertools
import json
import resource
import signal
import subprocess
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from time import perf_counter, process_time

import common as c
import phase_certify as pc


CELLS = ("independent_uniform", "shared_uniform")


def alternate(sizes, bodies, phase, blocked):
    model, glyphs = pc.phase_model(sizes, bodies, phase)
    for key in blocked:
        model.add(sum(row[cls] for row, cls in zip(glyphs, key)) < len(glyphs))
    solver = pc.cp_model.CpSolver()
    solver.parameters.num_search_workers = 1
    solver.parameters.random_seed = pc.SEED
    status = solver.solve(model)
    if status in (pc.cp_model.OPTIMAL, pc.cp_model.FEASIBLE):
        chart = tuple(next(cls for cls, var in enumerate(row) if solver.value(var)) for row in glyphs)
        return {"status": "alternate", "chart": chart}
    if status == pc.cp_model.INFEASIBLE:
        return {"status": "unique" if len(blocked) == 1 else "exhausted"}
    if status == pc.cp_model.UNKNOWN:
        return {"status": "unknown"}
    raise RuntimeError(solver.response_stats())


def tiny():
    cases = 0
    for serial, (sizes, bodies) in enumerate(c.prior.tiny_cases()):
        if serial % 7:
            continue
        phase = serial % 3
        keys = [chart for chart in itertools.product(range(3), repeat=sum(sizes))
                if tuple(chart.count(cls) for cls in range(3)) == sizes
                and (sizes[0] != sizes[1] or c.prior.canonical(chart) == chart)
                and c.prior.valid(c.prior.split_score(bodies, phase, chart))]
        if not keys:
            continue
        for blocked in (keys[:1], keys):
            value = alternate(sizes, bodies, phase, blocked)
            if set(keys) > set(blocked):
                assert value["status"] == "alternate" and value["chart"] in set(keys) - set(blocked)
            else:
                assert value["status"] in {"unique", "exhausted"}
            cases += 1
    return cases


def worker(payload):
    resource.setrlimit(resource.RLIMIT_CPU, (pc.PHASE_CPU_LIMIT, pc.PHASE_CPU_LIMIT + 1))
    row = alternate(c.SIZES, payload["bodies"], payload["phase"], [payload["blocked"]])
    cpu = process_time()
    if cpu >= pc.PHASE_CPU_LIMIT:
        row = {"status": "unknown", "cap": "measured"}
    print(json.dumps({**row, "cpu_seconds": cpu}), flush=True)


def check(task):
    key, label, payload = task
    result = subprocess.run([sys.executable, "-B", str(c.SCRIPTS / "uniform_rescue.py"), "worker"],
                            input=json.dumps(payload), text=True, capture_output=True, check=False)
    if result.returncode == -signal.SIGXCPU:
        row = {"status": "unknown", "cap": "SIGXCPU", "cpu_seconds": pc.PHASE_CPU_LIMIT}
    elif result.returncode:
        raise RuntimeError(f"{key} {label} failed with {result.returncode} {result.stderr}")
    else:
        row = json.loads(result.stdout)
    return key, label, row


def main():
    import ambiguity
    from grade import independent_score, packed_profiles

    started, wall = c.utc(), perf_counter()
    cases = tiny()
    train = c.datafile("factorial", "training")
    c.verify(train, c.load(c.receipt("factorial", "inputs"))["files"]["training"])
    training = c.load(train)
    previous = c.receipt("factorial", "selection")
    c.verify(previous, c.load(c.receipt("factorial", "selection_seal"))["selection"])
    results = c.load(previous)["packets"]
    tasks, records = [], {}
    for key in sorted(training)[:16]:
        item = training[key]
        records[key] = {}
        planted = c.prior.canonical(item["chart"])
        for name in CELLS:
            before = results[key]["cells"][name]
            keys = [tuple(map(int, x)) for x in before["chart_set"]]
            assert planted in keys
            if len(keys) > 1:
                records[key][name] = {"status": "alternate", "retained": True}
            elif before["status"] == "complete":
                records[key][name] = {"status": "unique", "retained": True}
            else:
                tasks.append((key, name, {"bodies": item["cells"][name], "phase": item["phase"], "blocked": planted}))
    with ThreadPoolExecutor(max_workers=2) as pool:
        for key, name, row in pool.map(check, tasks):
            if row["status"] == "alternate":
                packet = training[key]
                chart, bodies, phase = row["chart"], packet["cells"][name], packet["phase"]
                assert tuple(chart.count(cls) for cls in range(3)) == c.SIZES
                assert tuple(chart) == c.prior.canonical(chart)
                assert tuple(chart) != c.prior.canonical(packet["chart"])
                assert ambiguity.prefix_identity(ambiguity.triplet_labels(bodies, phase), chart)
                valid = independent_score(bodies, phase, chart, packed_profiles(bodies, phase, chart))
                assert valid["illegal"] == valid["broken"] == 0
            records[key][name] = row
    totals = {name: dict(Counter(row[name]["status"] for row in records.values())) for name in CELLS}
    c.save(c.receipt("uniform", "audit"), {"started_utc": started, "ended_utc": c.utc(),
           "wall_seconds": perf_counter() - wall, "tiny_checks": cases, "new_queries": len(tasks),
           "counts": totals, "packets": records})
    print(totals, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("run", "worker"))
    if parser.parse_args().stage == "worker":
        worker(json.load(sys.stdin))
    else:
        main()
