#!/usr/bin/env python3
"""Recheck previously certified wrong letters on full-length continuations."""

import argparse
import importlib.util
import signal
import subprocess
import sys
from collections import Counter
from pathlib import Path

from solver import BULK, RESULT, BatchQueries, engine, oracle
from fixtures import ALPHABET, READERS, SIZE, WIDTH, menu, model
from late_openers import CPU, WORK, selections
from run import file_pin, load, save
from replay import decode

spec = importlib.util.spec_from_file_location("w294_study", Path(__file__).with_name("study.py"))
study = importlib.util.module_from_spec(spec)
spec.loader.exec_module(study)

OUT = BULK / "lift"


def recheck(seed, path):
    source = WORK / f"ticket-{seed}"
    before = selections()[seed]
    score = load(source / "score.json")
    assert score["horizons"]["full"]["disposition"] == "legal"
    prefix = load(source / "prefix.json.gz")["wire"]
    tails = load(source / "tail.json.gz")
    sealed = load(source / "full.sealed.json.gz")["result"]
    bodies = load(source / "answers.private.json.gz")["full"]
    actual = engine.encode(bodies, ALPHABET)
    observed = [a + b for a, b in zip(prefix, tails)]
    index = before["chosen"]["bank_index"]
    crib = study.encoded_bank()[index]
    positions = {}
    for cell in before["metrics"]["40"]["grade"]["wrong_cells"]:
        panel, offset = model.NAMES.index(cell["body"]), cell["cell"] - 1
        assert actual[panel][offset] == ALPHABET.index(cell["truth"])
        positions[panel, offset - WIDTH] = ALPHABET.index(cell["forecast"])
    assert set(m["schedule_index"] for m in sealed["memberships"]) == set(before["train_schedules"])
    confirmed_overall, records, witnesses = set(positions), [], []
    for member in sealed["memberships"]:
        assert member["member"] == index
        schedule_number = member["schedule_index"]
        setting = menu()[schedule_number]
        if member["state"] == "feasible":
            key = member["physical_witness"]["deck"]
            decoded = [decode(wire, key, setting) for wire in observed]
            assert all(tuple(row[:WIDTH]) == p for row, p in zip(decoded, crib))
            assert [oracle.trace(row, key, setting)[0] for row in decoded] == observed
            agree = [decoded[i][j + WIDTH] == p for (i, j), p in positions.items()]
            assert all(agree)
            dists = [sum(a != b for a, b in zip(one, two)) for one, two in zip(decoded, actual)]
            witnesses.append({"schedule_index": schedule_number, "schedule": setting, "differences_by_body": dists,
                              "total_differences": sum(dists), "total_cells": sum(map(len, decoded)),
                              "checked_historical_wrong_cells": sum(agree)})
        if member["state"] == "infeasible":
            records.append({"schedule_index": schedule_number, "proof": "already excluded at full length"})
            continue
        query = BatchQueries(crib, prefix, [row[:40 - WIDTH] for row in tails], setting, SIZE, READERS, future=True)
        hint = member.get("physical_witness", {}).get("deck")
        groups, confirmed, unknown, disputed = [sorted(positions)], set(), set(), set()
        while groups:
            group = groups.pop()
            if not group:
                continue
            sparse = {cell: positions[cell] for cell in group}
            reference = bytes(sparse.get((i, j), 255) for i in range(len(crib)) for j in range(40 - WIDTH))
            status, witness = query.query(reference, hint)
            if status == "infeasible":
                confirmed.update(group)
            elif status == "feasible":
                disputed.update(cell for cell in group if witness["plaintext"][cell[0]][cell[1]] != positions[cell])
                groups.append([cell for cell in group if cell not in disputed])
            elif len(group) > 1:
                split = len(group) // 2
                groups.extend((group[split:], group[:split]))
            else:
                unknown.update(group)
        assert not disputed, (schedule_number, disputed)
        confirmed_overall.intersection_update(confirmed)
        records.append({"schedule_index": schedule_number, "confirmed": sorted(confirmed), "unknown": sorted(unknown),
                        "work": query.stats})
    save(path / "score.json", {
        "seed": seed, "selected_cells": before["metrics"]["40"]["grade"]["wrong_cells"],
        "certified_wrong_cells_at_full_length": len(confirmed_overall), "witnesses": witnesses, "schedules": records,
        "full_forecast_seal": file_pin(source / "full.sealed.json.gz"),
    })


def work(seed):
    path = OUT / f"ticket-{seed}"
    return study.timed(path, "lift", ("prior",), lambda: recheck(seed, path), CPU)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int)
    args = parser.parse_args()
    if args.seed is not None:
        return work(args.seed)
    OUT.mkdir(exist_ok=True)
    rows = []
    for entry in load(RESULT / "late_openers.json")["rows"]:
        if entry.get("horizons", {}).get("full", {}).get("disposition") != "legal":
            continue
        seed = entry["seed"]
        path = OUT / f"ticket-{seed}"
        path.mkdir()
        prior = sum(t["cpu_seconds"] for t in entry["timing"].values())
        save(path / "prior.time.json", {"cpu_seconds": prior})
        child = subprocess.run([sys.executable, "-B", __file__, "--seed", str(seed)])
        if child.returncode in (124, -signal.SIGXCPU):
            rows.append({"seed": seed, "capped": True, "cpu_remaining": CPU - prior})
            continue
        child.check_returncode()
        record = load(path / "score.json")
        records = Counter()
        for schedule in record["schedules"]:
            records.update(schedule.get("work", {}))
        record["work_totals"] = records
        record["prior_cpu_seconds"] = prior
        record["audit_cpu_seconds"] = load(path / "lift.time.json")["cpu_seconds"]
        rows.append(record)
    save(RESULT / "lift.json", {"rows": rows, "code": file_pin(Path(__file__)),
                                 "original_stress": file_pin(RESULT / "late_openers.json")})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
