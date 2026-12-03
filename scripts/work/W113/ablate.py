#!/usr/bin/env python3
"""Find reduced sets of phase or body constraints that still forbid four omissions."""

import itertools
import json
import signal
import time
from pathlib import Path

from screen import (ABBREVIATIONS, OPPORTUNITIES, OUT, ROOT, cap_expired, check_rung, input_tapes,
                    placements, sha, utc)
from translation import members, replay_witness


FIELD = 83
PHASES = tuple(range(4))


def new_arm(bodies, phases):
    return {"body_order": [ABBREVIATIONS[index] for index in bodies], "phases": phases,
            "menu_size": FIELD * 2 ** sum(len(OPPORTUNITIES[index]) for index in bodies),
            "paths_checked": 0, "status": "pending", "witness": None}


def verify_projection(occupied, independent, phases, pattern, drift):
    witness = replay_witness(occupied, pattern, FIELD)
    inverse_union = set()
    for phase, mask, shift in zip(phases, independent, witness["phase_shifts"]):
        baseline_offset = drift if phase % 2 else -drift
        inverse_union.update((code - baseline_offset + shift) % FIELD for code in members(mask))
    assert len(inverse_union) == witness["occupied_union_size"]
    assert sorted(set(range(FIELD)) - inverse_union) == witness["all_omitted_ranks"]
    assert set(pattern).isdisjoint(inverse_union)
    return witness


def inspect(tapes, arms):
    pending = list(arms)
    for drift, path, original, original_replay in placements(tapes, FIELD):
        for arm in pending[:]:
            phases = arm["phases"]
            primary = tuple(original[r] for r in phases)
            replay = tuple(original_replay[r] for r in phases)
            arm["paths_checked"] += 1
            if check_rung(primary, replay, 3, FIELD) is None:
                continue
            quadruple = check_rung(primary, replay, 4, FIELD)
            if quadruple is not None:
                witness = verify_projection(primary, replay, phases, quadruple, drift)
                arm.update(status="four_omissions_feasible", witness={"drift": drift, "path": path, **witness})
                pending.remove(arm)
        if not pending:
            break
    for arm in pending:
        assert arm["paths_checked"] == arm["menu_size"]
        arm["status"] = "four_omissions_excluded"


def main():
    assert __debug__, "Run with assertions enabled."
    previous_stages = ("controls_initial", "controls", "triples", "refinement", "nulls")
    receipts = {name: json.loads((OUT / f"{name}.json").read_text()) for name in previous_stages}
    for path, digest in receipts["triples"]["source_sha256"].items():
        assert sha((ROOT / path).read_bytes()) == digest
    assert receipts["refinement"]["status"] == "complete"
    assert receipts["refinement"]["arms"]["historical_eight"]["paths_by_higher_rung"]["4"] == 0
    total_cpu = sum(receipt["cpu_seconds"] for receipt in receipts.values())
    cpu_budget = min(160, 897 - total_cpu)
    assert cpu_budget > 0
    phase_arms = {label: {str(drop): new_arm(range(count), tuple(r for r in PHASES if r != drop))
                          for drop in PHASES}
                  for label, count in (("historical_eight", 8), ("extension_nine", 9))}
    body_sets = {name: tuple(i for i in range(9) if i != drop)
                 for drop, name in enumerate(ABBREVIATIONS)}
    body_arms = {name: new_arm(bodies, PHASES) for name, bodies in body_sets.items()}
    body_arms["E5"].update(status="four_omissions_excluded", paths_checked=21248,
                           reused="refinement.json: historical_eight")
    started_utc, start_time = utc(), time.process_time()
    signal.signal(signal.SIGPROF, cap_expired)
    signal.setitimer(signal.ITIMER_PROF, cpu_budget)
    try:
        tapes, framing = input_tapes()
        assert framing == receipts["triples"]["framing"]
        for label, count in (("historical_eight", 8), ("extension_nine", 9)):
            inspect(tapes[:count], phase_arms[label].values())
            print(f"Phase deletions complete for {label}", flush=True)
        for name, indices in body_sets.items():
            if name != "E5":
                inspect([tapes[i] for i in indices], [body_arms[name]])
                print(f"Body deletion complete for {name}", flush=True)
        status = "complete"
    except TimeoutError:
        status = "UNKNOWN_cpu_cap"
        groups = [*phase_arms.values(), body_arms]
        for arm in itertools.chain.from_iterable(group.values() for group in groups):
            if arm["status"] == "pending":
                arm["status"] = "UNKNOWN_cpu_cap"
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
    receipt = {"status": status, "started_utc": started_utc, "finished_utc": utc(),
               "cpu_seconds": round(time.process_time() - start_time, 3), "cpu_cap_seconds": cpu_budget,
               "source_sha256": sha(Path(__file__).read_bytes()), "phase_deletions": phase_arms,
               "body_deletions": body_arms}
    with (OUT / "ablations.json").open("x", encoding="utf-8") as handle:
        json.dump(receipt, handle, indent=2)
        handle.write("\n")


if __name__ == "__main__":
    main()
