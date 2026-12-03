"""Keep four-label constraints on one long cycle at a time."""

from collections import Counter
from contextlib import ExitStack
from itertools import combinations, permutations
import json
import resource
import sys
import time

from followup import QuartetModel, ToyAccess
from placement import (LENGTHS, LiteralOrbit, MENU, OUTPUT, eye_inputs, inspect_membership,
                       load_native, sha, stamp, write)
from reduce_rows import reduced
from replay import QuartetAccess

CPU_CAP = 320
ARM_CAP = 120
NEW_KINDS = {"quartet", "quartet_block"}


def one_side(rows, retained):
    return {row for row in rows if row[0] not in NEW_KINDS or row[1] == retained}


def proof_uses_only(node, retained):
    if "cut" in node:
        return all(key[0] not in NEW_KINDS or key[1] == retained for _, key in node["cut"]["rows"])
    return all(proof_uses_only(child, retained) for child in node["children"])


def tiny_truth(ticks, lengths, budgets, retained):
    orbits = [LiteralOrbit(ticks, length) for length in lengths]
    all_labels = set(range(len(ticks)))
    survivors = []
    for first in combinations(range(len(ticks)), lengths[0]):
        groups = (first, tuple(sorted(all_labels - set(first))))
        for group, (labels, orbit, budget) in enumerate(zip(groups, orbits, budgets)):
            if max(Counter(r for label in labels for r in orbit.residues[label]).values()) > budget:
                break
            if group == retained and not all(orbit.exhaust(part, budget) is not None
                                             for part in combinations(labels, 4)):
                break
            if not all(any(orbit.measure(part, (0, *tail)) <= budget
                           for tail in permutations(range(1, orbit.length), 2))
                       for part in combinations(labels, 3)):
                break
        else:
            survivors.append(groups)
    return survivors


def qualify(library):
    ticks = [{0, 1}] * 4 + [{2}] + [set(range(5))] * 4
    lengths, budgets = (4, 5), (4, 4)
    results = []
    with ExitStack() as stack:
        deadline = time.process_time() + 30
        model = QuartetModel(ticks, lengths, library, stack, deadline)
        model.complete_triples(budgets)
        model.complete_quartets(budgets)
        complete = model.extra
        for retained in range(2):
            truth = tiny_truth(ticks, lengths, budgets, retained)
            if bool(truth) != (retained == 0):
                raise ValueError("Ablation toy truth has the wrong scope")
            model.extra = one_side(complete, retained)
            row = reduced(model, budgets, deadline)
            if truth:
                seen = row.get("witness")
                if seen is None or tuple(tuple(group) for group in seen) not in truth:
                    raise ValueError("One-sided search missed the exact positive toy")
            else:
                proof = row.get("proof")
                if proof is None or not proof_uses_only(proof, retained):
                    raise ValueError("One-sided search missed the exact negative toy")
                ToyAccess(ticks, lengths, budgets).verify(proof, {}, Counter())
            results.append({"retained_length": lengths[retained], "survivors": len(truth), "status": row["status"]})
    return results


def try_arm(model, ticks, labels, budgets, retained, deadline):
    result = {"retained_length": LENGTHS[retained], "status": "UNKNOWN"}
    solution = reduced(model, budgets, deadline)
    proof = solution.pop("proof", None)
    candidate = solution.pop("witness", None)
    result["search"] = solution
    if proof is not None:
        if not proof_uses_only(proof, retained):
            raise ValueError("A one-sided proof used an omitted quartet row")
        counts = Counter()
        audit = QuartetAccess(ticks, labels, budgets, deadline)
        audit.verify(proof, {}, counts)
        result.update(status="INFEASIBLE_PROJECTION", proof=proof, replay=dict(counts),
                      replay_quartets=dict(audit.checked))
    elif candidate is not None:
        grouped = [tuple(group) for group in candidate]
        model.verify(grouped, budgets)
        retained_scan = inspect_membership(model.native[retained], model.literal[retained], grouped[retained],
                                           budgets[retained], deadline)
        if retained_scan["conflicts"]:
            result.update(reason="candidate violates a retained-cycle quartet absent from the reduced LP",
                          retained_violations=len(retained_scan["conflicts"]))
        else:
            omitted = 1 - retained
            omitted_scan = inspect_membership(model.native[omitted], model.literal[omitted], grouped[omitted],
                                              budgets[omitted], deadline)
            result.update(status="FEASIBLE_ONE_CYCLE_PROJECTION",
                          witness=[[labels[x] for x in group] for group in grouped],
                          retained_quartets=retained_scan["quartets"], omitted_quartets=omitted_scan["quartets"],
                          omitted_conflicts=len(omitted_scan["conflicts"]))
    if time.process_time() >= deadline:
        return {"retained_length": LENGTHS[retained], "status": "UNKNOWN", "reason": "arm CPU cap"}
    return result


def main():
    resource.setrlimit(resource.RLIMIT_CPU, (CPU_CAP + 5, CPU_CAP + 5))
    started, wall = time.process_time(), time.monotonic()
    split = int(sys.argv[1])
    budgets = MENU[split]
    library = load_native()
    tiny = qualify(library)
    _, ticks, _ = eye_inputs()
    labels = sorted(ticks)
    receipt = OUTPUT / "primary.json"
    previous = json.loads(receipt.read_text())["rows"][split]
    seeds = [[tuple(labels.index(label) for label in chosen) for chosen in row["conflicts"]]
             for row in previous["groups"]]
    deadline = started + CPU_CAP
    with ExitStack() as stack:
        model = QuartetModel([ticks[label] for label in labels], LENGTHS, library, stack, deadline)
        triples = model.complete_triples(budgets)
        complete = model.complete_quartets(budgets)
        lifts = model.lift(seeds)
        pool = model.extra
        arms = []
        for group in range(2):
            arm_start = time.process_time()
            arm_deadline = min(deadline, arm_start + ARM_CAP)
            model.extra = one_side(pool, group)
            try:
                row = try_arm(model, ticks, labels, budgets, group, arm_deadline)
            except TimeoutError as error:
                row = {"retained_length": LENGTHS[group], "status": "UNKNOWN", "reason": str(error)}
            row["cpu_seconds"] = time.process_time() - arm_start
            arms.append(row)
            print("one-side arm", split, LENGTHS[group], row["status"], row["cpu_seconds"], flush=True)
    result = {"utc": stamp(), "budgets": budgets, "arms": arms, "controls": tiny,
              "triples": triples, "complete": complete, "lifts": lifts, "source_sha256": sha(__file__),
              "cpu_seconds": time.process_time() - started, "wall_seconds": time.monotonic() - wall}
    write(OUTPUT / f"one_side_{split}.json", result)


if __name__ == "__main__":
    main()
