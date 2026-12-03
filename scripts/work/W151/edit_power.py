"""Fresh clock power after registering genuinely edited short copies."""

import argparse
from collections import Counter
from hashlib import sha256
from itertools import zip_longest
import json
from pathlib import Path
import random
from time import perf_counter

from primary import BULK, CLOCK_ARM, KEYS, NOTE, OUT, context, digest, rows, utc, write, write_row
from experiment import ARMS, CAP, uniform_carrier
from phase import non_double, positions
from observable17 import build
from expanded import ALIASES, forge, with_copies
from conditional import evaluate_packet, guards, literal_guard_check, tags
from native_null import replay_native
from sentinels import SENTINELS, candidates, encoded
from edits import changed_copies, guarded_truth, literal_tolerant, tolerant


PREFIX = "W151|edit-power|"
METHODS = ("dense_tolerant", "known_buckets")


def protocol():
    s = NOTE.read_text().split("### Follow-up I", 1)[1].split("### Follow-up I results", 1)[0]
    return sha256(s.encode()).hexdigest()


def generate():
    before, clock = utc(), perf_counter()
    _, pools, _, runs, proposals, _ = context()
    cells = positions(runs)
    count = 0
    with ((BULK / "edit_power_packets.jsonl").open("x") as packets,
          (BULK / "edit_power_tags.jsonl").open("x") as annotations,
          (BULK / "edit_power_truth.jsonl").open("x") as truth):
        for alias in ALIASES:
            for index in range(KEYS):
                _, inherited = forge(index, alias, runs, proposals, pools, "edit_power", ("copy_only",))
                stem = f"{PREFIX}{alias}|{index}"
                copy, edited = changed_copies(inherited["copy_only"], f"edit-power|{alias}|{index}")
                order = list(ARMS)
                random.Random(stem + "|case-order").shuffle(order)
                prepared = {"copy_only": copy, "neither": uniform_carrier((), random.Random(stem + "|uniform"))}
                for arm, fundamental in CLOCK_ARM.items():
                    rng = random.Random(stem + "|clock")
                    for _ in range(CAP):
                        planted = with_copies(build(fundamental, .70, rng), edited)
                        if all(map(non_double, planted)):
                            prepared[arm] = planted
                            break
                    else:
                        raise TimeoutError("Edited clock boundary cap")
                for arm in order:
                    case = sha256(f"{stem}|{arm}".encode()).hexdigest()[:20]
                    donors = () if arm == "neither" else edited
                    metadata = tags(donors, 5)
                    literal_guard_check(cells, metadata, guards(cells, metadata), donors)
                    write_row(packets, {"case": case, "packet": prepared[arm], "audit": index < 8})
                    write_row(annotations, {"case": case, "annotations": metadata})
                    write_row(truth, {"case": case, "arm": arm, "alias": alias, "index": index,
                                      "guarded": encoded(guarded_truth(donors))})
                    count += 1
    write(OUT / "edit_power_generation.json", {"start_utc": before, "end_utc": utc(),
          "duration": perf_counter() - clock, "protocol_sha256": protocol(), "cases": count,
          "sha256": {name: digest(BULK / f"edit_power_{name}.jsonl") for name in ("packets", "tags", "truth")}})
    print(f"Generated and registered {count} edited clock cases", flush=True)


