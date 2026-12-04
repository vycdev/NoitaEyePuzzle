"""Decide the five total-46 fixed-hold quartet splits and replay the receipts."""

from collections import Counter
from contextlib import ExitStack
from itertools import combinations
from math import comb
from pathlib import Path
import json
import resource
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[3]
RESULTS = ROOT / "results/work/W211"
BULK = ROOT / "generated/work_W211"
sys.path.insert(0, str(ROOT / "scripts/work/W192"))

import census
import five
import quartets
from closeout import invert_csv, local_floors, reject, witness_counts
from common import LENGTHS, digest, guard, placement
from followup import QuartetModel, controls as coupled_controls
from reduce_rows import controls as reduced_controls
from replay import QuartetAccess, rows_used

MENU = ((16, 20), (17, 19), (18, 18), (19, 17), (20, 16))
SEED = 21120261204
MARGINAL = ROOT / "results/work/W192/marginal_proof.json"
SOURCE_FILES = {
    "offsets": ROOT / "scripts/work/W173/offsets.cpp",
    "census": ROOT / "scripts/work/W192/census.cpp",
}


def load(name):
    return json.loads((RESULTS / f"{name}.json").read_text())


def library():
    placement.BULK = BULK
    return placement.load_native()


def finish(name, result, start, wall):
    result.update(utc=placement.stamp(), cpu_seconds=time.process_time() - start,
                  wall_seconds=time.monotonic() - wall)
    path = RESULTS / f"{name}.json"
    if len(json.dumps(result, separators=(",", ":")).encode()) + 1 >= 1_048_576:
        raise ValueError(f"Oversize receipt: {path.name}")
    placement.write(path, result)
    print(json.dumps({key: result[key] for key in ("status", "cpu_seconds", "wall_seconds")
                      if key in result}), flush=True)


def limited(cap):
    start, wall = time.process_time(), time.monotonic()
    resource.setrlimit(resource.RLIMIT_CPU, (cap, cap))
    return start, wall, start + cap - 8


def timed_sets():
    return {int(label): set(ticks) for label, ticks in load("prepare")["time_sets"].items()}


def times_digest(times):
    return digest({label: sorted(ticks) for label, ticks in times.items()})


def prepare():
    start, wall, deadline = limited(80)
    for name, source in SOURCE_FILES.items():
        subprocess.run(["c++", "-O3", "-std=c++17", "-dynamiclib", str(source),
                        "-o", str(BULK / f"{name}.dylib")], check=True)
    lib = library()
    toy = coupled_controls(lib)
    reduced = reduced_controls(lib)
    if [row["literal_survivors"] for row in toy] != [0, 126]:
        raise ValueError("Coupled toy decisions changed")
    beginning_five = time.process_time()
    five.SEED = SEED
    packets = five.controls(lib, deadline)
    five_cpu = time.process_time() - beginning_five
    census.BULK = BULK
    alternate = census.controls(census.load(), deadline)
    result = {"status": "QUALIFIED", "coupled": toy, "reduced_controls": reduced,
              "physical_controls": packets, "five_cpu_seconds": five_cpu, "seed": SEED,
              "census_controls": alternate,
              "native_sources": {name: placement.sha(path) for name, path in SOURCE_FILES.items()}}
    standard, times = quartets.framing()
    inverse, lengths = invert_csv()
    if standard != inverse or lengths != times["suffix_lengths"]:
        raise ValueError("Inverse-swap and JSON time sets disagree")
    result.update(frame=times, time_sets={x: sorted(ticks) for x, ticks in inverse.items()},
                  local_floors=local_floors(inverse, deadline))
    guard(deadline)
    finish("prepare", result, start, wall)


def marginal_proof():
    receipt = json.loads(MARGINAL.read_text())
    if (receipt["status"], receipt["length"], receipt["ceiling"]) != ("INFEASIBLE_MARGINAL", 37, 16):
        raise ValueError("Archived marginal does not cover the last split")
    proof = receipt["proof"]
    n = 82

    def check_branch(node):
        if "cut" not in node:
            if not n <= node["column"] < 2 * n:
                raise ValueError("Archived marginal branched on the other cycle")
            for child in node["children"]:
                check_branch(child)

    check_branch(proof)
    for kind, group, *args in rows_used(proof):
        if kind in {"box", "fix"}:
            if not n <= args[0] < 2 * n:
                raise ValueError("Archived marginal bounds a variable of the other cycle")
        elif group != 1 or kind == "disjoint":
            raise ValueError("Archived marginal uses the other cycle's membership")
    return proof


