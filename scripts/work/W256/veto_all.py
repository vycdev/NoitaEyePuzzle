#!/usr/bin/env python3
"""Measure exact eight-cell veto results on the whole verified late-alias set."""

import argparse
import signal
import subprocess
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path

import audit
from continuations import NODE_CAP, status_for
from late_banks import SEEDS, path_for
from library_pairs import hypergeom
from prose import ALPHABET, WIDTH
from study_prose import BULK, HOLD, READERS, RESULT, SIZE, bounded, engine, menu, protocol_pin

import exact
import force
from run import file_pin, load, save
from study import CpuCap


def earlier_queries(seed, wire):
    runs = ("continuation", "compensated-continuation")
    stored = {}
    for run in runs:
        directory = BULK / run / str(seed)
        seal, cipher = directory / "continuation.sealed.json.gz", directory / "cipher.json.gz"
        if not seal.is_file():
            continue
        data = load(cipher)
        if [row[:WIDTH + HOLD] for row in data["wire"]] != wire:
            continue
        results = load(seal)
        assert results["cipher"] == file_pin(cipher)
        for member, schedules in results["records"].items():
            bank_rows = tuple(data["targets"][member][0])
            for i, stages in schedules.items():
                summary = stages[str(WIDTH + HOLD)]
                key = bank_rows, int(i)
                if key in stored:
                    x, y = stored[key]["state"], summary["state"]
                    assert x == y or "unknown" in {x, y}
                if key not in stored or summary["state"] != "unknown":
                    stored[key] = summary
    return stored


def verify_witness(key, crib, wire, setting):
    physical = key["deck"]
    assert sorted(physical) == list(range(SIZE))
    for head, suffix, row in zip(crib, key["plaintext"], wire):
        assert audit.reencrypt(list(head) + suffix, physical, setting) == row


def setting_result(crib, early, later, wire, setting):
    bindings = engine.checked_bindings(crib, early, setting, SIZE, READERS)
    status, _, _, _ = force.verified(crib, later, setting, bindings, SIZE, READERS)
    if status in {"rank", "hall"}:
        return {"state": "infeasible", "route": f"forcing-{status}"}
    assert status in {"complete", "stalled"}
    solver = exact.Continuation(crib, early, later, setting, SIZE, READERS)
    state, witness = solver.query()
    if state == "feasible":
        verify_witness(witness, crib, wire, setting)
    return {"state": state, "route": "exact", "stats": solver.stats, "witness": witness}


def limits_for_redraw(record, lower, upper):
    test = [
        Fraction(hypergeom(record["redraw_population"], k, record["rivals"])["prob_absent_false_sole"])
        for k in range(lower, upper + 1)
    ]
    return str(min(test)), str(max(test))


def packet(path, seed):
    scan_path = path / "late.library.sealed.json.gz"
    scan, meta = load(scan_path), load(path / "late.library.score.json")
    prefix_path = path / "prefix.json.gz"
    prefix, answers = load(prefix_path), load(path / "answers.json.gz")
    assert scan["prefix"] == file_pin(prefix_path) and meta["seal"] == file_pin(scan_path)
    early = prefix["wire"]
    later = load(path / "hold-cipher.json.gz")["wire"]
    wire = [head + tail for head, tail in zip(early, later)]
    schedule = answers["schedule"]
    truth = prefix["bank"][answers["truth"]]
    coded = engine.encode(answers["bodies"], ALPHABET)
    assert all(audit.reencrypt(row[:WIDTH + HOLD], answers["deck"], schedule) == seen
               for row, seen in zip(coded, wire))
    reused = earlier_queries(seed, wire)
    records, accepted, possible, stats = [], 0, 0, Counter()
    duplicates = {tuple(x) for x in scan["rival_duplicates"]}
    compensation = {tuple(x["tails"]) for x in scan["compensated"]}
    for candidate in scan["wrong"]:
        pair = tuple(candidate["tails"])
        rows = list(truth)
        for (panel, boundary), tail in zip(scan["panels"], pair):
            rows[panel] = rows[panel][:boundary] + tail
        crib = engine.encode(rows, ALPHABET)
        settings = {}
        for i in candidate["settings"]:
            reused_result = reused.get((tuple(rows), i))
            if reused_result is not None:
                settings[i] = {**reused_result, "route": "sealed"}
                if reused_result["state"] == "feasible":
                    verify_witness(reused_result["witness"], crib, wire, menu()[i])
            else:
                settings[i] = setting_result(crib, early, later, wire, menu()[i])
            stats[settings[i]["route"]] += 1
        status = status_for([row["state"] for row in settings.values()])
        stats[status] += 1
        if pair in compensation:
            stats[f"compensated_{status}"] += 1
        records.append({"tails": pair, "compensated": pair in compensation, "status": status, "settings": settings})
        if pair not in duplicates:
            accepted += status == "feasible"
            possible += status != "infeasible"
    save(path / "veto.sealed.json.gz", {"late_library": file_pin(scan_path), "records": records})
    save(path / "veto.score.json", {
        "seed": seed, "counts": stats, "definite": accepted, "possible": possible,
        "pre_veto": meta["redraw"]["prob_absent_false_sole"],
        "post_veto_bounds": limits_for_redraw(meta, accepted, possible),
        "seal": file_pin(path / "veto.sealed.json.gz"),
    })


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, choices=SEEDS)
    args = parser.parse_args()
    exact.NODE_CAP = NODE_CAP
    if args.seed is not None:
        path = path_for(args.seed)
        try:
            bounded(path, "veto", 90, lambda: packet(path, args.seed))
        except CpuCap:
            sys.exit(124)
        return
    rows, counts = [], Counter()
    for entry in load(RESULT / "late_library.json")["rows"]:
        seed = entry["seed"]
        if "unknown" in entry:
            rows.append({"seed": seed, "unknown": "late library unavailable"})
            continue
        if not entry["legal_wrong"]:
            assert not entry["rivals"]
            rows.append({"seed": seed, "known_empty_at_24": True, "pre_veto": "0", "post_veto_bounds": ["0", "0"]})
            continue
        child = subprocess.run([sys.executable, "-B", __file__, "--seed", str(seed)])
        if child.returncode in (124, -signal.SIGXCPU):
            rows.append({
                "seed": seed, "unknown": "CPU cap",
                "pre_veto": entry["redraw"]["prob_absent_false_sole"],
                "post_veto_bounds": limits_for_redraw(entry, 0, entry["redraw_legal"]),
            })
            print(seed, "cap", flush=True)
            continue
        child.check_returncode()
        path = path_for(seed)
        row = load(path / "veto.score.json")
        row["time"] = load(path / "veto.time.json")
        rows.append(row)
        counts.update(row["counts"])
        print(seed, row["counts"], flush=True)
    save(RESULT / "veto_all.json", {
        "rows": rows, "counts": counts, "script": file_pin(Path(__file__)),
        "protocol": protocol_pin(
            "### Follow-up 10 — Test the eight-cell veto on every witnessed late alternative\n", "\n## Results\n"
        ),
    })
    print("veto", counts, flush=True)


if __name__ == "__main__":
    main()
