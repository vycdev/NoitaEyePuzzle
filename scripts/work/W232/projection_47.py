"""Rebuild and decide the six W232 fixed-hold membership projections."""

from collections import Counter
from contextlib import ExitStack
from copy import deepcopy
from itertools import combinations
import json
from math import comb
from pathlib import Path
import resource
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[3]
RESULTS = ROOT / "results/work/W232"
BULK = ROOT / "generated/work_W232"
sys.path.insert(0, str(ROOT / "scripts/work/W211"))

import projection as prior
from projection import census, five, quartets, LENGTHS, guard, placement
from cliques import ProofSearch
from closeout import invert_csv, local_floors, reject, witness_counts
from followup import QuartetModel, ToyAccess, controls as coupled_controls
from reduce_rows import complete_farkas, controls as reduction_controls, reduced
from replay import QuartetAccess
from triple_retry import propose as boolean_propose

MENU = tuple((first, 37 - first) for first in range(16, 22))
SEED = 23220261204
EXCLUDED = "INFEASIBLE_PROJECTION"
SURVIVOR = "FEASIBLE_QUARTET_PROJECTION"


def read(name):
    return json.loads((RESULTS / f"{name}.json").read_text())


def limited(cap):
    start, wall = time.process_time(), time.monotonic()
    resource.setrlimit(resource.RLIMIT_CPU, (cap, cap))
    return start, wall, start + cap - 8


def finish(name, result, start, wall):
    child = resource.getrusage(resource.RUSAGE_CHILDREN)
    result.update(utc=placement.stamp(), cpu_seconds=time.process_time() - start,
                  child_cpu_seconds=child.ru_utime + child.ru_stime,
                  wall_seconds=time.monotonic() - wall)
    if len(json.dumps(result, separators=(",", ":")).encode()) + 1 >= 1_048_576:
        raise ValueError(f"Oversize receipt: {name}")
    placement.write(RESULTS / f"{name}.json", result)
    print(json.dumps({key: result[key] for key in ("status", "cpu_seconds", "wall_seconds")}), flush=True)


def load_native():
    placement.BULK = BULK
    return placement.load_native()


def compile_libraries():
    for name, source in prior.SOURCE_FILES.items():
        subprocess.run(["c++", "-O3", "-std=c++17", "-dynamiclib", str(source),
                        "-o", str(BULK / f"{name}.dylib")], check=True)


def corrupt_multiplier(proof):
    broken = deepcopy(proof)
    leaf = broken
    while "cut" not in leaf:
        leaf = leaf["children"][0]
    _, key = leaf["cut"]["rows"][0]
    leaf["cut"]["rows"][0] = (-1, key)
    return broken


def competition_toy(native, deadline):
    ticks = [{0, 1}] * 7 + [{2}, {3}, {4}]
    lengths = (5, 5)
    all_labels = tuple(range(len(ticks)))
    memberships = list(combinations(all_labels, 5))
    supplied = ((0, 1, 2, 3, 9), (4, 5, 6, 7, 8))
    expected_supports = ({0, 1, 2, 3, 4}, {0, 1, 2, 3})
    result = []
    for budgets in ((4, 4), (5, 4)):
        audit = ToyAccess(ticks, lengths, budgets)

        def passes(group, members, arity):
            clock = Counter(r for x in members for r in audit.residues[group][x])
            return (max(clock.values()) <= budgets[group] and
                    all(audit.fits(group, subset) for subset in combinations(members, arity)))

        exact = {}
        marginal = [sum(passes(group, members, 4) for members in memberships) for group in range(2)]
        for arity in (3, 4):
            exact[arity] = {
                (left, right) for left in memberships
                if passes(0, left, arity)
                and passes(1, right := tuple(x for x in all_labels if x not in left), arity)
            }
        if not (min(marginal) > 0 and exact[3]) or bool(exact[4]) != (budgets == (5, 4)):
            raise ValueError("Tiny competition fixture disagrees with literal enumeration")
        if budgets == (5, 4):
            for group, members in enumerate(supplied):
                support = {((origin + tick) % lengths[group]) for origin, x in enumerate(members)
                           for tick in ticks[x]}
                if support != expected_supports[group] or len(support) > budgets[group]:
                    raise ValueError("Supplied tiny placement is invalid")
            if supplied not in exact[4]:
                raise ValueError("Exact membership enumeration lost the supplied pair")
        with ExitStack() as stack:
            model = QuartetModel(ticks, lengths, native, stack, deadline)
            triples = model.complete_triples(budgets)
            quartets_count = model.complete_quartets(budgets)
            for group in range(2):
                for subset in combinations(all_labels, 4):
                    redundant = any(s in model.bad_triples[group] for s in combinations(subset, 3))
                    strict = ("quartet", group, *subset) in model.extra
                    if audit.fits(group, subset) == (redundant or strict):
                        raise ValueError("Tiny complete quartet menu differs from exhaustive offsets")
            candidate, solver = boolean_propose(model, budgets, deadline)
            if exact[4] and candidate not in exact[4] or not exact[4] and solver["solver_status"] != "INFEASIBLE":
                raise ValueError("Boolean membership selector disagrees with exhaustive tiny counts")
            outcome = ProofSearch(model, budgets, seconds=min(15, guard(deadline))).solve()
            checks = {}
            if not exact[4]:
                proof = outcome["proof"]
                tally = Counter()
                audit.verify(proof, {}, tally)
                checks.update(proof_rows=dict(tally), corrupt_multiplier_rejected=reject(
                    lambda: audit.verify(corrupt_multiplier(proof), {}, Counter())))
            elif tuple(map(tuple, outcome["witness"])) not in exact[4]:
                raise ValueError("Reduced membership selector lost the tiny positive")
        result.append({"ceilings": budgets, "marginal_counts": marginal,
                       "joint_triple_count": len(exact[3]), "joint_quartet_count": len(exact[4]),
                       "all_memberships": len(memberships), "triples": triples, "quartets": quartets_count,
                       "solver": solver, **checks})
    return {"cases": result, "supplied_memberships": supplied, "origins": list(range(5)),
            "supports": [sorted(x) for x in expected_supports]}


