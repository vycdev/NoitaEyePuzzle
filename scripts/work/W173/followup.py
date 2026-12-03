"""Search W157's remaining memberships with independently replayable quartet cuts."""

from collections import Counter
from contextlib import ExitStack
from copy import deepcopy
from functools import lru_cache
from itertools import combinations
import json
import resource
import sys
import time
import warnings

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp

from placement import (BitOrbit, LENGTHS, LiteralOrbit, MENU, OUTPUT, eye_inputs,
                       inspect_membership, load_native, sha, stamp, write)
from replay import QuartetAccess
from blocks import BlockModel
from cliques import ProofSearch

CPU_CAP = 1_200


class QuartetModel(BlockModel):
    def __init__(self, times, lengths, library, stack, deadline):
        super().__init__(times, lengths)
        self.native = [stack.enter_context(BitOrbit(times, length, library)) for length in lengths]
        self.literal = [LiteralOrbit(times, length) for length in lengths]
        self.deadline = deadline
        self.bad_triples = []

    def remaining(self):
        remaining = self.deadline - time.process_time()
        if remaining <= 1:
            raise TimeoutError("combined split CPU cap")
        return remaining

    @lru_cache(maxsize=None)
    def incompatible(self, group, labels, budget):
        if any(triple in self.bad_triples[group] for triple in combinations(labels, 3)):
            return True
        return self.literal[group].exhaust(labels, budget) is None

    def coefficients(self, key, budgets, audit=False):
        kind, group, *labels = key
        if kind in ("quartet", "quartet_block"):
            if audit:
                self.remaining()
                if any(not self.incompatible(group, chosen, budgets[group]) for chosen in combinations(labels, 4)):
                    raise ValueError("Invalid quartet cut in an exact weighted certificate")
            return self.columns(group, labels), 1, 3
        return super().coefficients(key, budgets, audit)

    def complete_triples(self, budgets):
        examined = 0
        for group, (native, budget) in enumerate(zip(self.native, budgets)):
            rejected = set()
            for triple in combinations(range(self.n), 3):
                examined += 1
                if examined % 2048 == 0:
                    self.remaining()
                if native.triple_min(triple) > budget:
                    rejected.add(triple)
                    if (max(native.sizes[x] for x in triple) <= budget and
                            all(native.pair_min(pair) <= budget for pair in combinations(triple, 2))):
                        self.extra.add(("triple", group, *triple))
            self.bad_triples.append(rejected)
        return {"examined": examined, "incompatible": [len(x) for x in self.bad_triples],
                "strict_rows": len(self.extra)}

    def complete_quartets(self, budgets):
        stats = []
        before = len(self.extra)
        for group, (native, budget, forbidden) in enumerate(zip(self.native, budgets, self.bad_triples)):
            examined = pruned = strict = 0
            for a, b, c, d in combinations(range(self.n), 4):
                examined += 1
                if examined % 2048 == 0:
                    self.remaining()
                if ((a, b, c) in forbidden or (a, b, d) in forbidden or
                        (a, c, d) in forbidden or (b, c, d) in forbidden):
                    pruned += 1
                    continue
                if native.fits((a, b, c, d), budget) is None:
                    self.extra.add(("quartet", group, a, b, c, d))
                    strict += 1
            stats.append({"examined": examined, "redundant_by_triple": pruned, "strict": strict})
        return {"groups": stats, "new_rows": len(self.extra) - before}

    def lift(self, seed_rows):
        stats = []
        for group, native in enumerate(self.native):
            order = sorted(range(self.n), key=lambda x: (-native.sizes[x], x))
            seeds = sorted(seed_rows[group], key=lambda chosen: (-sum(native.sizes[x] for x in chosen), chosen))

            def is_blocked(chosen):
                return (any(triple in self.bad_triples[group] for triple in combinations(chosen, 3)) or
                        ("quartet", group, *chosen) in self.extra)

            blocks = set()
            for seed in seeds[:96]:
                self.remaining()
                block = list(seed)
                for x in order:
                    if x not in block and all(is_blocked(tuple(sorted((*triple, x))))
                                              for triple in combinations(block, 3)):
                        block.append(x)
                if len(block) >= 5:
                    blocks.add(tuple(sorted(block)))
            self.extra.update(("quartet_block", group, *block) for block in blocks)
            stats.append({"seeds": min(96, len(seeds)), "blocks": len(blocks),
                          "sizes": dict(Counter(map(len, blocks)))})
        return stats

    def propose(self, budgets, limit):
        keys = self.initial_rows(budgets)
        matrix, bounds = self.matrix(keys, budgets)
        objective = np.asarray([(size / length) ** 2 for length, native in zip(self.lengths, self.native)
                                for size in native.sizes])
        with warnings.catch_warnings():
            warnings.filterwarnings("ignore", message="Unrecognized options detected")
            result = milp(objective, integrality=np.ones(2 * self.n), bounds=Bounds(0, 1),
                          constraints=LinearConstraint(matrix, -np.inf, bounds),
                          options={"time_limit": min(limit, self.remaining()), "threads": 1})
        if result.x is None:
            return None, int(result.status)
        rounded = np.rint(result.x).astype(np.int64)
        if max(abs(rounded - result.x)) > 1e-5 or not np.all(matrix @ rounded <= bounds):
            raise ValueError("Membership proposal failed exact row checks")
        candidate = tuple(tuple(map(int, group)) for group in self.read_candidate(rounded))
        self.verify(candidate, budgets)
        return candidate, int(result.status)

    def separate(self, candidate, budgets):
        counts = []
        cuts = set()
        for group, (labels, budget, native) in enumerate(zip(candidate, budgets, self.native)):
            examined = violations = 0
            for chosen in combinations(labels, 4):
                examined += 1
                if examined % 1024 == 0:
                    self.remaining()
                if native.fits(chosen, budget) is not None:
                    continue
                if not self.incompatible(group, chosen, budget):
                    raise ValueError("Proposed alternate quartet conflict failed literal replay")
                key = ("quartet", group, *chosen)
                if key in self.extra:
                    raise ValueError("Candidate violates an already present quartet cut")
                cuts.add(key)
                violations += 1
            counts.append({"quartets": examined, "violations": violations})
        return cuts, counts

    def positive(self, candidate, budgets):
        self.verify(candidate, budgets)
        rows = [inspect_membership(native, literal, labels, budget, self.deadline)
                for native, literal, labels, budget in zip(self.native, self.literal, candidate, budgets)]
        if any(row["conflicts"] for row in rows):
            raise ValueError("Positive projection contains failed quartets")
        return [row["quartets"] for row in rows], [row["placement_sha256"] for row in rows]


