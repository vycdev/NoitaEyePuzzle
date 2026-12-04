#!/usr/bin/env python3
"""Use short-prefix exclusions to prove full-length wrong-opening forecasts."""

import argparse
import signal
import subprocess
import sys
from functools import partial
from pathlib import Path

from lift import OUT as LIFT, study
from solver import BULK, RESULT, BatchQueries, oracle
from fixtures import ALPHABET, READERS, SIZE, WIDTH, menu, model
from late_openers import CPU, WORK, selections
from replay import decode
from run import file_pin, load, save

OUT = BULK / "later_forecasts"
HORIZONS = ((41, 48), (49, 64), (65, 80))
STAGES = tuple(str(end) for _, end in HORIZONS)


def full_case(seed):
    source = WORK / f"ticket-{seed}"
    case = load(source / "full.sealed.json.gz")["result"]
    live = [r for r in case["memberships"] if r["state"] != "infeasible"]
    first = load(source / "prefix.json.gz")["wire"]
    tails = load(source / "tail.json.gz")
    all_wire = [head + tail for head, tail in zip(first, tails)]
    crib = study.encoded_bank()[selections()[seed]["chosen"]["bank_index"]]
    decoded_tails = []
    for member in live:
        if member["state"] != "feasible":
            continue
        setting = menu()[member["schedule_index"]]
        for key in [member["physical_witness"]["deck"], *member.get("alternative_decks", ())]:
            rows = [decode(wire, key, setting) for wire in all_wire]
            assert [tuple(row[:WIDTH]) for row in rows] == list(crib)
            assert [oracle.trace(row, key, setting)[0] for row in rows] == all_wire
            decoded_tails.append([row[WIDTH:] for row in rows])
    assert len(decoded_tails) >= 2
    return live, first, tails, crib, decoded_tails


def test_block(seed, path, start, end):
    live, first, tails, crib, examples = full_case(seed)
    held = [row[:end - WIDTH] for row in tails]
    reference = {(i, j): p for i, row in enumerate(examples[0])
                 for j, p in enumerate(row) if start <= WIDTH + j + 1 <= end
                 and all(r[i][j] == p for r in examples[1:])}
    proved_all, details = set(reference), []
    full_ambiguities = {(i, j) for i, row in enumerate(examples[0])
                        for j, p in enumerate(row) if start <= WIDTH + j + 1 <= end and (i, j) not in reference}
    for member in live:
        index = member["schedule_index"]
        setting = menu()[index]
        query = BatchQueries(crib, first, held, setting, SIZE, READERS, future=True)
        hint = member.get("physical_witness", {}).get("deck")
        proof, disputed, unknown = set(), set(), set()
        groups = [sorted(reference)]
        while groups:
            group = [cell for cell in groups.pop() if cell not in disputed]
            if not group:
                continue
            wanted = {cell: reference[cell] for cell in group}
            target = bytes(wanted.get((i, j), 255) for i, row in enumerate(held) for j in range(len(row)))
            cap = 25_000 if len(group) == 1 else 16_384
            left, witness = query.route(target, hint, cap, 0)
            right = None
            if left != 1:
                right, witness = query.route(target, hint, cap, 1)
            if left == 1 or right == 1:
                assert left != 0
                key, plain = witness["deck"], witness["plaintext"]
                for head, row, given, tail in zip(crib, plain, first, held):
                    assert oracle.trace(list(head) + row, key, setting)[0] == given + tail
                changes = {cell for cell in reference if plain[cell[0]][cell[1]] != reference[cell]}
                assert changes.intersection(group)
                disputed.update(changes)
                groups.append(group)
                full = [oracle.decode_toy(head, tail, setting, key, READERS) for head, tail in zip(crib, tails)]
                if list(map(len, full)) == list(map(len, tails)):
                    assert [oracle.trace(list(head) + row, key, setting)[0] for head, row in zip(crib, full)] == [
                        a + b for a, b in zip(first, tails)
                    ]
                    full_ambiguities.update(changes)
            elif left == right == 0:
                proof.update(group)
            elif len(group) > 1:
                split = len(group) // 2
                groups.extend((group[split:], group[:split]))
            else:
                unknown.update(group)
        assert not proof.intersection(disputed)
        proved_all.intersection_update(proof)
        details.append({"schedule_index": index, "status": member["state"], "proved": len(proof),
                        "differing_truncated": len(disputed), "unknown": len(unknown - disputed), "work": query.stats})
    assert not proved_all.intersection(full_ambiguities)
    save(path / f"{end}.sealed.json", {"block": [start, end], "reference_cells": len(reference),
                                      "available_full_witnesses": len(examples), "known_full_ambiguous": len(full_ambiguities),
                                      "proofs": [(i, j + WIDTH, reference[i, j]) for i, j in sorted(proved_all)],
                                      "schedules": details})


