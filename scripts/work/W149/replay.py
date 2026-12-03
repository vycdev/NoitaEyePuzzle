"""Independent deterministic triplet automaton and complete chart intersections."""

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
from time import perf_counter, process_time

import run
import common as c
from pysat.card import CardEnc, EncType
from pysat.formula import IDPool
from pysat.solvers import Glucose42

import audit


UNSET = 3


def transition(values, previous):
    counts = [values.count(cls) for cls in range(3)]
    if counts == [1, 1, 1]:
        return previous
    if 2 in counts and previous in (UNSET, counts.index(2)):
        return counts.index(0)
    return None


TRANSITIONS = {values: [transition(values, state) for state in range(4)]
               for values in itertools.product(range(3), repeat=3)}


def deterministic_model(sizes, bodies, phase):
    variables, clauses = IDPool(), []

    def onehot(length):
        row = tuple(variables.id() for _ in range(length))
        clauses.append(list(row))
        clauses.extend([-a, -b] for a, b in itertools.combinations(row, 2))
        return row

    labels = [onehot(3) for _ in range(sum(sizes))]
    for cls, size in enumerate(sizes):
        clauses.extend(CardEnc.equals([label[cls] for label in labels], size, vpool=variables,
                                      encoding=EncType.totalizer).clauses)
    if sizes[0] == sizes[1]:
        preceding = []
        for cls0, cls1, _ in labels:
            clauses.append([-cls1, *preceding])
            preceding.append(cls0)

    root = onehot(4)
    clauses.append([root[UNSET]])
    edges = {}
    for body in bodies:
        incoming = root
        for start in range(phase, len(body) - 2, 3):
            triple = tuple(body[start:start + 3])
            edge = (incoming, triple)
            if edge not in edges:
                outgoing = onehot(4)
                for values, branches in TRANSITIONS.items():
                    # A repeated glyph can't instantiate two different classes.
                    lookup = dict(zip(triple, values))
                    if any(lookup[g] != cls for g, cls in zip(triple, values)):
                        continue
                    escaped = [-labels[glyph][cls] for glyph, cls in lookup.items()]
                    if all(state is None for state in branches):
                        clauses.append(escaped)
                    else:
                        for state, target in enumerate(branches):
                            clause = [*escaped, -incoming[state]]
                            if target is not None:
                                clause.append(outgoing[target])
                            clauses.append(clause)
                edges[edge] = outgoing
            incoming = edges[edge]
    return labels, clauses, len(edges)


def ask(solver, deadline):
    while process_time() < deadline:
        solver.conf_budget(300)
        answer = solver.solve_limited()
        if answer is not None and process_time() < deadline:
            return answer
    return None


def extract(labels, solver):
    positive = {x for x in solver.get_model() if x > 0}
    return tuple(next(cls for cls, bit in enumerate(row) if bit in positive) for row in labels)


def search(sizes, bodies, phase, seconds=20, census_seconds=24, maximum=512):
    start = process_time()
    labels, clauses, distinct = deterministic_model(sizes, bodies, phase)
    result = {"phase": phase, "nodes": distinct, "clauses": len(clauses), "charts": []}
    with Glucose42(bootstrap_with=clauses) as solver:
        first = ask(solver, start + seconds)
        result["status"] = {True: "sat", False: "unsat", None: "unknown"}[first]
        result["first_cpu_seconds"] = process_time() - start
        if first is not True:
            return result
        read = process_time()
        census = "limit"
        while len(result["charts"]) < maximum:
            chart = extract(labels, solver)
            result["charts"].append("".join(map(str, chart)))
            solver.add_clause([-row[cls] for row, cls in zip(labels, chart)])
            answer = ask(solver, read + census_seconds)
            if answer is not True:
                census = "complete" if answer is False else "unknown"
                break
        result.update(census=census, census_cpu_seconds=process_time() - read, stats=solver.accum_stats())
    return result


def tiny():
    counts = Counter()
    begin, wall = c.utc(), perf_counter()
    for sizes, bodies in c.prior.tiny_cases():
        charts = [key for key in itertools.product(range(3), repeat=sum(sizes))
                  if tuple(key.count(cls) for cls in range(3)) == sizes
                  and (sizes[0] != sizes[1] or key == c.prior.canonical(key))]
        for phase in range(3):
            expected = {key for key in charts if audit.valid_classes(bodies, phase, key)}
            result = search(sizes, bodies, phase, seconds=2, census_seconds=2)
            observed = {tuple(map(int, key)) for key in result["charts"]}
            assert expected == observed
            assert len(observed) == len(result["charts"])
            assert result["status"] == ("sat" if expected else "unsat")
            if expected:
                assert result["census"] == "complete"
            counts["phases"] += 1
            counts["charts"] += len(observed)
    row = {"began_utc": begin, "ended_utc": c.utc(),
           "wall_seconds": perf_counter() - wall, "tests": dict(counts)}
    c.save(run.RESULTS / "replay_tiny.json", row)
    print(row, flush=True)


