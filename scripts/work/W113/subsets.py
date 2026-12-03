#!/usr/bin/env python3
"""Find the minimum number of bodies needed to prove an 80-rank floor."""

import itertools
import json
import signal
import time
from pathlib import Path

from ablate import PHASES, inspect, new_arm
from screen import (ABBREVIATIONS, OUT, ROOT, cap_expired, direct_body, input_tapes,
                    integral_choices, integral_masks, raw_choices, sha, utc)
from translation import members, rotate


FIELD = 83
ALL_BODIES = tuple(range(9))
FEASIBLE = "four_omissions_feasible"
EXCLUDED = "four_omissions_excluded"


def project_witness(tapes, subset, parent, witness):
    indices = [witness["path"][parent.index(body)] for body in subset]
    drift = witness["drift"]
    shifts = witness["phase_shifts"]
    omitted = set(witness["omissions"])
    primary = 0
    replay = set()
    for body, index in zip(subset, indices):
        tape = tapes[body]
        integrals = integral_choices(tape, FIELD)[0][index]
        first = integral_masks(integrals, FIELD, drift)
        independent = direct_body(tape, FIELD, drift, list(raw_choices(tape, FIELD))[index])
        for r, (base, other, shift) in enumerate(zip(first, independent, shifts)):
            primary |= rotate(base, shift, FIELD)
            inverse_gauge = -drift if r % 2 else drift
            replay.update((rank + shift + inverse_gauge) % FIELD for rank in members(other))
    assert set(members(primary)) == replay and omitted.isdisjoint(replay)
    return {"drift": drift, "path": indices, "phase_shifts": shifts,
            "omissions": witness["omissions"], "occupied_union_size": len(replay)}


def initial_rows(ablations):
    rows = {}
    for omit, name in enumerate(ABBREVIATIONS):
        subset = tuple(i for i in ALL_BODIES if i != omit)
        rows[subset] = ablations["body_deletions"][name]
    return rows


def search(tapes, results):
    for size in range(7, 0, -1):
        # A feasible direct parent gives a complete answer before any new search.
        layer = list(itertools.combinations(ALL_BODIES, size))
        for subset in layer:
            row = new_arm(subset, PHASES)
            results[subset] = row
            parent = next((candidate for candidate in results
                           if len(candidate) == size + 1 and set(subset) <= set(candidate)
                           and results[candidate]["status"] == FEASIBLE), None)
            if parent is None:
                inspect([tapes[i] for i in subset], [row])
            else:
                witness = project_witness(tapes, subset, parent, results[parent]["witness"])
                row.update(status=FEASIBLE, inherited_from=results[parent]["body_order"], witness=witness)
            if parent is None:
                print(f"{size}-body subset {','.join(row['body_order'])} {row['status']}", flush=True)
        if all(results[subset]["status"] == FEASIBLE for subset in layer):
            return


def brackets(results):
    excluding_size = min(len(subset) for subset, row in results.items() if row["status"] == EXCLUDED)
    feasible = [set(subset) for subset, row in results.items() if row["status"] == FEASIBLE]
    covered_size = max(size for size in range(excluding_size)
                       if all(any(set(choice) <= proven for proven in feasible)
                              for choice in itertools.combinations(ALL_BODIES, size)))
    assert covered_size < excluding_size
    return covered_size + 1, excluding_size


def main():
    assert __debug__, "Run with assertions enabled."
    previous_stages = ("controls_initial", "controls", "triples", "refinement", "nulls", "ablations",
                       "certificates")
    receipts = {name: json.loads((OUT / f"{name}.json").read_text()) for name in previous_stages}
    for path, digest in receipts["triples"]["source_sha256"].items():
        assert sha((ROOT / path).read_bytes()) == digest
    assert receipts["ablations"]["status"] == "complete"
    cpu_budget = min(410, 895 - sum(receipt["cpu_seconds"] for receipt in receipts.values()))
    assert cpu_budget > 0
    start_time, started_utc = time.process_time(), utc()
    signal.signal(signal.SIGPROF, cap_expired)
    signal.setitimer(signal.ITIMER_PROF, cpu_budget)
    results = initial_rows(receipts["ablations"])
    try:
        tapes, framing = input_tapes()
        assert framing == receipts["triples"]["framing"]
        search(tapes, results)
        status = "complete"
    except TimeoutError:
        for row in results.values():
            if row["status"] == "pending":
                row["status"] = "UNKNOWN_cpu_cap"
        status = "UNKNOWN_cpu_cap"
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
    lower, upper = brackets(results)
    smallest = next(subset for subset, row in results.items()
                    if len(subset) == upper and row["status"] == EXCLUDED)
    reference = receipts["triples"]["arms"]["extension_nine"]["saved_witness"]
    projected = project_witness(tapes, smallest, ALL_BODIES,
                                {**reference, "path": reference["body_path_indices"]})
    assert projected["occupied_union_size"] == 80
    receipt = {"status": status, "started_utc": started_utc, "finished_utc": utc(),
               "cpu_seconds": round(time.process_time() - start_time, 3), "cpu_cap_seconds": cpu_budget,
               "source_sha256": sha(Path(__file__).read_bytes()),
               "min_excluding_body_count_bounds": [lower, upper],
               "smallest_example_omitted_triple": {"bodies": results[smallest]["body_order"], **projected},
               "arms": list(results.values())}
    with (OUT / "subsets.json").open("x", encoding="utf-8") as handle:
        json.dump(receipt, handle, indent=2)
        handle.write("\n")


if __name__ == "__main__":
    main()
