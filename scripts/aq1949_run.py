"""Run the incremental-queue and frozen-reader handoff on synthetic W4 packets."""

from collections import Counter
from datetime import datetime, timezone
from itertools import product
from math import prod
import argparse
import json
import os
from shutil import disk_usage
import subprocess

from aj1947_run import BUILD, DECK, JOINT, NAMES, RESTARTS, STALL
from aj1947_run import OUT as ARC
from cd1917_intake import ROOT, audit, awake, matched, pin, read, support, write
from cd1917_run import wire
from dw1923_run import score, verified

OUT = ROOT / "results/arcqueue_1949_20261127"
WORK = OUT / "generated"
SOURCE = WORK / "aq1949-v1.cpp"
BINARY = WORK / "aq1949-v1"
LIMITS = {0: 1200, 1: 3600, 2: 1800, 3: 3600, 4: 600}
HANDOFF_LIMIT = 64

os.environ.update(TMPDIR=str(WORK / "tmp"), TMP=str(WORK / "tmp"), TEMP=str(WORK / "tmp"),
                  OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1", MKL_NUM_THREADS="1",
                  VECLIB_MAXIMUM_THREADS="1")


def record(label, **fields):
    elapsed = awake() - read(OUT / "START.json")["awake_origin"]
    value = dict(utc=datetime.now(timezone.utc).isoformat(timespec="milliseconds"),
                 awake_seconds=round(elapsed, 3), **fields)
    path = OUT / f"{label}.json"
    if path.exists():
        raise FileExistsError(path)
    write(path, value)
    print(label, fields.get("status", ""), value["awake_seconds"], flush=True)
    return value


def begin(stage):
    start = read(OUT / "START.json")["awake_origin"]
    now = awake()
    deadline = min((start if stage == 0 else now) + LIMITS[stage], start + 14400 - 180)
    if now >= deadline:
        raise TimeoutError(f"Stage {stage} awake limit")
    record(f"STAGE{stage}_START", deadline=deadline, remaining_awake_seconds=deadline-now)
    return deadline


def check_clock(deadline):
    remaining = deadline - awake()
    if remaining <= 0:
        raise TimeoutError("Stage awake limit")
    return remaining


def materials(name):
    pins = read(ARC / "INTAKE_PINS.json")["local_materials"][name]
    dw = read(DECK)["local_input_materials"][name]
    for field, spec in pins.items():
        assert (spec["sha256"], spec["bytes"]) == (dw[field]["sha256"], dw[field]["bytes"])
    return tuple(read(verified(pins[field])) for field in ("packet", "truth", "mask"))


def development(name, count):
    packet, truth, _ = materials(name)
    ranking = read(DECK)["cases"][name + "_20"]["rows"]
    counts = frequencies(packet)
    expected = sorted(range(1, packet["a"]), key=lambda x: (-counts[x], x))[:20]
    assert ranking == expected
    kept = set(ranking[:max(0, packet["a"] - 1 - count)])
    policy = [(0, support(row)) if x in kept else (-1, []) for x, row in enumerate(truth["T"])]
    free = [x for x in range(1, packet["a"]) if x not in kept]
    return (packet, truth, [-1] * packet["n"], policy), free


def frequencies(packet):
    return Counter(x for line in packet["crib"] for x in line if x is not None)