def prepare():
    start, wall, deadline = limited(120)
    compile_libraries()
    native = load_native()
    census.BULK = BULK
    five.SEED = SEED
    result = {"status": "QUALIFIED", "seed": SEED,
              "archived_toy": coupled_controls(native),
              "archived_reduction_toy": reduction_controls(native),
              "competition_toy": competition_toy(native, deadline),
              "physical_controls": five.controls(native, deadline),
              "census_controls": census.controls(census.load(), deadline)}
    original = prior.load("prepare")
    times, frame = quartets.framing()
    inverse, lengths = invert_csv()
    serialized = {str(label): sorted(ticks) for label, ticks in times.items()}
    if (times != inverse or lengths != frame["suffix_lengths"] or
            serialized != original["time_sets"] or
            frame["time_sets_sha256"] != original["frame"]["time_sets_sha256"]):
        raise ValueError("W232 clock differs from the original W211 clock")
    floors = local_floors(inverse, deadline)
    if floors != original["local_floors"]:
        raise ValueError("Replayed length-specific floors differ from W211")
    result.update(frame=frame, time_sets=serialized, local_floors=floors,
                  labels_with_odd_tick=sum(any(t % 2 for t in values) for values in times.values()),
                  prior_prepare_sha256=placement.sha(prior.RESULTS / "prepare.json"))
    guard(deadline)
    finish("prepare", result, start, wall)


def complete_rows(model, budgets, result):
    result["triples"] = model.complete_triples(budgets)
    result["quartets"] = model.complete_quartets(budgets)
    seeds = [[] for _ in budgets]
    for kind, group, *chosen in model.extra:
        if kind == "quartet":
            seeds[group].append(tuple(chosen))
    result["lifted"] = model.lift(seeds)
    print(json.dumps({"split": result["split"], "quartets": result["quartets"],
                      "lifted": result["lifted"]}), flush=True)


def decide(model, budgets, times, result, deadline):
    complete_rows(model, budgets, result)
    labels = sorted(times)

    def accept(attempt, candidate=None, proof=None):
        result["attempts"].append(attempt)
        if proof is not None:
            result.update(status=EXCLUDED, integer_replay=quartets.inspect_proof(
                proof, times, labels, budgets, deadline))
            return True
        if candidate is not None:
            try:
                replay = quartets.inspect_witness(candidate, labels, times, budgets, deadline)
            except ValueError as error:
                attempt["rejected_proposal"] = str(error)
            else:
                if replay is not None:
                    result.update(status=SURVIVOR, **replay)
                    return True
                attempt["rejected_proposal"] = "violates a literal quartet"
        print(json.dumps({"split": result["split"], "method": attempt["method"],
                          "status": attempt.get("status", attempt.get("solver_status"))}), flush=True)
        return False

    reduced_end = min(deadline - 20, time.process_time() + 75)
    solution = reduced(model, budgets, reduced_end)
    candidate, proof = solution.pop("witness", None), solution.pop("proof", None)
    if accept({"method": "reduced weighted proof", **solution}, candidate, proof):
        return
    if guard(deadline) > 20:
        candidate, numerical = model.propose(budgets, min(75, guard(deadline) - 18))
        if accept({"method": "full HiGHS MILP", "status": numerical}, candidate):
            return
    if guard(deadline) > 20:
        candidate, numerics = boolean_propose(model, budgets, deadline - 18)
        if accept({"method": "complete CP-SAT", **numerics}, candidate):
            return
    if guard(deadline) > 8:
        solution = complete_farkas(model, budgets, deadline - 7)
        proof = solution.pop("proof", None)
        if accept({"method": "complete root Farkas", **solution}, proof=proof):
            return
    result["reason"] = "bounded search yielded neither a checked membership nor a checked certificate"