def score():
    start, clock = utc(), perf_counter()
    _, _, _, runs, _, _ = context()
    all_cells = positions(runs)
    windows = candidates(all_cells, None)
    reserved = {(b, t) for b, row in enumerate(all_cells) for t in row if t % 17 in SENTINELS[3]}
    generation = json.loads((OUT / "edit_power_generation.json").read_text())
    assert generation["protocol_sha256"] == protocol()
    assert all(digest(BULK / f"edit_power_{name}.jsonl") == generation["sha256"][name] for name in ("packets", "tags"))
    native = replay_native()
    complete = 0
    inputs = rows(BULK / "edit_power_packets.jsonl")
    annotations = rows(BULK / "edit_power_tags.jsonl")
    with (BULK / "edit_power_predictions.jsonl").open("x") as output:
        for record, meta in zip_longest(inputs, annotations):
            if complete % len(ARMS) == 0 and perf_counter() - clock + generation["duration"] >= 1200:
                break
            key, packet = record["case"], record["packet"]
            assert key == meta["case"]
            guard_map = guards(all_cells, meta["annotations"])
            protected = {(b, t) for b, row in enumerate(guard_map) for t in row}
            dense, dense_count = tolerant(packet, windows)
            if record["audit"]:
                literal_guard_check(all_cells, meta["annotations"], guard_map, ())
                assert (dense, dense_count) == literal_tolerant(packet, windows)
                hidden = [[glyph if t % 17 in SENTINELS[3] else 0 for t, glyph in enumerate(body)]
                          for body in packet]
                assert (dense, dense_count) == tolerant(hidden, windows)
            result = {}
            for mode, mask in (("dense_tolerant", dense | reserved), ("known_buckets", protected)):
                usable = tuple(tuple(t for t in row if (b, t) not in mask) for b, row in enumerate(all_cells))
                try:
                    row = evaluate_packet(packet, usable, (), f"{PREFIX}{key}|{mode}")
                except TimeoutError as error:
                    row = {"call": None, "unknown": str(error)}
                result[mode] = dict(row, mask=encoded(mask))
            write_row(output, {"case": key, "tests": result})
            complete += 1
            if complete % 40 == 0:
                print(f"Edited clock scoring and replay {complete}/{generation['cases']}", flush=True)
    write(OUT / "edit_power_seal.json", {"start_utc": start, "end_utc": utc(),
          "elapsed_seconds": perf_counter() - clock, "scored": complete, "script_sha256": digest(Path(__file__)),
          "native_replay": native, "predictions_sha256": digest(BULK / "edit_power_predictions.jsonl")})


def evaluate():
    g = json.loads((OUT / "edit_power_generation.json").read_text())
    s = json.loads((OUT / "edit_power_seal.json").read_text())
    assert digest(BULK / "edit_power_truth.jsonl") == g["sha256"]["truth"]
    assert digest(BULK / "edit_power_predictions.jsonl") == s["predictions_sha256"]
    answers = {r["case"]: r for r in rows(BULK / "edit_power_truth.jsonl")}
    joined = []
    for row in rows(BULK / "edit_power_predictions.jsonl"):
        actual = dict(answers[row["case"]])
        guard = int(actual.pop("guarded"), 16)
        tests = {}
        for mode, trial in row["tests"].items():
            mask = int(trial["mask"], 16)
            assert guard & ~mask == 0
            tests[mode] = {"call": trial["call"], "unknown": "unknown" in trial,
                           "full_coverage": True, "no_pairs": trial.get("degenerate", False),
                           "eligible_cells": trial.get("total_eligible")}
        joined.append(dict(actual, tests=tests))
    assert len(joined) == s["scored"]
    result = {}
    for alias in ALIASES:
        result[alias] = {}
        for mode in METHODS:
            summary = {}
            qualified = True
            for arm in ARMS:
                group = [r["tests"][mode] for r in joined if r["alias"] == alias and r["arm"] == arm]
                n = Counter(r["call"] for r in group)
                unknown = sum(r["unknown"] for r in group)
                hit = n[CLOCK_ARM[arm]] >= 30 if arm in CLOCK_ARM else n[None] >= 37
                qualified &= hit and len(group) == KEYS and not unknown
                summary[arm] = {"calls": [n[17], n[34], n[None]], "unknown": unknown,
                                "fully_covered": sum(r["full_coverage"] for r in group),
                                "no_pairs": sum(r["no_pairs"] for r in group)}
            result[alias][mode] = {"qualified": qualified, "summary": summary}
            print(alias, mode, result[alias][mode], flush=True)
    write(OUT / "edit_power.json", {"summary": result, "rows": joined})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("generate", "score", "evaluate"))
    {"generate": generate, "score": score, "evaluate": evaluate}[parser.parse_args().stage]()


if __name__ == "__main__":
    main()
