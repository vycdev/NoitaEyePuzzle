"""Check the two phases outside the sealed exact-rank nomination."""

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
from grade import independent_score, packed_profiles, unanimous
from ortools.sat.python import cp_model


PHASE_CPU_LIMIT = 22
SEED = 10407


def phase_model(sizes, bodies, phase):
    model = cp_model.CpModel()

    def onehot(name):
        options = [model.new_bool_var(f"{name}_{cls}") for cls in range(3)]
        model.add_exactly_one(options)
        return options

    glyphs = [onehot(f"glyph_{i}") for i in range(sum(sizes))]
    for cls, size in enumerate(sizes):
        model.add(sum(row[cls] for row in glyphs) == size)
    if sizes[0] == sizes[1]:
        for i, row in enumerate(glyphs):
            model.add(row[1] <= sum(before[0] for before in glyphs[:i]))
    for bi, body in enumerate(bodies):
        triples = [body[p:p + 3] for p in range(phase, len(body) - 2, 3)]
        states = [onehot(f"s_{bi}_{t}") for t in range(len(triples) + 1)]
        for t, triple in enumerate(triples):
            for cls in range(3):
                model.add(sum(glyphs[label][cls] for label in triple) == 1 + states[t][cls] - states[t + 1][cls])
        for size in (2, 4, 8, 16):
            for t in range(0, len(triples) - size + 1):
                counts = Counter(itertools.chain.from_iterable(triples[t:t + size]))
                for cls in range(3):
                    model.add_linear_constraint(sum(n * glyphs[label][cls] for label, n in counts.items()), size - 1, size + 1)
    return model, glyphs


def solve(sizes, bodies, phase):
    model, glyphs = phase_model(sizes, bodies, phase)
    solver = cp_model.CpSolver()
    solver.parameters.num_search_workers = 1
    solver.parameters.random_seed = SEED
    status = solver.solve(model)
    if status in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        chart = tuple(next(cls for cls, var in enumerate(row) if solver.value(var)) for row in glyphs)
        result = {"status": "witness", "chart": chart}
    elif status == cp_model.INFEASIBLE:
        result = {"status": "excluded"}
    elif status == cp_model.UNKNOWN:
        result = {"status": "unknown"}
    else:
        raise RuntimeError(solver.response_stats())
    return {**result, "branches": solver.num_branches, "conflicts": solver.num_conflicts}


def tiny():
    tested, found = 0, 0
    for serial, (sizes, bodies) in enumerate(c.prior.tiny_cases()):
        if serial % 7:
            continue
        keys = [chart for chart in itertools.product(range(3), repeat=sum(sizes))
                if tuple(chart.count(cls) for cls in range(3)) == sizes
                and (sizes[0] != sizes[1] or c.prior.canonical(chart) == chart)]
        for phase in range(3):
            expected = {key for key in keys if c.prior.valid(c.prior.split_score(bodies, phase, key))}
            answer = solve(sizes, bodies, phase)
            if expected:
                assert answer["status"] == "witness" and answer["chart"] in expected
                found += 1
            else:
                assert answer["status"] == "excluded"
            tested += 1
    return {"exhaustive_tiny_phases": tested, "tiny_witness_phases": found}


def worker(payload):
    resource.setrlimit(resource.RLIMIT_CPU, (PHASE_CPU_LIMIT, PHASE_CPU_LIMIT + 1))
    result = solve(c.SIZES, payload["bodies"], payload["phase"])
    cpu = process_time()
    if cpu >= PHASE_CPU_LIMIT:
        result = {"status": "unknown", "cap": "measured"}
    print(json.dumps({**result, "cpu_seconds": cpu}), flush=True)


def run_phase(bodies, phase):
    result = subprocess.run([sys.executable, "-B", str(c.SCRIPTS / "phase_certify.py"), "worker"],
                            input=json.dumps({"bodies": bodies, "phase": phase}), text=True,
                            capture_output=True, check=False)
    if result.returncode == -signal.SIGXCPU:
        return {"phase": phase, "status": "unknown", "cap": "SIGXCPU", "cpu_seconds": PHASE_CPU_LIMIT}
    if result.returncode:
        raise RuntimeError(f"Phase {phase} worker failed with {result.returncode} {result.stderr}")
    return {"phase": phase, **json.loads(result.stdout)}


def run_packet(task):
    packet, bodies, nominated = task
    rows = [run_phase(bodies, p) for p in range(3) if p != nominated]
    return packet, {"nominated": nominated, "rows": rows, "cpu_seconds": sum(x["cpu_seconds"] for x in rows)}