def native(label, config, cap, deadline, *, binary=BINARY, arm="Q", audit_key=False,
           all_keys=False, expected_wire=None, seed=0):
    check_clock(deadline)
    packet, truth, reset, policy = config
    folder = WORK / label
    folder.mkdir()
    puzzle, keys, stats, clauses = (folder / f for f in ("puzzle.txt", "keys.jsonl", "stats.json", "nogoods.jsonl"))
    wire(puzzle, packet, reset, policy)
    if expected_wire:
        verified(expected_wire, puzzle)
    argv = [binary, "all" if all_keys else "first", puzzle, keys, stats,
            str(cap), "0", repr(deadline), folder / "unused.json", clauses, "-1",
            str(seed), "0", "0"]
    if arm == "legacy":
        argv.append("2")
    elif arm == "reader":
        argv.append("0")
    else:
        argv += [{"Q": "1", "H": "2", "audit": "2", "toy": "4"}[arm], folder / "arc-events.jsonl"]
    if audit_key:
        reference = folder / "audit.txt"
        reference.write_text(" ".join(str(p) for row in truth["T"] for p in row) + "\n")
        argv.append(reference)
    with (folder / "native.log").open("x") as log:
        subprocess.run(argv, cwd=ROOT, check=True, timeout=check_clock(deadline) + 2, stdout=log, stderr=log)
    result = dict(wire=pin(puzzle), witnesses=pin(keys), nogoods=pin(clauses), native=read(stats))
    events = folder / "arc-events.jsonl"
    if events.exists():
        result["events"] = pin(events)
    write(folder / "seal.json", result)
    keys = [json.loads(line) for line in keys.read_text().splitlines()]
    assert result["native"]["keys"] == len(keys)
    return result, keys, clauses


def intake():
    deadline = begin(0)
    free = disk_usage(ROOT).free
    if free < 6 * 1024**3:
        raise RuntimeError(f"Only {free} bytes free")
    freezes = {}
    for name, receipt in (("aj1947-v1", ARC / "PILOT.json"), ("js1932-v1", JOINT), ("dw1923-v1", DECK)):
        frozen = read(receipt)
        assert frozen.get("version", name) == name
        freezes[name] = {field: pin(verified(frozen[field])) for field in ("source", "binary")}
    replays, configs = {}, {}
    for name in NAMES:
        config, rows = development(name, 10)
        configs[name] = config
        frozen = read(RESTARTS)["cases"][name]["ladder"]["4"]
        assert sorted(set(range(1, config[0]["a"])) - set(frozen["rows_supplied"])) == rows
        if name == "FA-360":
            assert rows == read(STALL)["free_rows"]
        assert sum(mark == 1 for line in materials(name)[2]["mask"] for mark in line) == 360
        replays[name] = audit(*config[:2])
        assert replays[name]["messages"] == 9
    record("INTAKE_PINS", status="PASS", free_bytes=free, freezes=freezes, replays=replays,
           materials=read(ARC / "INTAKE_PINS.json")["local_materials"])
    roots = {}
    for name, config in configs.items():
        historical = read(ARC / f"AUDIT_{name}.json")["seal"]
        result, _, _ = native(f"legacy-{name}", config, 300, deadline,
                             binary=verified(freezes["aj1947-v1"]["binary"]), arm="legacy",
                             audit_key=True, expected_wire=historical["wire"])
        fields = ("root_moved_sets", "root_full_moves", "root_fixed_point", "planted_row_checks")
        arc = result["native"]["arcjoint"]
        assert result["native"]["status"] == "PROPAGATED" and all(
            arc[k] == historical["native"]["arcjoint"][k] for k in fields)
        roots[name] = dict(cpu=result["native"]["search_cpu_seconds"], **{k: arc[k] for k in fields})
    record("INTAKE_ROOTS", status="PASS", roots=roots)
    config = configs["FA-360"]
    supplied = list(config[3])
    supplied[6] = (0, support(config[1]["T"][6]))
    config = (*config[:3], supplied)
    previous = read(ARC / "INTAKE_ROW6.json")["result"]
    result, keys, _ = native("legacy-row6", config, 90, deadline,
                             binary=verified(freezes["js1932-v1"]["binary"]), arm="reader",
                             expected_wire=previous["seal"]["wire"])
    grade = score(*config[:2], result, keys, *config[2:])
    assert result["witnesses"]["sha256"] == previous["seal"]["witnesses"]["sha256"]
    assert (grade["status"], grade["correct_letters"], grade["messages_replayed"]) == ("READ", 1025, 9)
    record("STAGE0", status="PASS", roots=pin(OUT / "INTAKE_ROOTS.json"),
           read_cpu=result["native"]["search_cpu_seconds"], wire=result["wire"],
           witness=result["witnesses"], grade=grade)


