#!/usr/bin/env python3
"""Certify held-out token ambiguity at a fixed planted action schedule."""

import time
from collections import Counter

import model
import near_edit
import oracle
from run import BULK, ROOT, codes, file_pin, load, save


CAP = 120


def main():
    began, wall = time.process_time(), time.monotonic()
    answer = load(BULK / "forcing/answers.json.gz")
    forecasts = load(ROOT / "results/work/W122/continuation.json")["packets"]
    parents = load(BULK / "forcing/prefix.sealed.json.gz")
    examples, records = {}, []
    for packet, expected, forecast in zip(parents, answer, forecasts):
        seed, cohort, inventory = packet["seed"], packet["cohort"], packet["inventory"]
        assert seed == expected["seed"] == forecast["seed"]
        alphabet = model.ALPHABETS[inventory]
        schedule = expected["schedule"]
        full = codes(expected["bodies"], inventory)
        wire = expected["cipher"]
        through32 = [row[:32] for row in wire]
        baseline = [near_edit.full_track(row, schedule) for row in full]
        short_oracle = [row[:32] for row in full]
        projected = forecast["methods"]["crib_only"]["rows"]
        counts = Counter()
        clocks = [Counter() for _ in range(model.HOLD)]
        for body in range(len(model.NAMES)):
            for clock in range(model.HOLD):
                position = model.CRIB + clock
                initial = full[body][position]
                matches = Counter()
                for replacement in range(len(alphabet)):
                    if replacement == initial:
                        continue
                    if time.process_time() - began >= CAP:
                        raise TimeoutError("Held-out ambiguity check exceeded CPU cap")
                    counts["edits"] += 1
                    current = short_oracle.copy()
                    current[body] = current[body].copy()
                    current[body][position] = replacement
                    virtual = [row for row, _ in baseline]
                    virtual[body] = near_edit.transport(*baseline[body], {position: replacement}, schedule)
                    observed = oracle.scan(current, through32, schedule, model.SIZE)
                    assert observed == near_edit.trace_certificate([v[:32] for v in virtual], through32)
                    if observed[0] is not None:
                        continue
                    assert projected[body][clock] == "·"
                    matches["through32"] += 1
                    alternative_full = full.copy()
                    alternative_full[body] = alternative_full[body].copy()
                    alternative_full[body][position] = replacement
                    full_check = oracle.scan(alternative_full, wire, schedule, model.SIZE)
                    assert full_check == near_edit.trace_certificate(virtual, wire)
                    if full_check[0] is None:
                        matches["full"] += 1
                    for horizon, result in (("through32", observed), ("full", full_check)):
                        key = f"{cohort}/{horizon}"
                        if result[0] is None and key not in examples:
                            examples[key] = {
                                "seed": seed, "body": model.NAMES[body], "one_based_token": position + 1,
                                "change": [alphabet[initial], alphabet[replacement]], "schedule": schedule,
                                "bindings": result[1],
                            }
                for horizon in ("through32", "full"):
                    counts[f"{horizon}_edits"] += matches[horizon]
                    counts[f"{horizon}_cells"] += matches[horizon] > 0
                    clocks[clock][f"{horizon}_cells"] += matches[horizon] > 0
        records.append({"seed": seed, "cohort": cohort, "counts": counts, "by_clock": clocks})
        print(seed, counts, flush=True)
    save(ROOT / "results/work/W122/hold_ambiguity.json", {
        "packets": records, "first_witnesses": examples,
        "cpu_seconds": time.process_time() - began, "wall_seconds": time.monotonic() - wall,
        "code": file_pin(ROOT / "scripts/work/W122/hold_ambiguity.py"),
    })


if __name__ == "__main__":
    main()