def split(index):
    start, wall, deadline = limited(480 if index < 4 else 120)
    budgets = MENU[index]
    times = timed_sets()
    labels = sorted(times)
    result = {"status": "UNKNOWN", "split": index, "ceilings": [10, *budgets],
              "frame_sha256": times_digest(times), "attempts": []}
    try:
        if index == 4:
            proof = marginal_proof()
            verified = quartets.inspect_proof(proof, times, labels, budgets, deadline)
            result.update(status="INFEASIBLE_PROJECTION", integer_replay=verified,
                          inherited_marginal=placement.sha(MARGINAL))
        else:
            with ExitStack() as stack:
                model = QuartetModel([times[x] for x in labels], LENGTHS, library(), stack, deadline)
                quartets.decide(model, budgets, times, result, deadline)
        guard(deadline)
    except TimeoutError as error:
        result.update(status="UNKNOWN", reason=str(error))
        for key in ("witness", "integer_replay"):
            result.pop(key, None)
    finish(f"split_{index}", result, start, wall)


def independent_audit():
    start, wall, deadline = limited(200)
    times, lengths = invert_csv()
    prepare_receipt = load("prepare")
    frame_sha = times_digest(times)
    if (lengths != prepare_receipt["frame"]["suffix_lengths"] or
            frame_sha != prepare_receipt["frame"]["time_sets_sha256"] or
            MENU != tuple((first, 36 - first) for first in range(16, 21))):
        raise ValueError("Frame or frontier completeness differs from the frozen menu")
    result = {"status": "UNKNOWN", "frame_sha256": frame_sha, "replays": [], "census": []}
    try:
        split_rows = [load(f"split_{i}") if (RESULTS / f"split_{i}.json").is_file() else None
                      for i in range(len(MENU))]
        for index, (budgets, row) in enumerate(zip(MENU, split_rows, strict=True)):
            if row is None:
                result["replays"].append({"split": index, "status": "UNKNOWN", "reason": "worker cap or exit"})
                continue
            if (row["split"], row["ceilings"], row["frame_sha256"]) != (index, [10, *budgets], frame_sha):
                raise ValueError("Split receipt differs from the frozen menu")
            replay = {"split": index, "status": row["status"]}
            audit = QuartetAccess(times, sorted(times), budgets, deadline)
            if row["status"] == "INFEASIBLE_PROJECTION":
                logged = row["integer_replay"]
                if index == 4 and digest(marginal_proof()) != logged["sha256"]:
                    raise ValueError("Last split differs from the archived marginal")
                tally = Counter()
                proof = logged["proof"]
                audit.verify(proof, {}, tally)
                if digest(proof) != logged["sha256"] or dict(tally) != logged["rows"]:
                    raise ValueError("Integer replay differs from the split receipt")
                bad = json.loads(json.dumps(proof))
                leaf = bad
                while "cut" not in leaf:
                    leaf = leaf["children"][0]
                leaf["cut"]["rows"][0][0] = -1
                replay.update(rows=dict(tally), literal_conflicts=dict(audit.checked),
                              corrupt_multiplier_rejected=reject(lambda: audit.verify(bad, {}, Counter())))
            elif row["status"] == "FEASIBLE_QUARTET_PROJECTION":
                replay.update(witness_counts(audit, row["witness"], deadline))
                bad = [group.copy() for group in row["witness"]]
                bad[0][0] = bad[0][1]
                replay["duplicate_label_rejected"] = reject(lambda: audit.witness(bad))
            result["replays"].append(replay)
        census.BULK = BULK
        scan = census.load()
        examined = comb(82, 4)
        series = [times[x] for x in sorted(times)]
        for group, length in enumerate(LENGTHS):
            counts = census.scan(scan, series, length, 16, 20, deadline)
            for index, budgets in enumerate(MENU):
                budget = budgets[group]
                redundant, strict, compatible = counts[budget]
                if redundant + strict + compatible != examined:
                    raise ValueError("Independent census omitted quartets")
                row = split_rows[index]
                if row is not None and "quartets" in row:
                    expected = row["quartets"]["groups"][group]
                    if (expected["examined"], expected["redundant_by_triple"], expected["strict"]) != (
                        examined, redundant, strict
                    ):
                        raise ValueError(f"Independent census differs at length {length}, ceiling {budget}")
                result["census"].append({"length": length, "ceiling": budget, "examined": examined,
                                         "redundant": redundant, "strict": strict, "compatible": compatible,
                                         "matched_primary": row is not None and "quartets" in row})
        guard(deadline)
        result["status"] = "COMPLETE"
    except TimeoutError as error:
        result["reason"] = str(error)
    finish("audit", result, start, wall)


if __name__ == "__main__":
    command, *args = sys.argv[1:]
    if command == "prepare":
        prepare()
    elif command == "split":
        split(int(args[0]))
    elif command == "audit":
        independent_audit()
    else:
        raise SystemExit(f"Unknown operation: {command}")
