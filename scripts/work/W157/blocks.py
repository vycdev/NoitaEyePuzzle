"""Capacity-two blocks for the two remaining total-41 ceilings."""

import hashlib
from itertools import combinations
import json
from pathlib import Path
import resource
import time

from cliques import Model, ProofSearch
from coupled import EYE_LENGTHS
import screen

CPU_CAP = 390
CELL_CPU = 170
BASE_POOL = 32
SEEDS = 96
ADDITIONAL_ROUNDS = 4
EYE_MENU = ((15, 16), (16, 15))


class BlockModel(Model):
    def __init__(self, times, lengths):
        super().__init__(times, lengths)
        self.extra = set()

    def initial_rows(self, budgets):
        return super().initial_rows(budgets) + sorted(self.extra)

    def coefficients(self, key, budgets, audit=False):
        if key[0] == "block":
            _, group, *labels = key
            if len(set(labels)) < 4:
                raise ValueError("A lifted block needs at least four distinct labels")
            if audit:
                literal = self.orbits[group][1]
                for triple in combinations(labels, 3):
                    if any(literal.pair_min[pair] > budgets[group] for pair in combinations(triple, 2)):
                        continue
                    if literal.triple_fits(triple, budgets[group]):
                        raise ValueError("Block contains a feasible triple")
            return self.columns(group, labels), 1, 2
        return super().coefficients(key, budgets, audit)

    def seed_blocks(self, budgets):
        self.extra.clear()
        counts = []
        for group, ((orbit, _), ceiling) in enumerate(zip(self.orbits, budgets)):
            labels = sorted((x for x in range(self.n) if orbit.sizes[x] <= ceiling),
                            key=lambda x: (-orbit.sizes[x], x))
            pool = labels[:BASE_POOL]

            def forbidden(items):
                triple = tuple(sorted(items))
                if any(orbit.pair_min[pair] > ceiling for pair in combinations(triple, 2)):
                    return True
                return orbit.triple_min(triple) > ceiling

            triples = []
            for items in combinations(pool, 3):
                triple = tuple(sorted(items))
                if any(orbit.pair_min[pair] > ceiling for pair in combinations(triple, 2)):
                    continue
                if orbit.triple_min(triple) > ceiling:
                    triples.append(triple)
            self.extra.update(("triple", group, *triple) for triple in triples)

            lifted = set()
            for seed in triples[:SEEDS]:
                block = list(seed)
                for other in labels:
                    if other not in block and all(forbidden((*pair, other)) for pair in combinations(block, 2)):
                        block.append(other)
                if len(block) >= 4:
                    lifted.add(tuple(sorted(block)))
            self.extra.update(("block", group, *block) for block in lifted)
            counts.append({"pool": len(pool), "triples": len(triples), "blocks": len(lifted),
                           "largest_block": max(map(len, lifted), default=0)})
        return counts

    def rejected_triples(self, groups, budgets):
        cuts = set()
        for group, (labels, ceiling, (orbit, literal)) in enumerate(zip(groups, budgets, self.orbits)):
            for triple in combinations(sorted(labels), 3):
                if orbit.triple_min(triple) > ceiling:
                    if literal.triple_fits(triple, ceiling):
                        raise ValueError("Joint candidate cut has no literal replay")
                    cuts.add(("triple", group, *triple))
        return cuts

    def solve_cell(self, budgets, seconds=CELL_CPU):
        start = time.process_time()
        counts = self.seed_blocks(budgets)
        rows = []
        status, reason = "UNKNOWN", "candidate_round_cap"
        witness, proof = None, None
        for index in range(1 + ADDITIONAL_ROUNDS):
            remaining = seconds - (time.process_time() - start)
            if remaining <= 1:
                reason = "CPU"
                break
            result = ProofSearch(self, budgets, seconds=remaining).solve()
            row = {key: value for key, value in result.items() if key not in ("proof", "witness")}
            rows.append(row)
            if result["status"] == "INFEASIBLE_PROJECTION":
                status, reason, proof = result["status"], "checked_integer_certificate", result.get("proof")
                break
            if result["status"] == "UNKNOWN":
                reason = result["reason"]
                break
            groups = result["witness"]
            cuts = self.rejected_triples(groups, budgets)
            row["candidate_triple_violations"] = len(cuts)
            if not cuts:
                self.verify(groups, budgets)
                status, reason, witness = "FEASIBLE_PROJECTION", "independent_witness", groups
                break
            if self.extra & cuts:
                raise ValueError("Candidate violated a projected cut already included")
            if index < ADDITIONAL_ROUNDS:
                self.extra.update(cuts)
        elapsed = time.process_time() - start
        if status != "UNKNOWN" and elapsed > seconds:
            status, reason, witness, proof = "UNKNOWN", "CPU", None, None
        return {"budgets": budgets, "status": status, "reason": reason, "seed_rows": counts,
                "rounds": rows, "witness": witness, "proof": proof, "cpu_seconds": elapsed}


def controls():
    strict = BlockModel([{0, 1}] * 9, (6, 3))
    orbit, literal = strict.orbits[0]
    block = (0, 1, 2, 3)
    if any(orbit.pair_min[pair] != 3 for pair in combinations(block, 2)):
        raise ValueError("Strict capacity-two witness unexpectedly lost a pair")
    if any(literal.triple_fits(triple, 3) for triple in combinations(block, 3)):
        raise ValueError("Strict capacity-two witness has a valid triple")
    if strict.coefficients(("block", 0, *block), (3, 3), audit=True) != (block, 1, 2):
        raise ValueError("Strict block row changed its capacity")

    small = BlockModel([{0, 1}] * 8, (3, 4))
    rows = []
    for budgets, expected in (((3, 3), "INFEASIBLE_PROJECTION"), ((3, 4), "FEASIBLE_PROJECTION")):
        row = small.solve_cell(budgets, seconds=8)
        if row["status"] != expected:
            raise ValueError(("Lifted block tiny control disagrees", row))
        rows.append(row)
    return rows


def main():
    resource.setrlimit(resource.RLIMIT_CPU, (CPU_CAP, CPU_CAP))
    started, wall = time.process_time(), time.monotonic()
    screen.write("blocks_started", {"utc": screen.stamp(), "process_cpu_cap_seconds": CPU_CAP,
                                    "cell_cpu_cap_seconds": CELL_CPU, "menu": EYE_MENU,
                                    "sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest()})
    tiny = controls()
    normalized = json.loads((screen.OUTPUT / "primary.json").read_text())["normalization"]
    frames = {int(label): ticks for label, ticks in normalized["time_sets"].items()}
    labels = sorted(frames)
    model = BlockModel([frames[x] for x in labels], EYE_LENGTHS)
    rows = []
    for budgets in EYE_MENU:
        row = model.solve_cell(budgets)
        if row["witness"] is not None:
            row["witness"] = [[labels[x] for x in group] for group in row["witness"]]
        rows.append(row)
        print(json.dumps({key: value for key, value in row.items() if key not in ("proof", "witness", "rounds")}),
              flush=True)
    total = 41 + all(row["status"] == "INFEASIBLE_PROJECTION" for row in rows)
    screen.write("blocks", {"utc": screen.stamp(), "tiny": tiny, "rows": rows, "label_order": labels,
                            "partition_support_floor": total, "cpu_seconds": time.process_time() - started,
                            "wall_seconds": time.monotonic() - wall})


if __name__ == "__main__":
    main()