def split(index):
    start, wall, deadline = limited(330)
    budgets = MENU[index]
    prepared = read("prepare")
    if prepared["status"] != "QUALIFIED":
        raise ValueError("Preparation did not qualify the input")
    times = {int(label): set(ticks) for label, ticks in prepared["time_sets"].items()}
    result = {"status": "UNKNOWN", "split": index, "ceilings": [10, *budgets],
              "frame_sha256": prior.times_digest(times), "attempts": []}
    try:
        if index == 5:
            proof = prior.marginal_proof()
            replay = quartets.inspect_proof(proof, times, sorted(times), budgets, deadline)
            result.update(status=EXCLUDED, integer_replay=replay,
                          inherited_marginal=placement.sha(prior.MARGINAL))
        else:
            with ExitStack() as stack:
                model = QuartetModel([times[x] for x in sorted(times)], LENGTHS, load_native(), stack, deadline)
                decide(model, budgets, times, result, deadline)
        guard(deadline)
    except TimeoutError as error:
        result.update(status="UNKNOWN", reason=str(error))
        for key in ("witness", "integer_replay"):
            result.pop(key, None)
    finish(f"split_{index}", result, start, wall)


def audit_split(index):
    start, wall, deadline = limited(65)
    times, lengths = invert_csv()
    frame = prior.times_digest(times)
    budgets = MENU[index]
    result = {"status": "UNKNOWN", "ceilings": [10, *budgets], "frame_sha256": frame}
    path = RESULTS / f"split_{index}.json"
    if not path.is_file():
        result["reason"] = "split worker produced no receipt"
        finish(f"audit_{index}", result, start, wall)
        return
    row = read(f"split_{index}")
    if ((row["split"], row["ceilings"], row["frame_sha256"]) != (index, [10, *budgets], frame)
            or lengths != read("prepare")["frame"]["suffix_lengths"]):
        raise ValueError("Frame or split mismatch in independent replay")
    checker = QuartetAccess(times, sorted(times), budgets, deadline)
    try:
        if row["status"] == EXCLUDED:
            logged = row["integer_replay"]
            proof = logged["proof"]
            if index == 5 and prior.digest(prior.marginal_proof()) != logged["sha256"]:
                raise ValueError("Inherited marginal certificate changed")
            counts = Counter()
            checker.verify(proof, {}, counts)
            if prior.digest(proof) != logged["sha256"] or dict(counts) != logged["rows"]:
                raise ValueError("Exact replay disagrees with the split receipt")
            result.update(status=EXCLUDED, rows=dict(counts), literal_conflicts=dict(checker.checked),
                          corrupt_multiplier_rejected=reject(
                              lambda: checker.verify(corrupt_multiplier(proof), {}, Counter())))
        elif row["status"] == SURVIVOR:
            witness = row["witness"]
            counts = witness_counts(checker, witness, deadline)
            if counts != {key: row[key] for key in counts}:
                raise ValueError("Literal witness counts disagree")
            bad = deepcopy(witness)
            bad[0][0] = bad[0][1]
            result.update(status=SURVIVOR, **counts, witness=witness,
                          duplicate_label_rejected=reject(lambda: checker.witness(bad)))
        else:
            result["reason"] = row["reason"]
        guard(deadline)
    except TimeoutError as error:
        result.update(status="UNKNOWN", reason=str(error))
    finish(f"audit_{index}", result, start, wall)


def census_all():
    start, wall, deadline = limited(100)
    times, _ = invert_csv()
    census.BULK = BULK
    routine = census.load()
    series = [times[x] for x in sorted(times)]
    result = {"status": "UNKNOWN", "counts": [], "frame_sha256": prior.times_digest(times)}
    try:
        for group, length in enumerate(LENGTHS):
            counts = census.scan(routine, series, length, 16, 21, deadline)
            for index, budgets in enumerate(MENU):
                budget = budgets[group]
                redundant, strict, compatible = counts[budget]
                examined = redundant + strict + compatible
                if examined != comb(82, 4):
                    raise ValueError("Independent census omitted quartets")
                path = RESULTS / f"split_{index}.json"
                row = read(f"split_{index}") if path.is_file() else {}
                primary = row.get("quartets")
                if primary is not None and primary["groups"][group] != {
                    "examined": examined, "redundant_by_triple": redundant, "strict": strict,
                }:
                    raise ValueError(f"Independent census differs at length {length}, ceiling {budget}")
                result["counts"].append({"split": index, "length": length, "ceiling": budget,
                                         "examined": examined, "redundant_by_triple": redundant,
                                         "strict": strict, "compatible": compatible,
                                         "matched_primary": primary is not None})
        guard(deadline)
        result["status"] = "COMPLETE"
    except TimeoutError as error:
        result["reason"] = str(error)
    finish("census", result, start, wall)


if __name__ == "__main__":
    command, *args = sys.argv[1:]
    if command == "prepare":
        prepare()
    elif command == "split":
        split(int(args[0]))
    elif command == "audit":
        audit_split(int(args[0]))
    elif command == "census":
        census_all()
    else:
        raise SystemExit(f"Unknown operation: {command}")