def summarize(seal):
    native = seal["native"]
    fields = ("status", "keys", "cap_cause", "search_cpu_seconds", "solver_cpu_seconds", "static_routes",
              "max_static_routes_matched", "unique_reads", "max_reads", "max_read_clock", "peak_bound_slots",
              "witness_bound_slots", "witness_unbound_slots", "nodes", "support_trials", "move_trials",
              "watched_conflicts", "arcjoint", "arcqueue")
    return {k: native[k] for k in fields if k in native} | {
        k: seal[k] for k in ("wire", "witnesses", "events", "nogoods") if k in seal}


def small_domains(seal, config):
    packet, _, _, policy = config
    sizes = seal["native"]["arcjoint"]["root_full_moves"]
    assert seal["native"]["arcjoint"]["root_fixed_point"]
    candidates = {}
    for line in verified(seal["events"]).read_text().splitlines():
        tag, row, *values = line.split()
        assert tag == "H"
        x, move = int(row), list(map(int, values))
        assert policy[x][0] == -1 and x > 0 and sorted(move) == list(range(packet["n"]))
        assert len(support(move)) <= 4
        candidates.setdefault(x, []).append(move)
    assert set(candidates) == {x for x, (mode, _) in enumerate(policy)
                               if x and mode == -1 and sizes[x] <= HANDOFF_LIMIT}
    for x, domain in candidates.items():
        assert len(domain) == sizes[x] == len(set(map(tuple, domain)))
    return candidates


def assignments(candidates):
    # The smallest domain changes fastest. Each complete product tuple is
    # visited once, with equal-size axes ordered by puzzle row number.
    order = sorted(candidates, key=lambda x: (len(candidates[x]), x), reverse=True)
    for moves in product(*(candidates[x] for x in order)):
        yield list(zip(order, moves, strict=True))


def supply(config, assignment):
    policy = list(config[3])
    for x, move in assignment:
        assert policy[x][0] == -1
        policy[x] = (1, move)
    return (*config[:3], policy)


def handoff_toy(label, config, root, expected, deadline, reader):
    from dw1923_run import projected_key

    packet, _, reset, _ = config
    if root["native"]["status"] == "KEYLESS":
        assert not expected
        return dict(calls=0, cpu=0, keys=0)
    candidates = small_domains(root, config)
    found, calls, cpu = set(), 0, 0
    for calls, assignment in enumerate(assignments(candidates), 1):
        trial = supply(config, assignment)
        raw, witnesses, _ = native(f"{label}-H-{calls:03}", trial, 12, deadline,
                                   binary=reader, arm="reader", all_keys=True)
        assert raw["native"]["status"] in ("ENUMERATED", "KEYLESS")
        cpu += raw["native"]["solver_cpu_seconds"]
        for key in witnesses:
            audit(packet, key)
            assert all(key["T"][x] == move for x, move in assignment)
            assert all(a < 0 or a == b for a, b in zip(reset, key["q"], strict=True))
            projection = projected_key(key["q_partial"], key["T"], key["plaintext"])
            assert projection not in found
            found.add(projection)
    assert found == expected
    return dict(calls=calls, cpu=cpu, keys=len(found))


