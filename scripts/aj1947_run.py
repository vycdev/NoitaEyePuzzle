"""Run the bounded arc-relation experiments on synthetic W4 puzzles."""

from collections import Counter
from datetime import datetime, timezone
import json
from random import Random
from shutil import copyfile, disk_usage
import subprocess
import sys

from cd1917_intake import ROOT, audit, awake, pin, support, write
from cd1917_run import wire
from dw1923_run import score, verified

OUT = ROOT / "results/arcjoint_1947_20261127"
WORK = OUT / "generated"
DECK = ROOT / "results/deckwithheld_1923_20261127/dw1923_FREEZE.json"
JOINT = ROOT / "results/jointstall_1932_20261127/FREEZE.json"
RESTARTS = ROOT / "results/restarts_1931_20261127/FREEZE.json"
STALL = JOINT.with_name("STALL.json")
LANE2 = ROOT.with_name("NoitaEyePuzzle-lane2")
LANE3 = ROOT.with_name("NoitaEyePuzzle-lane3")
START = datetime.fromisoformat("2026-11-27T19:11:05+00:00")
LIMIT = 4 * 3600
NAMES = ("FA-360", "FB-360")
BUILD = ("clang++", "-std=c++20", "-O3", "-Wall", "-Wextra", "-Werror")
SOURCE = WORK / "aj1947-v1.cpp"
BINARY = WORK / "aj1947-v1"


def read(path):
    return json.loads(path.read_bytes())


def record(label, **fields):
    now = datetime.now(timezone.utc).isoformat(timespec="milliseconds")
    elapsed = awake() - read(OUT / "START.json")["awake_origin"]
    write(OUT / f"{label}.json", dict(utc=now, awake_seconds=round(elapsed, 3), **fields))
    print(label, fields.get("status", ""), round(elapsed, 3), flush=True)


def begin(stage, allowance):
    origin = read(OUT / "START.json")["awake_origin"]
    deadline = min((origin if stage == 0 else awake()) + allowance, origin + LIMIT - 150)
    assert deadline > awake(), stage
    record(f"STAGE{stage}_START", deadline=deadline)
    return deadline


def deadline_for(stage):
    deadline = read(OUT / f"STAGE{stage}_START.json")["deadline"]
    if awake() >= deadline:
        raise TimeoutError(f"Stage {stage} reached its awake limit")
    return deadline


def development(name, rows=None):
    packet, truth, mask = (read(WORK / f"{name}_{field}.json") for field in ("packet", "truth", "mask"))
    assert sum(mark == 1 for marks in mask["mask"] for mark in marks) == 360
    if rows is None:
        rows = read(JOINT)["cases"][name]["ladder"]["4"]["mutable_rows_free"]
        if isinstance(rows, int):
            ranking = read(DECK)["cases"][name + "_20"]["rows"]
            rows = sorted(set(range(1, packet["a"])) - set(ranking[:16]))
    assert len(set(rows)) == len(rows)
    policy = [(-1, []) if x in rows else (0, support(row)) for x, row in enumerate(truth["T"])]
    return packet, truth, [-1] * packet["n"], policy


def run(label, config, cap, deadline, *, binary=BINARY, mode="first", native_mode=1,
        expected_wire=None, audit_key=False):
    folder = WORK / label
    folder.mkdir()
    puzzle = folder / "puzzle.txt"
    packet, truth, reset, policy = config
    wire(puzzle, packet, reset, policy)
    if expected_wire:
        verified(expected_wire, puzzle)
    keys, stats, clauses = (folder / name for name in ("keys.jsonl", "stats.json", "nogoods.jsonl"))
    argv = [binary, mode, puzzle, keys, stats, str(cap), "0", repr(deadline),
            folder / "unused.json", clauses, "-1", "0", "0", "0", str(native_mode)]
    if audit_key:
        audit_path = folder / "audit.txt"
        audit_path.write_text(" ".join(str(p) for row in truth["T"] for p in row) + "\n")
        argv.append(audit_path)
    with (folder / "native.log").open("x") as log:
        subprocess.run(argv, check=True, stdout=log, stderr=log, timeout=deadline - awake() + 2)
    native = read(stats)
    seal = dict(wire=pin(puzzle), witnesses=pin(keys), nogoods=pin(clauses), native=native)
    write(folder / "seal.json", seal)
    found = [json.loads(line) for line in keys.read_text().splitlines()]
    assert native["keys"] == len(found)
    if mode == "all":
        return seal, found, clauses
    grade = score(packet, truth, seal, found, reset, policy)
    free = [x for x, (policy_mode, _) in enumerate(policy) if x and policy_mode == -1]
    return dict(cap=cap, free=free, seal=seal, grade=grade)