def direct_toy(times, lengths, budgets):
    left, right = [LiteralOrbit(times, length) for length in lengths]
    all_labels = set(range(len(times)))
    survivors = []
    for first in combinations(range(len(times)), lengths[0]):
        second = tuple(sorted(all_labels - set(first)))
        if all(max(Counter(r for label in group for r in orbit.residues[label]).values()) <= cap
               and all(orbit.exhaust(part, cap) is not None for part in combinations(group, 4))
               for orbit, group, cap in zip((left, right), (first, second), budgets)):
            survivors.append((first, second))
    return survivors


class ToyAccess(QuartetAccess):
    def __init__(self, series, lengths, budgets):
        self.labels = list(range(len(series)))
        self.n = len(series)
        self.budgets = budgets
        self.deadline = float("inf")
        self.checked = Counter()
        self.literal = [LiteralOrbit(series, length) for length in lengths]
        self.residues = [orbit.residues for orbit in self.literal]
        self.placed = [orbit.placed for orbit in self.literal]
        self.lengths = lengths

    def row(self, key, fixes):
        kind, group, *chosen = key
        if kind == "size":
            sign, = chosen
            if sign not in (-1, 1):
                raise ValueError("Invalid toy size row")
            return {x: sign for x in self.columns(group, range(self.n))}, sign * self.lengths[group]
        return super().row(key, fixes)

    @lru_cache(maxsize=None)
    def fits(self, group, labels):
        from itertools import permutations

        return any(self.literal[group].measure(labels, (0, *tail)) <= self.budgets[group]
                   for tail in permutations(range(1, self.lengths[group]), len(labels) - 1))


def controls(library):
    times = [{0, 1}] * 4 + [{2}] + [set(range(5))] * 4
    lengths = (4, 5)
    summary = []
    for budgets, expected in (((4, 4), False), ((4, 5), True)):
        truth = direct_toy(times, lengths, budgets)
        if bool(truth) != expected:
            raise ValueError("Exact tiny membership outcome contradicts fixture")
        with ExitStack() as stack:
            model = QuartetModel(times, lengths, library, stack, time.process_time() + 30)
            model.complete_triples(budgets)
            before, _ = model.propose(budgets, 5)
            if before is None:
                raise ValueError("Tiny fixture misses pre-quartet projection")
            full = model.complete_quartets(budgets)
            proposed, _ = model.propose(budgets, 5)
            if bool(proposed) != expected or (proposed and proposed not in truth):
                raise ValueError("Candidate enumeration disagrees with literal tiny memberships")
            for group, native in enumerate(model.native):
                for chosen in combinations(range(model.n), 4):
                    with_sublists = any(triple in model.bad_triples[group] for triple in combinations(chosen, 3))
                    exact = model.literal[group].exhaust(chosen, budgets[group]) is None
                    if exact != (with_sublists or ("quartet", group, *chosen) in model.extra):
                        raise ValueError("Complete quartet cuts disagree with the tiny oracle")
            row = ProofSearch(model, budgets, seconds=10).solve()
            proof = row.get("proof")
            if expected:
                model.positive(proposed, budgets)
                if proof is not None:
                    raise ValueError("Exact solver rejected a tiny surviving projection")
            else:
                if row["status"] != "INFEASIBLE_PROJECTION" or proof is None:
                    raise ValueError("Tiny full cut model requires an exact replayable proof")
                audit = ToyAccess(times, lengths, budgets)
                counts = Counter()
                audit.verify(proof, {}, counts)
                broken = deepcopy(proof)
                leaf = broken
                while "cut" not in leaf:
                    leaf = leaf["children"][0]
                _, key = leaf["cut"]["rows"][0]
                leaf["cut"]["rows"][0] = (-1, key)
                try:
                    audit.verify(broken, {}, Counter())
                except ValueError:
                    pass
                else:
                    raise ValueError("Independent proof checker accepted a corrupted multiplier")
            summary.append({"budget": budgets, "literal_survivors": len(truth), "complete": full,
                            "proof_status": row["status"]})
    return summary


