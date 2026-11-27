"""Bounded reproduction and stall diagnosis on the opened W4 practice decks."""

from datetime import datetime, timezone
from itertools import combinations
import json
import os
from pathlib import Path
import subprocess
import sys

from cd1917_intake import ROOT, awake, pin, read, support, write
from cd1917_run import wire
from dw1923_run import verified
from ls1925_run import setup
from rs1931_run import collect, result_row

OUT = ROOT / "results/jointstall_1932_20261127"
WORK = OUT / "generated"
PARENT = ROOT / "results/restarts_1931_20261127"
LEARN = ROOT / "results/learnfree_1925_20261127"
DECK = ROOT / "results/deckwithheld_1923_20261127"
NAME = "FA-360"
BUILD = ["clang++", "-std=c++20", "-O3", "-Wall", "-Wextra", "-Werror"]
os.environ.update(TMPDIR=str(WORK / "tmp"), PYTHONPYCACHEPREFIX=str(WORK / "tmp/pycache"),
                  OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1", VECLIB_MAXIMUM_THREADS="1")


def record(label, **fields):
    path = OUT / (label + ".json")
    assert not path.exists(), path
    elapsed = awake() - read(OUT / "START.json")["awake_origin"]
    write(path, dict(utc=datetime.now(timezone.utc).isoformat(timespec="milliseconds"),
                     awake_seconds=round(elapsed, 3), **fields))
    print(label, round(elapsed, 3), flush=True)


def begin(stage, seconds):
    start = read(OUT / "START.json")["awake_origin"]
    deadline = min(awake() + seconds, start + 10_800 - 180)
    assert awake() < deadline
    record(f"STAGE{stage}_START", deadline=deadline)
    return deadline


def deadline_for(stage):
    deadline = read(OUT / f"STAGE{stage}_START.json")["deadline"]
    if awake() >= deadline:
        raise TimeoutError(f"Stage {stage} awake time expired")
    return deadline


def stage0():
    deadline_for(0)
    freeze = read(PARENT / "FREEZE.json")
    learn = read(LEARN / "ls1925_FREEZE.json")
    deck = read(DECK / "dw1923_FREEZE.json")
    specs = [freeze[x] for x in ("source", "binary", "patch", "controller")]
    specs.extend(learn[x] for x in ("source", "binary", "patch"))
    specs.extend(deck[x] for x in ("source", "binary", "patch"))
    specs.extend(read(PARENT / "RETENTION.json")["witnesses"])
    for case in freeze["cases"].values():
        specs.append(case["shuffle_packet"])
        for rung in case["ladder"].values():
            specs.extend((rung["wire"], rung["shuffle"]))
    for name in (NAME, "FB-360"):
        for field in ("packet", "truth"):
            path = ROOT / f"generated/learnfree_1925/inputs/dw1923_{name}_{field}.json"
            spec = deck["local_input_materials"][name][field]
            verified(spec, path)
            specs.append(pin(path))
    for spec in specs:
        verified(spec)
    for folder, names in ((PARENT, ("FREEZE", "STAGE1", "PILOT_K4", "RETENTION")),
                          (LEARN, ("ls1925_FREEZE", "ls1925_SCOPE_ACCOUNTING", "ls1925_AMBIGUITY_PROOF")),
                          (DECK, ("dw1923_FREEZE",))):
        specs.extend(pin(folder / (name + ".json")) for name in names)
    results = {}
    for k in (2, 4):
        puzzle = verified(freeze["cases"][NAME]["ladder"][str(k)]["wire"])
        output = collect(WORK / f"stage0_k{k}", puzzle, 15)
        results[str(k)] = result_row(output, setup(NAME, k), seed=0)
    k2, k4 = results["2"], results["4"]
    prior = read(PARENT / "STAGE1.json")["replay"]
    assert k2["grade"]["status"] == "READ" and k2["grade"]["messages_replayed"] == 9
    assert k2["arc_trials"] == prior["grade"]["arc_trials"] == 187226
    assert k2["evidence"]["witnesses"]["sha256"] == prior["seal"]["witnesses"]["sha256"]
    assert k4["native_status"] == "CAPPED" and k4["cap_cause"] == "CPU"
    assert (k4["max_static_routes_matched"], k4["static_routes"]) == (343, 461)
    record("STAGE0", status="PASS", pins=specs, runs=results)
    begin(1, 2400)


def trial(label, config, cap, deadline, *, binary, seed=0, extra=(), puzzle=None, control=False):
    folder = WORK / label
    folder.mkdir()
    if puzzle is None:
        puzzle = folder / "puzzle.txt"
        packet, _, reset, policy = config
        wire(puzzle, packet, reset, policy)
    keys, stats, clauses = (folder / f for f in ("keys.jsonl", "stats.json", "nogoods.jsonl"))
    args = [str(binary), "first", str(puzzle), str(keys), str(stats), str(cap), "0",
            str(deadline), str(folder / "unused.json"), str(clauses), "-1", str(seed), "0", "0", *extra]
    if awake() >= deadline:
        raise TimeoutError(label)
    with (folder / "native.log").open("x") as log:
        subprocess.run(args, check=True, stdout=log, stderr=log, timeout=deadline-awake()+3)
    return result_row(collect(folder, puzzle, cap), config, seed=seed, control=control)


def oracle(rows):
    packet, truth, reset, policy = setup(NAME, 4)
    for x in rows:
        assert policy[x][0] == -1
        policy[x] = (0, support(truth["T"][x]))
    return packet, truth, reset, policy


def supplies(groups):
    deadline = deadline_for(1)
    binary = verified(read(PARENT / "FREEZE.json")["binary"])
    for rows in groups:
        label = "supply_" + "_".join(map(str, rows))
        config = oracle(rows)
        folder = WORK / label
        if (OUT / (label + ".json")).exists():
            continue
        if (folder / "seal.json").exists():
            seal = read(folder / "seal.json")
            keys = [json.loads(line) for line in (folder / "keys.jsonl").read_text().splitlines()]
            assert len(keys) == seal["native"]["keys"]
            result = result_row((seal, keys, folder / "nogoods.jsonl"), config, seed=0)
        else:
            result = trial(label, config, 60, deadline, binary=binary)
        record(label, supplied=list(rows), **{"solver_awake_seconds" if k == "awake_seconds" else k: v
                                            for k, v in result.items()})


def singles():
    supplies((x,) for x, (mode, _) in enumerate(setup(NAME, 4)[3]) if x and mode == -1)


def pairs(rows):
    supplies(list(combinations(rows, 2))[:15])


def finish_diagnosis():
    deadline_for(1)
    trace = read(OUT / "TRACE_AND_COUNTS.json")
    rows = trace["route"]["free_rows"]
    free = [x for x, (mode, _) in enumerate(setup(NAME, 4)[3]) if x and mode == -1]
    groups = [(x,) for x in free] + list(combinations(rows, 2))[:15]
    results = []
    for group in groups:
        label = "supply_" + "_".join(map(str, group))
        path = OUT / (label + ".json")
        result = read(path)
        assert result["supplied"] == list(group)
        if result["native_status"] == "CAPPED":
            assert result["cap_cause"] == "CPU", result
        results.append({key: result[key] for key in (
            "supplied", "native_status", "max_static_routes_matched", "static_routes",
            "search_cpu_seconds", "solver_cpu_seconds", "arc_trials", "grade", "nogood_audit", "evidence")})
    winners = [trial["supplied"] for trial in results
               if set(trial["supplied"]) <= set(rows) and trial["grade"]["status"] == "READ"]
    record("STALL", status="GATE_D_PASS" if winners else "GATE_D_CLOSED", free_rows=free,
           winning_trace_subsets=winners, supply_runs=results, **{
               key: val for key, val in trace.items() if key not in ("status", "utc", "awake_seconds")
           }, total_supply_solver_cpu_seconds=round(sum(t["solver_cpu_seconds"] for t in results), 6))


if __name__ == "__main__":
    command, *args = sys.argv[1:]
    if command == "pairs":
        pairs(tuple(map(int, args)))
    else:
        {"stage0": stage0, "singles": singles, "finish_diagnosis": finish_diagnosis}[command]()