def intake():
    OUT.mkdir(exist_ok=True)
    WORK.mkdir(exist_ok=True)
    stamp = datetime.now(timezone.utc)
    origin = awake() - (stamp - START).total_seconds()
    write(OUT / "START.json", dict(utc=START.isoformat(), first_record_utc=stamp.isoformat(),
                                  clock="macOS CLOCK_UPTIME_RAW", awake_origin=origin, limit=LIMIT))
    deadline = begin(0, 25 * 60)
    free = disk_usage(ROOT).free
    if free < 6 * 1024**3:
        raise RuntimeError(f"Only {free} disk bytes free")
    freezes = {}
    for path, version in ((JOINT, "js1932-v1"), (RESTARTS, "rs1931-v1"), (DECK, "dw1923-v1")):
        frozen = read(path)
        assert frozen["version"] == version
        for field in ("source", "binary"):
            verified(frozen[field])
        freezes[version] = {field: frozen[field] for field in ("source", "binary")}
    js, dw = read(JOINT), read(DECK)
    for field in ("source", "binary"):
        assert js["parent_" + field] == freezes["rs1931-v1"][field]
    rf = LANE2 / "results/resetfirst_1913_20261127/rf1913_STAGE0.json"
    wd = LANE3 / "generated/wide360_1909"
    rf_record = read(rf)
    materials = {}
    for name in NAMES:
        base = name[:2]
        paths = dict(packet=wd / "inputs" / f"jm1896_{name}-frozen.packet.json",
                     mask=wd / "inputs" / f"jm1896_{name}-frozen.mask.json",
                     truth=wd / "evaluator" / f"jm1896_{base}.answer.json")
        materials[name] = {}
        for field, source in paths.items():
            spec = dw["local_input_materials"][name][field]
            ancestral = rf_record["inputs"][name][field]
            assert (ancestral["bytes"], ancestral["sha256"]) == (spec["bytes"], spec["sha256"])
            verified(spec, source)
            destination = WORK / f"{name}_{field}.json"
            copyfile(source, destination)
            verified(spec, destination)
            materials[name][field] = pin(destination)
    fa = development("FA-360", read(STALL)["free_rows"])
    fb = development("FB-360")
    replays = {name: audit(config[0], config[1]) for name, config in zip(NAMES, (fa, fb), strict=True)}
    assert all(replay["messages"] == 9 for replay in replays.values())
    record("INTAKE_PINS", status="PASS", free_bytes=free, freezes=freezes, local_materials=materials,
           upstream_receipt=pin(rf), upstream_receipt_fields=sorted(rf_record), replays=replays)
    binary = verified(js["binary"])
    supplied = list(fa[3])
    supplied[6] = (0, support(fa[1]["T"][6]))
    result = run("intake_row6", (*fa[:3], supplied), 60, deadline, binary=binary, native_mode=0)
    assert result["grade"]["status"] == "READ" and result["grade"]["messages_replayed"] == 9
    record("INTAKE_ROW6", status="PASS", result=result)
    frozen_wire = js["cases"]["FA-360"]["ladder"]["4"]["wire"]
    stalled = run("intake_stall", fa, js["pilot"]["solver_cpu_cap"], deadline, binary=binary,
                  expected_wire=frozen_wire)
    native = stalled["seal"]["native"]
    assert (native["status"], native["cap_cause"], native["max_static_routes_matched"],
            native["static_routes"], native["joint"]["rows"]) == ("CAPPED", "CPU", 343, 461, [17, 6])
    record("STAGE0", status="PASS", supplied=pin(OUT / "INTAKE_ROW6.json"), stalled=stalled)


def toy_cases():
    from dw1923_run import brute, encode_toy

    rng = Random(194701)
    for i in range(40):
        n, a = 4, 3
        sites = rng.sample(range(n), a)
        q = rng.sample(range(n), n)
        identity = list(range(n))
        moves = [identity, *[rng.sample(range(n), n) for _ in range(a - 1)]]
        words = [[1, 2, 1, 2, *rng.choices(range(a), k=4)], rng.choices(range(a), k=7)]
        ciphertext = encode_toy(q, moves, sites, words)
        if i % 5 == 0:
            ciphertext[-1][-1] = (ciphertext[-1][-1] + 1) % n
        cribs = [[x if i % 5 == 0 or rng.random() < .83 else None for x in word] for word in words]
        if i % 8 == 7:
            # The second mutable row does not occur, so its legal completions
            # should all be represented in the exhaustive output.
            words = [[0, 1, 0, 1], [1, 0, 1]]
            ciphertext = encode_toy(q, moves, sites, words)
            cribs = words
        packet = dict(n=n, a=a, sites=sites, moves=[[0, identity]], ciphertext=ciphertext, crib=cribs)
        reset = [-1] * n if i % 3 else q
        policy = [(1, identity), (-1, []), (0, support(moves[2])) if i % 4 == 0 else (-1, [])]
        expected, tables = brute(packet, reset, policy)
        yield i, (packet, None, reset, policy), expected, tables


