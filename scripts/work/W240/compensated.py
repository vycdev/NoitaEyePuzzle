#!/usr/bin/env python3
"""Verify the two-edit witness, its isolated conflicts and longer extensions."""

import json
import sys
import time

from source import ROOT, model
from engine import BULK, RESULT, action_menu, census, encode
from exact import Continuation
from horizons import probe, solve
from run import file_pin, load, save
from stress import bounded, budget_used
from study import CAP, CpuCap, packet_path, pin_note

import oracle


INVENTORY, SEED = "FI30", 240033


def describe_conflict(rows, wire, schedule):
    pair, _ = oracle.scan(rows, wire, schedule, model.SIZE)
    assert pair is not None
    before, after, direction = pair
    tapes = [oracle.trace(row, range(model.SIZE), schedule)[0] for row in rows]
    points = []
    for location in (before, after):
        body, cell = divmod(location, model.CRIB)
        points.append({
            "panel": model.NAMES[body], "cell": cell + 1,
            "slot": tapes[body][cell], "glyph": wire[body][cell],
        })
    old, new = points
    equality = old["slot"] == new["slot"], old["glyph"] == new["glyph"]
    assert equality == ((True, False) if direction == "slot" else (False, True))
    return {"direction": direction, "cells": points}


def evaluate(path):
    start = time.process_time()
    prefix, score, two, old_exact = (
        load(path / file) for file in (
            "prefix.json.gz", "score.json", "two_branches.score.json", "exact.sealed.json.gz",
        )
    )
    assert two["counts"]["legal_pairs_with_0_legal_single_edits"] == 1
    example = next(e for e in two["examples"] if e["legal_single_edits"] == 0)
    truth = prefix["bank"][score["truth_index"]]
    wire = prefix["wire"]
    both, singles = truth.copy(), []
    for panel, boundary, tail in zip(example["panels"], example["boundaries"], example["tails"]):
        both[panel] = truth[panel][:boundary] + tail
        one = truth.copy()
        one[panel] = both[panel]
        singles.append(one)
    menu, alphabet = action_menu(INVENTORY), model.ALPHABETS[INVENTORY]
    codes = [encode(rows, alphabet) for rows in (*singles, both)]
    fits = census(codes, wire, menu, model.SIZE, len(alphabet))["shared"]
    assert fits == [[], [], example["indices"]]
    conflicts = {
        str(i): [describe_conflict(one, wire, menu[i]) for one in codes[:2]] for i in fits[-1]
    }

    cipher = load(path / "answers.json.gz")["wire"]
    through32 = [row[model.CRIB:32] for row in cipher]
    combined_states, combined_keys = {}, {}
    for i in fits[-1]:
        state, witness = probe(
            Continuation(codes[-1], wire, through32, menu[i], model.SIZE, len(alphabet)), None
        )
        combined_states[str(i)] = state
        if witness:
            combined_keys[str(i)] = witness["deck"]
    plant = score["planted_index"]
    control = next(row for row in old_exact["memberships"] if row["member"] == score["truth_index"]
                   and row["index"] == plant)
    solver_input = path / "compensated.cipher-only.json.gz"
    save(solver_input, {
        "wire": cipher,
        "candidates": [
            {"cribs": both, "schedules": combined_states, "keys": combined_keys},
            {"cribs": truth, "schedules": {str(plant): control["state"]},
             "keys": {str(plant): control["physical_witness"]["deck"]} if control["state"] == "feasible" else {}},
        ],
    })
    seals = solve(solver_input, INVENTORY, start)
    assert all(state != "infeasible" for state in seals[1][0]["states"].values())
    output = path / "compensated.sealed.json.gz"
    save(output, {"input": file_pin(solver_input), "records": seals})
    return {
        "seed": SEED, "inventory": INVENTORY, "witness": example, "conflicts": conflicts,
        "isolated_full_menu_rejections": 2 * len(menu),
        "training_legal_pair_schedules": [menu[i] for i in fits[-1]],
        "truth_tails": [truth[p][b:] for p, b in zip(example["panels"], example["boundaries"])],
        "paired": [{k: v for k, v in record.items() if k != "latest_witness"} for record in seals[0]],
        "control": seals[1][0]["states"], "seal": file_pin(output),
    }


def main():
    path = packet_path(BULK / "primary", INVENTORY, SEED)
    extra = load(path / "two_branches.time.json")["cpu_seconds"]
    try:
        bounded(path, "compensated", lambda: evaluate(path), min(12, CAP - budget_used(path) - extra))
    except CpuCap:
        receipt = {"seed": SEED, "inventory": INVENTORY, "state": "CPU cap"}
    else:
        receipt = load(path / "compensated.score.json")
    save(RESULT / "compensated.json", {
        **receipt,
        "fixed_test_sha256": pin_note(
            "### Follow-up 7 — Explain and forecast the compensated pair\n",
            "\n<!-- End of Follow-up 7 protocol. -->",
        ),
        "code": file_pin(ROOT / "scripts/work/W240/compensated.py"),
    })
    print(json.dumps(receipt), flush=True)


if __name__ == "__main__":
    main()