def select():
    wall, started = perf_counter(), c.utc()
    validation = tiny()
    dataset = "exact_rank"
    train = c.datafile(dataset, "training")
    c.verify(train, c.load(c.receipt(dataset, "inputs"))["files"]["training"])
    training = c.load(train)
    nominations = c.receipt(dataset, "selection")
    c.verify(nominations, c.load(c.receipt(dataset, "selection_seal"))["selection"])
    chosen = c.load(nominations)["packets"]
    tasks = [(packet, bodies, chosen[packet]["exact"]["phase"]) for packet, bodies in training.items()
             if chosen[packet]["status"] == "finished" and chosen[packet]["exact"]["status"] == "complete"]
    with ThreadPoolExecutor(max_workers=2) as pool:
        result = dict(pool.map(run_packet, tasks))
    path = c.receipt("phase", "selection")
    c.save(path, {"started_utc": started, "sealed_utc": c.utc(), "wall_seconds": perf_counter() - wall,
                 "nominations": c.record(nominations), "training": c.record(train), "tiny": validation,
                 "packets": result, "source": c.record(c.SCRIPTS / "phase_certify.py")})
    c.save(c.receipt("phase", "selection_seal"), {"selection": c.record(path), "utc": c.utc()})
    print(f"Sealed appended-phase queries for {len(result)} packets", flush=True)


def grade():
    import ambiguity

    wall, started = perf_counter(), c.utc()
    dataset = "exact_rank"
    path = c.receipt("phase", "selection")
    c.verify(path, c.load(c.receipt("phase", "selection_seal"))["selection"])
    chosen = c.load(path)
    nominations = c.receipt(dataset, "selection")
    c.verify(nominations, chosen["nominations"])
    ex = c.load(nominations)["packets"]
    inputs = c.load(c.receipt(dataset, "inputs"))["files"]
    raw = {}
    for name in ("training", "holdout", "answers"):
        query = c.datafile(dataset, name)
        c.verify(query, inputs[name])
        raw[name] = c.load(query)
    totals, results = Counter(), {}
    for packet, check in chosen["packets"].items():
        training, test, truth = (raw[name][packet] for name in ("training", "holdout", "answers"))
        nominated = check["nominated"]
        phase = truth["phase"]
        assert nominated == phase
        for row in check["rows"]:
            totals[row["status"]] += 1
            if row["status"] != "witness":
                continue
            chart = row["chart"]
            assert tuple(chart.count(cls) for cls in range(3)) == c.SIZES
            assert tuple(chart) == c.prior.canonical(chart)
            assert ambiguity.prefix_identity(ambiguity.triplet_labels(training, row["phase"]), chart)
            score = independent_score(training, row["phase"], chart, packed_profiles(training, row["phase"], chart))
            assert score["illegal"] == score["broken"] == 0
        statuses = set(row["status"] for row in check["rows"])
        charts = [tuple(map(int, key)) for key in ex[packet]["exact"]["legal"]]
        forecasts = [packed_profiles(test["plant"], phase, chart) for chart in charts]
        agreement = unanimous(forecasts, test["plant"])
        reference = truth["profiles"]["plant"]
        assert all(tuple(x) in set(map(tuple, actual)) for agree, actual in zip(agreement, reference) for x in agree)
        consensus = sum(map(len, agreement))
        positions = sum(map(len, reference))
        totals["nominated_consensus"] += consensus
        totals["all_positions"] += positions
        row = {"nominated_consensus": consensus, "positions": positions, "statuses": sorted(statuses)}
        if statuses == {"excluded"}:
            totals["certified_packets"] += 1
            totals["certified_positions"] += positions
            totals["certified_consensus"] += consensus
            row["certified_starts"] = [[cell[0] for cell in rows] for rows in agreement]
        elif "witness" in statuses:
            totals["multiple_phase_packets"] += 1
            row["certified_starts"] = [[], [], []]
        else:
            totals["uncertain_packets"] += 1
        results[packet] = row
    c.save(c.receipt("phase", "grade"), {"started_utc": started, "ended_utc": c.utc(),
           "wall_seconds": perf_counter() - wall, "totals": dict(totals), "packets": results})
    print(dict(totals), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("select", "worker", "grade"))
    stage = parser.parse_args().stage
    if stage == "worker":
        worker(json.load(sys.stdin))
    else:
        {"select": select, "grade": grade}[stage]()
