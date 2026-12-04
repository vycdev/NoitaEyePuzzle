"""Replay marginal witnesses and isolate which quartet rows matter at 47."""

from collections import Counter
from contextlib import ExitStack
from itertools import islice
from math import ceil
import sys
import time

from projection_47 import (EXCLUDED, LENGTHS, MENU, complete_rows, finish, guard,
                           invert_csv, limited, load_native, placement, prior, quartets, read)
from branch_projection import BranchProjection, store_proof
from compare import marginal_witnesses
from fixed_complement import qualify as qualify_complement, replay as replay_complement, select_other
from followup import QuartetModel, ToyAccess
from occupancy import check_arithmetic, reduce_root
from one_cycle import attempt, inspect_membership
from one_side import one_side, proof_uses_only, qualify, tiny_truth
from replay import QuartetAccess


def marginals():
    start, wall, deadline = limited(60)
    times, _ = invert_csv()
    checked = marginal_witnesses(times, deadline)
    finish("marginals", {"status": "COMPLETE", "marginals": checked,
                         "frame_sha256": prior.times_digest(times)}, start, wall)


def compare(index):
    baseline = read(f"split_{index}")
    audit = read(f"audit_{index}")
    runs = [baseline, audit]
    if index == 4:
        baseline, audit = read("branch_4"), read("audit_branch_4")
        runs.extend((baseline, audit))
    spent = sum(row["cpu_seconds"] + row["child_cpu_seconds"] for row in runs)
    start, wall, deadline = limited(min(247, 400 - ceil(spent)))
    if audit["status"] != EXCLUDED or index == 5:
        raise ValueError("The ablation is restricted to freshly certified W232 exclusions")
    archived = prior.load("comparison")
    budgets = MENU[index]
    triple = next((row for row in archived["triple_comparisons"]
                   if row["status"] == "FEASIBLE_TRIPLE_PROJECTION" and
                   all(old <= new for old, new in zip(row["ceilings"][1:], budgets, strict=True))), None)
    times, _ = invert_csv()
    if not prior.times_digest(times) == audit["frame_sha256"] == read("marginals")["frame_sha256"]:
        raise ValueError("Ablation does not have the same normalized frame")
    labels = sorted(times)
    native = load_native()
    result = {"status": "PARTIAL", "split": index, "ceilings": [10, *budgets], "arms": [],
              "marginals": "BOTH_COMPATIBLE", "tiny_controls": qualify(native)}
    if triple is not None:
        count = QuartetAccess(times, labels, budgets).witness(triple["witness"])
        if count != triple["pairs_and_triples"]:
            raise ValueError("Historical triple witness check count changed")
        result.update(triples_only={"status": "COMPATIBLE", "source_ceilings": triple["ceilings"],
                                    "pairs_and_triples": count, "witness": triple["witness"]})
    else:
        result["triples_only"] = {"status": "UNKNOWN"}
    try:
        proof = baseline["integer_replay"]["proof"]
        if "cut" in proof:
            result["occupancy_control"] = check_arithmetic()
            result["weighted_occupancy"] = reduce_root(
                proof, QuartetAccess(times, labels, budgets, deadline), deadline)
        with ExitStack() as stack:
            model = QuartetModel([times[x] for x in labels], LENGTHS, native, stack, deadline)
            if index == 4:
                # Check the less demanding archived witness before spending the split's remaining CPU.
                archived_arm, = (row for row in prior.load("one_cycle_3")["arms"]
                                 if row["retained_length"] == 37)
                if archived_arm["status"] != "FEASIBLE_ONE_CYCLE_PROJECTION":
                    raise ValueError("Archived retained-37 witness is missing")
                candidate = [[labels.index(label) for label in group] for group in archived_arm["witness"]]
                replay = inspect_membership(candidate, model, budgets, times, labels, 1, deadline)
                if replay is None:
                    raise ValueError("Increasing one ceiling lost the monotone one-sided witness")
                result["arms"].append({"retained_length": 37, "status": "FEASIBLE_ONE_CYCLE_PROJECTION",
                                       "source_ceilings": [10, 19, 17], **replay})
            complete_rows(model, budgets, {"split": index})
            full = model.extra
            for retained, length in enumerate(LENGTHS):
                if index == 4 and length == 37:
                    continue
                begun = time.process_time()
                arm_deadline = min(deadline, begun + 105)
                arm = {"retained_length": length, "status": "UNKNOWN", "attempts": []}
                try:
                    if proof_uses_only(proof, retained):
                        replay = quartets.inspect_proof(proof, times, labels, budgets, arm_deadline)
                        arm.update(status=EXCLUDED, same_cell_proof_sha256=replay["sha256"],
                                   proof_rows=replay["rows"])
                    else:
                        model.extra = one_side(full, retained)
                        attempt(model, times, labels, budgets, retained, arm_deadline, arm)
                except TimeoutError as error:
                    arm.update(status="UNKNOWN", reason=str(error))
                arm["cpu_seconds"] = time.process_time() - begun
                result["arms"].append(arm)
                print(f"Split {index}, retained {length}: {arm['status']}", flush=True)
        if all(arm["status"] != "UNKNOWN" for arm in result["arms"]):
            result["status"] = "COMPLETE"
    except TimeoutError as error:
        result["reason"] = str(error)
    result["triple_receipt_sha256"] = placement.sha(prior.RESULTS / "comparison.json")
    finish(f"comparison_{index}", result, start, wall)