def checks():
    from aj1947_run import toy_cases
    from rs1931_run import check_toy

    deadline = read(OUT / "STAGE1_START.json")["deadline"]
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    js = verified(read(JOINT)["binary"])
    cases, totals = [], Counter()
    for i, config, brute_keys, tables in toy_cases():
        label = f"checked-toy-{i:02}"
        q = native(label + "-Q", config, 12, deadline, arm="toy", all_keys=True)
        clauses = check_toy(config[0], *config[2:], brute_keys, q, "all")
        h, _, _ = native(label + "-root", config, 12, deadline, arm="H")
        split = handoff_toy(label, config, h, brute_keys, deadline, js)
        q_summary = summarize(q[0])
        cases.append(dict(toy=i, brute_keys=len(brute_keys), physical_tables=tables,
                          incremental_nodes=q_summary["arcqueue"]["full_recomputations"],
                          input=q_summary["wire"], clauses_audited=clauses, handoff=split))
        totals.update(cases=1, keyless=not brute_keys, ambiguous=len(brute_keys) > 1,
                      keys=len(brute_keys), handoff_calls=split["calls"],
                      incremental_nodes=q_summary["arcqueue"]["full_recomputations"],
                      repeated=q_summary["arcjoint"]["repeated_revisions"] > 0,
                      solver_cpu_seconds=split["cpu"] + q_summary["solver_cpu_seconds"] +
                      h["native"]["solver_cpu_seconds"])
    assert all(totals[k] > 0 for k in ("keyless", "ambiguous", "incremental_nodes", "repeated"))
    record("TOYS", status="PASS", totals=dict(totals), cases=cases)
    known, audits = {}, {}
    for name in NAMES:
        config, _ = development(name, 27)
        packet, answer = config[:2]
        known_config = (packet, answer, answer["q"], [(1, row) for row in answer["T"]])
        seal, keys, _ = native(f"known-{name}", known_config, 20, deadline)
        grade = score(packet, answer, seal, keys, *known_config[2:])
        assert (grade["correct_letters"], grade["messages_replayed"]) == (1027, 9)
        known[name] = dict(grade=grade, trial=summarize(seal))
        probe, _ = development(name, 10)
        seal, _, _ = native(f"audit-{name}", probe, 300, deadline, arm="audit", audit_key=True)
        summary = summarize(seal)
        historical = read(OUT / "INTAKE_ROOTS.json")["roots"][name]
        assert summary["status"] == "PROPAGATED"
        assert summary["arcqueue"]["audited_planted_bindings"] >= 1
        for field in ("root_moved_sets", "root_full_moves"):
            assert summary["arcjoint"][field] == historical[field]
        audits[name] = summary
    record("STAGE1", status="PASS", known_keys=known, planted=audits, toys=pin(OUT / "TOYS.json"))
    record("FREEZE", status="FROZEN", version="aq1949-v1", source=pin(SOURCE), binary=pin(BINARY),
           implementation=[pin(ROOT / f"scripts/aq1949_{part}") for part in ("run.py", "build.py", "queue.inc")],
           parent=read(OUT / "INTAKE_PINS.json")["freezes"],
           compile=[*BUILD, str(SOURCE.relative_to(ROOT)), "-o", str(BINARY.relative_to(ROOT))],
           seed=0, free_rows={name: development(name, 10)[1] for name in NAMES},
           handoff=dict(maximum_full_moves=HANDOFF_LIMIT, combination_order="Smallest domain changes fastest",
                        per_call="Remaining search CPU divided by the number of remaining combinations, with a 0.05 s minimum and a 0.05 s overall guard",
                        reader="js1932-v1 fixed seed, joint heuristic disabled, same backward reader as the row-6 control"),
           gate="FA read with zero wrong keys by Q, or FA and FB read with zero wrong keys by H",
           read_rule="At least 98% letters with every difference certified by a legal exact replay of all nine",
           pilot_cpu=300, ladder_cpu=[10, 60, 300], controls_cpu=300,
           stage1=pin(OUT / "STAGE1.json"))


def q_decision(label, config, cap, deadline, *, expected_wire=None):
    seal, keys, _ = native(label, config, cap, deadline, expected_wire=expected_wire)
    return dict(status=seal["native"]["status"], trial=summarize(seal),
                cpu=seal["native"]["search_cpu_seconds"], solver_cpu=seal["native"]["solver_cpu_seconds"],
                legal_keys=len(keys))