def status(index, model, budgets, labels, current):
    current["rows"] = len(model.extra)
    print(json.dumps({"split": index, "ceilings": budgets, **current}), flush=True)


def run_split(index, model, budgets, labels, seeds, result):
    def physical_labels(candidate):
        return [[labels[x] for x in group] for group in candidate]

    def record_witness(candidate):
        checked, hashes = model.positive(candidate, budgets)
        result.update(status="FEASIBLE_QUARTET_PROJECTION", witness=physical_labels(candidate),
                      checked_quartets=checked, placement_sha256=hashes)

    result["triples"] = model.complete_triples(budgets)
    for group, selected in enumerate(seeds):
        model.extra.update(("quartet", group, *chosen) for chosen in selected)
    result["primary_cuts"] = [len(selected) for selected in seeds]
    model.remaining()
    for _ in range(3):
        candidate, solver_status = model.propose(budgets, 25)
        row = {"method": "lazy MILP", "numerical_status": solver_status}
        result["attempts"].append(row)
        if candidate is None:
            status(index, model, budgets, labels, row)
            break
        row["candidate"] = physical_labels(candidate)
        cuts, row["scan"] = model.separate(candidate, budgets)
        row["new_cuts"] = len(cuts)
        model.extra.update(cuts)
        status(index, model, budgets, labels, row)
        if not cuts:
            record_witness(candidate)
            return

    result["complete"] = model.complete_quartets(budgets)
    result["lifted"] = model.lift(seeds)
    status(index, model, budgets, labels, {"complete": result["complete"], "lifted": result["lifted"]})
    response = ProofSearch(model, budgets, seconds=model.remaining()).solve()
    proof = response.pop("proof", None)
    groups = response.pop("witness", None)
    result["attempts"].append({"method": "weighted certificate", **response})
    status(index, model, budgets, labels, {"method": "weighted certificate", **response})
    if proof is not None:
        counts = Counter()
        ticks = dict(zip(labels, model.times))
        access = QuartetAccess(ticks, labels, budgets, model.deadline)
        access.verify(proof, {}, counts)
        model.remaining()
        result.update(status="INFEASIBLE_PROJECTION", proof=proof, replay=dict(counts),
                      replay_quartets=dict(access.checked))
        return
    if groups is not None:
        record_witness(tuple(tuple(group) for group in groups))
        return
    proposed, solver_status = model.propose(budgets, 60)
    result["attempts"].append({"method": "complete MILP", "numerical_status": solver_status,
                               "candidate": physical_labels(proposed) if proposed else None})
    if proposed is not None:
        record_witness(proposed)
    else:
        result["reason"] = "no verified proof or surviving projection in the capped search"


def main():
    started, wall = time.process_time(), time.monotonic()
    resource.setrlimit(resource.RLIMIT_CPU, (CPU_CAP + 5, CPU_CAP + 5))
    index = int(sys.argv[1])
    budgets = MENU[index]
    library = load_native()
    tiny = controls(library)
    print("alternate tiny controls passed", json.dumps(tiny), flush=True)
    _, times, _ = eye_inputs()
    labels = sorted(times)
    receipt = OUTPUT / "primary.json"
    primary = json.loads(receipt.read_text())["rows"][index]
    if tuple(primary["budgets"]) != (10, *budgets) or not primary["blocked"]:
        raise ValueError("Unverified primary conflict menu")
    index_by_label = {label: i for i, label in enumerate(labels)}
    seeds = [[tuple(index_by_label[x] for x in chosen) for chosen in row["conflicts"]]
             for row in primary["groups"]]
    result = {"budgets": budgets, "status": "UNKNOWN", "attempts": [], "controls": tiny,
              "primary_sha256": sha(receipt), "source_sha256": sha(__file__)}
    with ExitStack() as stack:
        model = QuartetModel([times[x] for x in labels], LENGTHS, library, stack, started + CPU_CAP)
        try:
            run_split(index, model, budgets, labels, seeds, result)
        except TimeoutError as error:
            result.update(status="UNKNOWN", reason=str(error))
    result.update(utc=stamp(), cpu_seconds=time.process_time() - started, wall_seconds=time.monotonic() - wall)
    write(OUTPUT / f"alternate_{index}.json", result)
    print("final split", index, result["status"], result["cpu_seconds"], flush=True)


if __name__ == "__main__":
    main()
