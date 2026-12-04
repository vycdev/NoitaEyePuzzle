"""Recover the saved checked intervals after an output serialization error."""

from dataclasses import asdict
from hashlib import sha256
import importlib.util
import json
import sys
import time

import numpy as np

from closeout315 import save, utc
from fixtures315 import SEED
from frames import (BULK, FRAME_PIN, LENGTHS, PARTITION, PINS, RESULTS, SOURCE, eye_frames,
                    full_cycles, make_cycles, placement_report)
from incumbent import Proposer
from native import Anchor, Model, pin


def load_driver():
    spec = importlib.util.spec_from_file_location("w315_original_driver", SOURCE / "run.py")
    driver = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(driver)
    return driver


def scalar(value):
    if isinstance(value, np.integer):
        return int(value)
    raise TypeError(f"Unexpected receipt type {type(value).__name__}")


def nine_driver(driver):
    original_save = driver.save

    def serializable(path, value):
        if path.name == "nine.json":
            value["serialization_adapter_sha256"] = pin(SOURCE / "recover315.py")
        original_save(path, json.loads(json.dumps(value, default=scalar)))

    driver.save = serializable
    driver.optimize("nine")


def stitch(recipes, times):
    catalogs = []
    chunks = []
    closed = {}
    for key, entries in sorted(recipes.items()):
        period, cap = map(int, key.split("/"))
        model = Model(times, period)
        rows = []
        for rank in range(model.anchors):
            row = Anchor(model.menu(rank, cap), rank, model.anchor_label(rank))
            row.nodes = row.hall_repairs = None
            runs = entries.get(str(rank), [])
            for start, stop, records, candidates, proof_hash in runs:
                if start != row.covered or not start < stop <= row.menu:
                    raise ValueError("Saved intervals do not stitch")
                row.covered = stop
                row.proofs += records
                row.survived += candidates
                row.chunks += 1
                row.pin_chain = sha256(bytes.fromhex(row.pin_chain) + bytes.fromhex(proof_hash)).hexdigest()
                chunks.append((period, cap, rank, model.bits[model.order[rank]],
                               [model.bits[i] for i in model.order[rank + 1:]],
                               [start, stop, records, candidates, proof_hash], row.menu, row))
            rows.append(row)
        complete = all(row.covered == row.menu for row in rows)
        survived = sum(row.survived for row in rows)
        if complete:
            closed[period, cap] = survived
        catalogs.append({"period": period, "cap": cap, "survived": survived,
                         "status": "EXHAUSTED" if complete else "OPEN",
                         "anchors": [{key: value for key, value in asdict(row).items()
                                      if key != "replay"} for row in rows]})
    return catalogs, chunks, closed


def repair(driver):
    started = time.process_time()
    start_utc = utc()
    recipe_path = RESULTS / "eight_replay.json"
    first, second = eye_frames(ninth=False)
    cycles = full_cycles(first[0], PARTITION)
    initial = placement_report(cycles, first, second)
    initial.update(origin="initial", step=0, search_sequence=0)
    incumbents = [initial]
    recipes = json.loads(recipe_path.read_bytes())
    catalogs, _, closed = stitch(recipes, first[0])
    required = {(35, 20): 0, (35, 21): 17, (37, 19): 0, (37, 20): 0,
                (37, 21): 0, (37, 22): 2}
    if closed != required:
        raise ValueError("Recovered marginal closure differs from the original output")
    proposer = Proposer(first[0], PARTITION, SEED)

    def verify_improvement(order, trial):
        last[:] = [(order, trial)]
        if sum(np.count_nonzero(counts)
               for counts in proposer.occupancy(np.array([proposer.index[x] for x in order]))) == 49:
            raise StopIteration

    last = []
    try:
        proposer.search(max(0., started + 4.85 - time.process_time()), cycles, (20, 20),
                        verify_improvement)
    except StopIteration:
        pass
    if last:
        order, trial = last[-1]
        witness = placement_report(make_cycles(order, PARTITION, first[0]), first, second)
        witness.update(origin="deterministic_replay", step=trial, search_sequence=1)
        incumbents.append(witness)
    upper = incumbents[-1]["total"]
    proof = {"counts": None, "visited_pairs": 34, "open_tile": [17, 0, 0], "exhausted": True,
             "terminal_source": "original run stdout after native independent Hall checks"}
    open_cells = [[10, a, cost - 10 - a] for cost in range(54, upper)
                  for a in range(21, 36) if 22 <= cost - 10 - a <= 37]
    original_cpu_upper = 1189.0
    used = time.process_time() - started
    prior_recovery_charge = 3.8
    if used + prior_recovery_charge > 9.0:
        raise RuntimeError("Serialization recovery exceeded its reserved CPU allowance")
    restored = {
        "status": "UNKNOWN", "initial_floor": 49, "floor": 54, "upper": upper,
        "marginal_floors": {35: 21, 37: 22}, "full_ceiling_grid": 304,
        "demand_sha256": FRAME_PIN, "input_pins": PINS, "source_pins": driver.source_pins(),
        "incumbents": incumbents, "catalogs": catalogs, "pairs": {"21/22": proof},
        "open_allocations_below_upper": open_cells, "panels": LENGTHS[:8],
        "cpu_limit": 1200, "cpu_seconds": original_cpu_upper + prior_recovery_charge + used,
        "utc_finished": utc(), "serialization_recovery": {
            "utc_started": start_utc, "recover_cpu_seconds": used,
            "earlier_capped_replay_cpu_charge": prior_recovery_charge,
            "original_cpu_upper_bound": original_cpu_upper,
            "historical_upper_stdout": 59, "historical_upper_regenerated": upper == 59,
            "replayed_proposals": proposer.trials, "additional_joint_replay": "UNKNOWN",
            "replay_recipe_sha256": pin(recipe_path), "adapter_sha256": pin(SOURCE / "recover315.py"),
        },
    }
    receipt_path = RESULTS / "eight.json"
    save(receipt_path, restored)
    save(RESULTS / "first_eight_seal.json", {
        "utc": utc(), "pins": driver.source_pins(), "receipt_sha256": pin(receipt_path),
        "replay_sha256": pin(recipe_path), "floor": 54, "upper": upper,
        "status": "UNKNOWN", "selected_witness": incumbents[-1],
    })
    print(json.dumps({"floor": 54, "upper": upper, "trials": proposer.trials,
                      "cpu_used": used, "joint_pairs": 34}), flush=True)


def main():
    mode, = sys.argv[1:]
    driver = load_driver()
    if mode == "eight":
        repair(driver)
    elif mode == "nine":
        nine_driver(driver)
    else:
        raise ValueError(f"Unknown serialization recovery mode {mode}")


if __name__ == "__main__":
    main()
