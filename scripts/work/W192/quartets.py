"""Exhaust the frozen total-45 quartet menus and replay every decisive split."""

from collections import Counter
from contextlib import ExitStack
from itertools import combinations
import json
from pathlib import Path
import resource
import sys
import time

from common import LENGTHS, MENU, ROOT, digest, guard, load_native, placement, read, write

from audit import csv_times
from followup import QuartetModel, controls as coupled_controls
from reduce_rows import complete_farkas, reduced
from replay import QuartetAccess
from five import controls as five_controls


def qualify():
    library = load_native()
    start = time.process_time()
    coupled = coupled_controls(library)
    quartet_cpu = time.process_time() - start
    start = time.process_time()
    fifth = five_controls(library, start + 900)
    write("qualification", {"utc": placement.stamp(), "coupled": coupled,
                            "quartet_cpu_seconds": quartet_cpu, "five": fifth,
                            "five_cpu_seconds": time.process_time() - start,
                            "source_sha256": {name: placement.sha(Path(__file__).with_name(name))
                                              for name in ("common.py", "quartets.py", "five.py")},
                            "native_source_sha256": placement.sha(ROOT / "scripts/work/W173/offsets.cpp")})


def framing():
    preexisting, time_sets, references = placement.eye_inputs()
    hold, independent, lengths = csv_times()
    if independent != time_sets or hold != 66 or sum(lengths) != 906 or len(independent) != 82:
        raise ValueError("CSV time sets differ from the frozen frame")
    if any(not any(t % 2 for t in values) for values in independent.values()):
        raise ValueError("Short-cycle same-clock capacity premise does not hold")
    return independent, {
        "hold": hold, "suffix_lengths": lengths, "suffix_events": sum(lengths),
        "time_sets_sha256": digest({x: sorted(values) for x, values in independent.items()}),
        "trace_sha256": digest(preexisting["frames"]),
        "regression_witnesses": [{"ceilings": [10, *caps], "replayed_pairs_and_triples": count}
                                 for caps, _, count in references],
        "input_sha256": {name: placement.sha(ROOT / name) for name in
                         ("data/derived/messages.json", "data/derived/trigrams.csv",
                          "results/work/W157/full_triples.json")},
    }


def inspect_proof(proof, times, labels, budgets, deadline):
    checker = QuartetAccess(times, labels, budgets, deadline)
    tally = Counter()
    checker.verify(proof, {}, tally)
    guard(deadline, "integer replay CPU cap")
    return {"proof": proof, "rows": dict(tally), "local_conflicts": dict(checker.checked),
            "sha256": digest(proof)}


def inspect_witness(candidate, labels, independent, budgets, deadline):
    witness = [[labels[x] for x in group] for group in candidate]
    checker = QuartetAccess(independent, labels, budgets, deadline)
    old = checker.witness(witness)
    counts = []
    for group, occupants in enumerate(candidate):
        if tuple(sorted(set(occupants))) != tuple(occupants):
            raise ValueError("Solver membership is not canonical")
        orbit = checker.literal[group]
        checked = 0
        for selected in combinations(occupants, 4):
            if checked % 128 == 0:
                guard(deadline, "literal survivor replay CPU cap")
            if orbit.exhaust(selected, budgets[group]) is None:
                return None
            checked += 1
        counts.append(checked)
    return {"witness": witness, "quartet_counts": counts, "pairs_and_triples": old,
            "unassigned_short_labels": sorted(set(labels).difference(*witness))}


def decide(model, budgets, times, result, deadline):
    labels = sorted(times)
    result["triples"] = model.complete_triples(budgets)
    result["quartets"] = model.complete_quartets(budgets)
    seed_rows = [[] for _ in budgets]
    for kind, group, *chosen in model.extra:
        if kind == "quartet":
            seed_rows[group].append(tuple(chosen))
    result["lifted"] = model.lift(seed_rows)
    print(json.dumps({"split": result["split"], "quartets": result["quartets"],
                      "lifted": result["lifted"]}), flush=True)

    def finish_witness(candidate, attempt):
        if candidate is None:
            return False
        verified = inspect_witness(candidate, labels, times, budgets, deadline)
        if verified is None:
            attempt["witness_check"] = "violates omitted quartet"
            return False
        result.update(status="FEASIBLE_QUARTET_PROJECTION", **verified)
        return True

    def finish_proof(proof):
        if proof is None:
            return False
        verified = inspect_proof(proof, times, labels, budgets, deadline)
        result.update(status="INFEASIBLE_PROJECTION", integer_replay=verified)
        return True

    candidate, numerical = model.propose(budgets, 75)
    attempt = {"method": "full MILP", "numerical_status": numerical}
    result["attempts"].append(attempt)
    if finish_witness(candidate, attempt):
        return
    print(json.dumps({"split": result["split"], **attempt}), flush=True)

    now = time.process_time()
    reduction_deadline = min(now + 420, now + 0.8 * guard(deadline))
    solution = reduced(model, budgets, reduction_deadline)
    attempt = {"method": "reduced weighted proof", **solution}
    proof, candidate = attempt.pop("proof", None), attempt.pop("witness", None)
    result["attempts"].append(attempt)
    if finish_proof(proof) or finish_witness(candidate, attempt):
        return
    print(json.dumps({"split": result["split"], "method": attempt["method"],
                      "reason": attempt.get("reason"), "rounds": len(attempt["history"])}), flush=True)

    left = guard(deadline)
    if left > 12:
        attempt = {"method": "complete root Farkas",
                   **complete_farkas(model, budgets, time.process_time() + min(60, left / 2))}
        proof = attempt.pop("proof", None)
        result["attempts"].append(attempt)
        if finish_proof(proof):
            return
    left = guard(deadline)
    if left > 8:
        candidate, numerical = model.propose(budgets, min(75, left - 8))
        attempt = {"method": "full MILP retry", "numerical_status": numerical}
        result["attempts"].append(attempt)
        if finish_witness(candidate, attempt):
            return
    result["reason"] = "capped solver menu yielded neither a checked membership nor a checked certificate"


def run(index):
    started, wall = time.process_time(), time.monotonic()
    qualification = read("qualification")
    deadline = started + 600 - qualification["quartet_cpu_seconds"] / len(MENU)
    resource.setrlimit(resource.RLIMIT_CPU, (603, 603))
    budgets = MENU[index]
    result = {"split": index, "ceilings": [10, *budgets], "status": "UNKNOWN", "attempts": [],
              "settings": {"milp_threads": 1, "milp_seconds": 75, "ordering": "sorted row keys",
                           "solver_objective": "sum squared relative residue counts",
                           "cpu_seconds": deadline - started}}
    times, result["frame"] = framing()
    with ExitStack() as stack:
        model = QuartetModel(list(times[x] for x in sorted(times)), LENGTHS, load_native(), stack, deadline)
        try:
            decide(model, budgets, times, result, deadline)
            guard(deadline)
        except TimeoutError as error:
            result.update(status="UNKNOWN", reason=str(error))
            result.pop("integer_replay", None)
            result.pop("witness", None)
    result.update(utc=placement.stamp(), cpu_seconds=time.process_time() - started,
                  wall_seconds=time.monotonic() - wall)
    write(f"split_{index}", result)
    print(json.dumps({"split": index, "status": result["status"], "reason": result.get("reason"),
                      "cpu_seconds": result["cpu_seconds"]}), flush=True)


if __name__ == "__main__":
    if sys.argv[1:] == ["qualify"]:
        qualify()
    else:
        run(int(sys.argv[1]))