def score(seed, path):
    truth = load(WORK / f"ticket-{seed}" / "answers.private.json.gz")["full"]
    result = []
    for start, end in HORIZONS:
        if not (path / f"{end}.time.json").exists():
            result.append({"block": [start, end], "state": "not completed"})
            continue
        row = load(path / f"{end}.sealed.json")
        wrong = [{"body": model.NAMES[i], "cell": j + 1, "forecast": ALPHABET[p], "truth": truth[i][j]}
                 for i, j, p in row["proofs"] if ALPHABET[p] != truth[i][j]]
        result.append({**row, "wrong_cells": wrong, "seal": file_pin(path / f"{end}.sealed.json")})
    save(path / "score.json", {"seed": seed, "blocks": result})


def worker(seed, stage):
    path = OUT / f"ticket-{seed}"
    prior = ["prior", *(p for p in STAGES[:STAGES.index(stage)] if (path / f"{p}.time.json").exists())] if stage != "score" else [
        "prior", *(p for p in STAGES if (path / f"{p}.time.json").exists())
    ]
    if stage == "score":
        if (path / "cap.json").exists():
            already = sum(load(path / f"{p}.time.json")["cpu_seconds"] for p in prior)
            save(path / "residue.time.json", {"cpu_seconds": CPU - 2 - already})
            prior.append("residue")
        return study.timed(path, stage, prior, partial(score, seed, path), CPU)
    start, end = HORIZONS[STAGES.index(stage)]
    return study.timed(path, stage, prior, partial(test_block, seed, path, start, end), CPU - 2)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int)
    parser.add_argument("--stage", choices=(*STAGES, "score"))
    args = parser.parse_args()
    if args.seed is not None:
        return worker(args.seed, args.stage)
    OUT.mkdir(exist_ok=True)
    rows = []
    for case in load(RESULT / "lift.json")["rows"]:
        seed = case["seed"]
        if case.get("capped"):
            continue
        path = OUT / f"ticket-{seed}"
        path.mkdir()
        prior = case["prior_cpu_seconds"] + case["audit_cpu_seconds"]
        save(path / "prior.time.json", {"cpu_seconds": prior})
        for stage in STAGES:
            child = subprocess.run([sys.executable, "-B", __file__, "--seed", str(seed), "--stage", stage])
            if child.returncode in (124, -signal.SIGXCPU):
                save(path / "cap.json", {"stage": stage})
                break
            child.check_returncode()
        child = subprocess.run([sys.executable, "-B", __file__, "--seed", str(seed), "--stage", "score"])
        if child.returncode in (124, -signal.SIGXCPU):
            rows.append({"seed": seed, "score_capped": True, "seals": [
                file_pin(path / f"{stage}.sealed.json") for stage in STAGES if (path / f"{stage}.time.json").exists()
            ]})
        else:
            child.check_returncode()
            result = load(path / "score.json")
            result["charged_previous_cpu"] = prior
            result["timing"] = {stage: load(path / f"{stage}.time.json") for stage in (*STAGES, "score")
                                if (path / f"{stage}.time.json").exists()}
            if (path / "cap.json").exists():
                result["capped"] = load(path / "cap.json")
            rows.append(result)
    save(RESULT / "long_forecasts.json", {"rows": rows, "code": file_pin(Path(__file__)),
                                           "lift_seal": file_pin(RESULT / "lift.json")})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