def complement(index):
    source = read(f"comparison_{index}")
    prior_runs = (source, read(f"split_{index}"), read(f"audit_{index}"))
    spent = sum(row["cpu_seconds"] + row["child_cpu_seconds"] for row in prior_runs)
    start, wall, deadline = limited(min(100, 400 - ceil(spent)))
    budgets = MENU[index]
    arm, = (row for row in source["arms"] if row["status"] == "UNKNOWN")
    retained = LENGTHS.index(arm["retained_length"])
    omitted = 1 - retained
    result = {"status": "UNKNOWN", "split": index, "ceilings": [10, *budgets],
              "retained_length": LENGTHS[retained], "attempts": []}
    native = load_native()
    result["controls"] = qualify_complement(native, deadline)
    times, _ = invert_csv()
    if prior.times_digest(times) != read(f"audit_{index}")["frame_sha256"]:
        raise ValueError("Fixed complement uses the wrong frame")
    labels = sorted(times)
    archived = read("marginals")["marginals"][retained]
    candidates = {tuple(archived["witness"]): "W192 marginal"}
    for cell in range(1, 5):
        if MENU[cell][retained] > budgets[retained]:
            continue
        comparison = read(f"comparison_{cell}")
        for row in comparison["arms"]:
            if row["retained_length"] == LENGTHS[retained] and row["status"] == "FEASIBLE_ONE_CYCLE_PROJECTION":
                candidates.setdefault(tuple(row["witness"][retained]), f"W232 split {cell}")
    try:
        for members, name in islice(candidates.items(), 3):
            guard(deadline)
            pool = sorted(set(labels).difference(members))
            other, statistics = select_other(pool, [times[x] for x in pool], LENGTHS[omitted],
                                             budgets[omitted], native, deadline)
            result["attempts"].append({"source": name, **statistics})
            if other is None:
                continue
            witness = [list(members), other] if retained == 0 else [other, list(members)]
            proof = replay_complement(witness, times, labels, budgets, retained, deadline)
            result.update(status="FEASIBLE_ONE_CYCLE_PROJECTION", witness=witness, **proof)
            break
    except TimeoutError as error:
        result["reason"] = str(error)
    finish(f"complement_{index}", result, start, wall)


def branch_controls(native, deadline):
    ticks = [{0, 1}] * 4 + [{2}] + [set(range(5))] * 4
    lengths = (4, 5)
    budgets = (4, 4)
    outcomes = []
    with ExitStack() as stack:
        model = QuartetModel(ticks, lengths, native, stack, deadline)
        model.complete_triples(budgets)
        model.complete_quartets(budgets)
        full = model.extra
        for retained in range(2):
            expected = tiny_truth(ticks, lengths, budgets, retained)
            model.extra = one_side(full, retained)
            engine = BranchProjection(model, budgets, deadline)
            candidate, proof = engine.solve_node({})
            if expected:
                if candidate is None or tuple(map(tuple, candidate)) not in expected:
                    raise ValueError("One-sided branch solver missed a tiny witness")
            elif proof is not None and proof_uses_only(proof, retained):
                ToyAccess(ticks, lengths, budgets).verify(proof, {}, Counter())
            else:
                raise ValueError("One-sided branch solver missed a tiny contradiction")
            outcomes.append({"retained_length": lengths[retained], "survivors": len(expected), **engine.stats})
    return outcomes


def branch_arm(index):
    source = read(f"comparison_{index}")
    earlier = read(f"complement_{index}")
    runs = (source, earlier, read(f"split_{index}"), read(f"audit_{index}"))
    spent = sum(row["cpu_seconds"] + row["child_cpu_seconds"] for row in runs)
    start, wall, deadline = limited(min(155, 400 - ceil(spent)))
    budgets = MENU[index]
    if earlier["status"] != "UNKNOWN":
        raise ValueError("Retry applies only to undecided attribution arms")
    retained = LENGTHS.index(earlier["retained_length"])
    result = {"status": "UNKNOWN", "split": index, "ceilings": [10, *budgets],
              "retained_length": LENGTHS[retained]}
    times, _ = invert_csv()
    if prior.times_digest(times) != read(f"audit_{index}")["frame_sha256"]:
        raise ValueError("Branch attribution uses the wrong frame")
    labels = sorted(times)
    native = load_native()
    engine = None
    try:
        result["controls"] = branch_controls(native, deadline)
        with ExitStack() as stack:
            model = QuartetModel([times[x] for x in labels], LENGTHS, native, stack, deadline)
            complete_rows(model, budgets, {"split": index})
            model.extra = one_side(model.extra, retained)
            engine = BranchProjection(model, budgets, deadline - 25)
            candidate, proof = engine.solve_node({})
            if proof is not None:
                if not proof_uses_only(proof, retained):
                    raise ValueError("One-sided branch certificate uses omitted quartet rows")
                exact = quartets.inspect_proof(proof, times, labels, budgets, deadline)
                store_proof(exact, f"attribution_{index}")
                result.update(status=EXCLUDED, integer_replay=exact)
            else:
                replay = inspect_membership(candidate, model, budgets, times, labels, retained, deadline)
                if replay is None:
                    raise ValueError("One-sided integral candidate failed retained quartets")
                result.update(status="FEASIBLE_ONE_CYCLE_PROJECTION", **replay)
    except TimeoutError as error:
        result["reason"] = str(error)
    if engine is not None:
        result["search"] = dict(engine.stats)
    finish(f"attribution_{index}", result, start, wall)


if __name__ == "__main__":
    if sys.argv[1] == "marginals":
        marginals()
    elif sys.argv[1] == "complement":
        complement(int(sys.argv[2]))
    elif sys.argv[1] == "branch":
        branch_arm(int(sys.argv[2]))
    else:
        compare(int(sys.argv[1]))