def checks():
    from rs1931_run import check_toy

    deadline = deadline_for(1)
    cases, totals = [], Counter()
    for i, config, expected, tables in toy_cases():
        output = run(f"toy_{i:02}", config, 12, deadline, mode="all")
        packet, _, reset, policy = config
        clauses = check_toy(packet, reset, policy, expected, output, "all")
        native = output[0]["native"]
        cases.append(dict(index=i, expected=len(expected), status=native["status"], tables=tables,
                          clauses=clauses, input=output[0]["wire"], propagation=native["arcjoint"]))
        totals.update(cases=1, keys=len(expected), keyless=not expected, ambiguous=len(expected) > 1,
                      repeated=native["arcjoint"]["repeated_revisions"] > 0)
        totals["solver_cpu_seconds"] += native["solver_cpu_seconds"]
    assert all(totals[field] > 0 for field in ("keyless", "ambiguous", "repeated"))
    checks = dict(totals=dict(totals), cases=cases)
    record("TOYS", status="PASS", **checks)
    known = development("FA-360", [])
    known = (*known[:2], known[1]["q"], [(1, row) for row in known[1]["T"]])
    result = run("known_key", known, 20, deadline)
    assert result["grade"]["correct_letters"] == 1_027 and result["grade"]["messages_replayed"] == 9
    record("KNOWN_KEY", status="PASS", result=result)


def diagnostics():
    deadline = deadline_for(1)
    for name in NAMES:
        config = development(name)
        seal, _, _ = run(f"audit_{name}", config, 300, deadline, mode="all", native_mode=2, audit_key=True)
        arc = seal["native"]["arcjoint"]
        record(f"AUDIT_{name}", status="PASS" if arc["root_fixed_point"] else "CAPPED", seal=seal)


def pilot():
    assert read(OUT / "TOYS.json")["status"] == "PASS"
    assert read(OUT / "KNOWN_KEY.json")["status"] == "PASS"
    deadline = deadline_for(1)
    config = development("FA-360", read(STALL)["free_rows"])
    expected = read(JOINT)["cases"]["FA-360"]["ladder"]["4"]["wire"]
    result = run("pilot", config, 300, deadline, expected_wire=expected)
    native, grade = result["seal"]["native"], result["grade"]
    passed = grade["status"] == "READ" and grade["messages_replayed"] == 9 and native["search_cpu_seconds"] <= 300
    record("PILOT", status="PASS" if passed else "CLOSED", source=pin(SOURCE), binary=pin(BINARY),
           result=result, wrong_keys=native["keys"] - int(grade["status"] == "READ"))


def pair():
    deadline = deadline_for(1)
    config = development("FA-360", read(STALL)["free_rows"])
    pair_binary = WORK / "aj1947-pair"
    pair_source = WORK / "aj1947-pair.cpp"
    seal, _, _ = run("pilot_pair", config, 300, deadline, binary=pair_binary, mode="all", native_mode=3)
    arc = seal["native"]["arcjoint"]
    record("PAIR", status="PASS" if arc["pair_complete"] else "CAPPED", result=seal,
           source=pin(pair_source), binary=pin(pair_binary))


def finish_stage1():
    from ls1925_run import audit_nogoods

    assert deadline_for(1)
    pilot_result = read(OUT / "PILOT.json")
    audits = {name: pin(OUT / f"AUDIT_{name}.json") for name in NAMES}
    assert all(read(ROOT / p["path"])["status"] == "PASS" for p in audits.values())
    assert read(OUT / "PAIR.json")["status"] == "PASS"
    fa = development("FA-360", read(STALL)["free_rows"])
    seal = pilot_result["result"]["seal"]
    clauses = audit_nogoods(verified(seal["nogoods"]), seal["native"], fa[1])
    record("STAGE1", status=pilot_result["status"], pilot=pin(OUT / "PILOT.json"),
           pair=pin(OUT / "PAIR.json"), toy_checks=pin(OUT / "TOYS.json"),
           known_key=pin(OUT / "KNOWN_KEY.json"), audits=audits, pilot_clause_audit=clauses)


if __name__ == "__main__":
    commands = dict(intake=intake, checks=checks, diagnostics=diagnostics, pilot=pilot, pair=pair,
                    finish_stage1=finish_stage1)
    commands[sys.argv[1]]()