def h_decision(label, config, cap, deadline, *, expected_wire=None):
    root, _, _ = native(label + "-root", config, cap, deadline, arm="H", expected_wire=expected_wire)
    spent = root["native"]["search_cpu_seconds"]
    cpu = root["native"]["solver_cpu_seconds"]
    summary = summarize(root)
    if summary["status"] != "PROPAGATED":
        return dict(status=summary["status"], root=summary, calls=[], cpu=spent, solver_cpu=cpu,
                    legal_keys=0, combinations=0, exhausted=summary["status"] == "KEYLESS")
    candidates = small_domains(root, config)
    combinations = prod(map(len, candidates.values()))
    calls, status = [], "KEYLESS"
    frozen_reader = verified(read(JOINT)["binary"])
    for index, assignment in enumerate(assignments(candidates)):
        remaining = cap - spent - .05
        if remaining < .05 or awake() >= deadline:
            status = "CAPPED"
            break
        share = min(remaining, max(.05, remaining / (combinations - index)))
        trial = supply(config, assignment)
        seal, keys, _ = native(f"{label}-call-{index:04}", trial, share, deadline,
                               binary=frozen_reader, arm="reader")
        native_stats = seal["native"]
        spent += native_stats["search_cpu_seconds"]
        cpu += native_stats["solver_cpu_seconds"]
        calls.append(dict(pins=assignment, trial=summarize(seal), budget=share))
        if keys:
            status = "KEY"
            break
        if native_stats["status"] == "CAPPED":
            status = "CAPPED"
    return dict(status=status, root=summary, sizes={x: len(d) for x, d in candidates.items()},
                combinations=combinations, calls=calls, cpu=spent, solver_cpu=cpu,
                exhausted=len(calls) == combinations and all(c["trial"]["status"] == "KEYLESS" for c in calls),
                legal_keys=int(status == "KEY"))


ARMS = {"Q": q_decision, "H": h_decision}


def grade_decision(decision, config, *, control=False):
    grade = dict(status=decision["status"], messages_replayed=0, correct_letters=None)
    if decision["status"] == "KEY":
        if "calls" in decision:
            call = decision["calls"][-1]
            trial = call["trial"]
            config = supply(config, call["pins"])
        else:
            trial = decision["trial"]
        keys = [json.loads(line) for line in verified(trial["witnesses"]).read_text().splitlines()]
        grade = score(*config[:2], dict(native=trial), keys, *config[2:], control=control)
    return decision | dict(status=grade["status"], grade=grade, wrong_keys=int(grade["status"] == "BELOW_98"))


def reads(result, cap):
    return result["status"] == "READ" and result["wrong_keys"] == 0 and result["cpu"] <= cap


def pilot():
    deadline = begin(2)
    frozen = read(OUT / "FREEZE.json")
    for k in ("source", "binary"):
        verified(frozen[k])
    results = {}
    for arm, solve in ARMS.items():
        results[arm] = {}
        for name in NAMES:
            config, free = development(name, 10)
            assert free == frozen["free_rows"][name]
            wire_pin = read(RESTARTS)["cases"][name]["ladder"]["4"]["wire"]
            decision = solve(f"pilot-{arm}-{name}", config, 300, deadline, expected_wire=wire_pin)
            result = grade_decision(decision, config)
            record(f"PILOT_{arm}_{name}", free_rows=free, **result)
            results[arm][name] = result
    passed = []
    if reads(results["Q"]["FA-360"], 300):
        passed.append("Q")
    if all(reads(results["H"][name], 300) for name in NAMES):
        passed.append("H")
    record("STAGE2", status="OPEN" if passed else "CLOSED", passing_arms=passed,
           trials={arm: {name: pin(OUT / f"PILOT_{arm}_{name}.json") for name in NAMES} for arm in ARMS},
           search_cpu_seconds=sum(r["cpu"] for panel in results.values() for r in panel.values()),
           solver_cpu_seconds=sum(r["solver_cpu"] for panel in results.values() for r in panel.values()))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("intake", "build", "checks", "pilot"))
    stage = parser.parse_args().stage
    if stage == "build":
        from aq1949_build import build

        build(begin(1))
    else:
        {"intake": intake, "checks": checks, "pilot": pilot}[stage]()


if __name__ == "__main__":
    main()