def worker():
    resource.setrlimit(resource.RLIMIT_CPU, (86, 87))
    bodies = json.load(sys.stdin)
    rows = [search(c.SIZES, bodies, phase) for phase in range(3)]
    print(json.dumps({"phases": rows, "cpu_seconds": process_time()}), flush=True)


def packet(job):
    key, bodies = job
    env = {**os.environ, "TMPDIR": str(run.GENERATED)}
    proc = subprocess.run([sys.executable, "-B", __file__, "worker"], env=env,
                          input=json.dumps(bodies), text=True, capture_output=True, check=False)
    if proc.returncode == -signal.SIGXCPU:
        row = {"phases": [], "cap": "SIGXCPU", "cpu_seconds": 86}
    else:
        if proc.returncode != 0:
            raise RuntimeError(f"{key} replay exited with {proc.returncode}\n{proc.stderr}")
        row = json.loads(proc.stdout)
        if row["cpu_seconds"] >= 86:
            row = {"phases": [], "cap": "measured", "cpu_seconds": row["cpu_seconds"]}
    print(f"replay {key} {row['cpu_seconds']:.2f} CPU s", flush=True)
    return key, row


def independent_census():
    start, wall = c.utc(), perf_counter()
    protocol = run.GENERATED / "replay_protocol.md"
    with protocol.open("xb") as f:
        f.write(run.NOTE.read_bytes())
    files = run.inputs()
    frozen = {"protocol": c.record(protocol),
              "source": c.record(run.SCRIPTS / "replay.py"), "training": files["training"]}
    c.save(run.RESULTS / "replay_freeze.json", {"utc": c.utc(), **frozen})
    training = run.load_input("training", files)
    with ThreadPoolExecutor(max_workers=2) as pool:
        rows = dict(pool.map(packet, training.items()))
    artifact = run.GENERATED / "chart_census.json"
    c.save(artifact, {"began_utc": start, "sealed_utc": c.utc(),
                      "wall_seconds": perf_counter() - wall, "packets": rows})
    c.save(run.RESULTS / "replay_seal.json", {"utc": c.utc(), "artifact": c.record(artifact)})


def read_census():
    path = run.GENERATED / "chart_census.json"
    c.verify(path, c.load(run.RESULTS / "replay_seal.json")["artifact"])
    return c.load(path)


def agreement(rows, charts):
    lists = []
    for body in rows:
        result = []
        for start, triple in body:
            profiles = {audit.literal_counts(triple, chart) for chart in charts}
            if len(profiles) == 1:
                result.append([start, *profiles.pop()])
        lists.append(result)
    return lists


def grade():
    begin, wall = c.utc(), perf_counter()
    files = run.inputs()
    census = read_census()
    training = run.load_input("training", files)
    queries = run.load_input("queries", files)
    main_phases, main_forecasts = (audit.sealed(name)["packets"] for name in ("choose", "forecast"))
    totals, results = Counter(), {}
    for packet, recorded in census["packets"].items():
        totals["cpu_seconds"] += recorded["cpu_seconds"]
        row = {"phases": [], "cpu_seconds": recorded["cpu_seconds"]}
        results[packet] = row
        for fresh, main in zip(recorded["phases"], main_phases[packet]["phases"]):
            phase = fresh["phase"]
            assert phase == main["phase"]
            status = fresh["status"]
            row["phases"].append({**{k: v for k, v in fresh.items() if k != "charts"},
                                  "charts": len(fresh["charts"])})
            totals["phase_" + status] += 1
            if status == "unknown":
                continue
            assert status == main["status"]
            charts = [tuple(map(int, x)) for x in fresh["charts"]]
            assert len(set(charts)) == len(charts)
            assert all(audit.valid_chart(c.SIZES, training[packet], phase, h) for h in charts)
            if fresh.get("census") != "complete":
                continue
            assert tuple(main["chart"]) in charts
            totals["completed_censuses"] += 1
            totals["charts"] += len(charts)
            totals["unique_chart"] += len(charts) == 1
            scores = {}
            for arm, bodies in queries[packet][phase].items():
                agreed = agreement(bodies, charts)
                expected = main_forecasts[packet]["exact"]["arms"][arm]
                assert agreed == expected
                intervals = audit.link_score(agreed)
                links, broken = audit.score_again(agreed)
                assert set(intervals["verified"]) == links and set(intervals["broken"]) == broken
                scores[arm] = {"profiles": sum(map(len, agreed)), "verified": len(links), "broken": len(broken)}
                totals["replayed_profiles"] += sum(map(len, agreed))
                totals["replayed_separated_links"] += len(links)
            row["scores"] = scores
        if not recorded["phases"]:
            totals["packet_caps"] += 1
    row = {"began_utc": begin, "ended_utc": c.utc(), "grading_wall_seconds": perf_counter() - wall,
           "census_wall_seconds": census["wall_seconds"], "totals": dict(totals), "packets": results}
    c.save(run.RESULTS / "replay_grade.json", row)
    print(row["totals"], flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("tiny", "census", "worker", "grade"))
    functions = {"tiny": tiny, "census": independent_census, "worker": worker, "grade": grade}
    functions[parser.parse_args().stage]()
