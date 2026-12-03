"""Clique-strengthened joint capacity certificates at total support 40."""

from collections import Counter
import hashlib
from itertools import combinations
import json
from pathlib import Path
import random
import resource
import time
import warnings

import numpy as np
from scipy.optimize import linprog

from coupled import EYE_LENGTHS, Membership, SEED
import screen
from subsets import as_mask, members

CAP_CPU = 180
CELL_CPU = 150
NODE_CAP = 2_000
BUDGETS = (15, 15)


def maximal_cliques(adj):
    """Enumerate all maximal cliques by the Bron–Kerbosch recurrence."""
    def visit(selected, possible, excluded):
        if not (possible or excluded):
            yield tuple(members(selected))
            return
        pivot = max(members(possible | excluded), key=lambda x: ((possible & adj[x]).bit_count(), -x))
        for vertex in members(possible & ~adj[pivot]):
            bit = 1 << vertex
            yield from visit(selected | bit, possible & adj[vertex], excluded & adj[vertex])
            possible ^= bit
            excluded |= bit

    return sorted(visit(0, (1 << len(adj)) - 1, 0))


class Model(Membership):
    def coefficients(self, key, budgets, audit=False):
        kind, group, *ids = key
        if kind == "clique":
            if audit and any(
                self.orbits[group][1].pair_min[pair] <= budgets[group] for pair in combinations(ids, 2)
            ):
                raise ValueError("An incompatible clique contains a compatible pair")
            return self.columns(group, ids), 1, 1
        if kind == "fix":
            column, value = ids
            if value not in (0, 1):
                raise ValueError("Nonbinary branch")
            return (column,), -1 if value else 1, -value
        return super().coefficients(key, budgets, audit)

    def verify_pair_clock(self, groups, budgets):
        if set(groups[0]) & set(groups[1]):
            raise ValueError("Clique projection reuses a label")
        for group, (labels, length, budget, (_, oracle)) in enumerate(
                zip(groups, self.lengths, budgets, self.orbits)):
            oracle.verify_witness(labels, length, budget, False)
            if max(Counter(r for x in labels for r in oracle.sets[x]).values(), default=0) > budget:
                raise ValueError(f"Projection group {group} violates clock capacity")

    def clique_rows(self, budgets):
        rows = []
        for group, ((orbit, _), ceiling) in enumerate(zip(self.orbits, budgets)):
            adjacency = [0] * self.n
            for (a, b), size in orbit.pair_min.items():
                if size > ceiling and max(orbit.sizes[a], orbit.sizes[b]) <= ceiling:
                    adjacency[a] |= 1 << b
                    adjacency[b] |= 1 << a
            for labels in maximal_cliques(adjacency):
                if len(labels) >= 3:
                    key = ("clique", group, *labels)
                    self.coefficients(key, budgets, audit=True)
                    rows.append(key)
        return rows


class SlowCell(Exception):
    pass


class ProofSearch:
    def __init__(self, model, budgets, seconds=CELL_CPU):
        self.model = model
        self.budgets = budgets
        self.started = time.process_time()
        self.deadline = self.started + seconds
        cliques = model.clique_rows(budgets)
        self.base = model.initial_rows(budgets) + cliques
        self.base_set = set(self.base)
        self.clique_sizes = Counter(len(row) - 2 for row in cliques)
        self.nodes = 0

    def remaining(self):
        time_left = self.deadline - time.process_time()
        if time_left <= 0.1:
            raise SlowCell("CPU")
        return time_left

    def branch(self, fixes):
        self.nodes += 1
        if self.nodes > NODE_CAP:
            raise SlowCell("nodes")
        keys = self.base + [("fix", 0, col, bit) for col, bit in fixes.items()]
        matrix, bounds = self.model.matrix(keys, self.budgets)
        c = np.asarray([
            (size / self.model.lengths[group]) ** 2 for group, (orbit, _) in enumerate(self.model.orbits)
            for size in orbit.sizes
        ])
        with warnings.catch_warnings():
            warnings.filterwarnings("ignore", message="Unrecognized options detected")
            answer = linprog(c, A_ub=matrix, b_ub=bounds, bounds=(0, 1), method="highs",
                             options={"time_limit": min(8, self.remaining()), "threads": 1})
        if answer.status == 2:
            proof = self.model.proposed_cut(keys, self.budgets, matrix, bounds, self.remaining())
            if proof is not None:
                return None, {"cut": proof}
            raise SlowCell("LP infeasible without exact certificate")
        if answer.status != 0:
            raise SlowCell(f"LP status {answer.status}")
        rounded = np.rint(answer.x).astype(np.int64)
        if max(abs(rounded - answer.x)) <= 1e-7:
            if not np.all(matrix @ rounded <= bounds):
                raise SlowCell("rounded LP witness violates exact rows")
            groups = self.model.read_candidate(rounded)
            self.model.verify_pair_clock(groups, self.budgets)
            return [list(map(int, x)) for x in groups], None

        degrees = np.asarray(np.abs(matrix).sum(axis=0)).reshape(-1)
        column = int(max(
            (j for j, value in enumerate(answer.x) if j not in fixes and 1e-7 < value < 1 - 1e-7),
            key=lambda j: (min(answer.x[j], 1 - answer.x[j]) * degrees[j], -j),
        ))
        children = []
        for value in (0, 1):
            witness, proof = self.branch({**fixes, column: value})
            if witness is not None:
                return witness, None
            children.append(proof)
        return None, {"column": column, "children": children}

    def replay(self, proof, fixes, counts):
        self.remaining()
        if "cut" not in proof:
            split = proof["column"]
            if split in fixes or not 0 <= split < 2 * self.model.n or len(proof["children"]) != 2:
                raise ValueError("Invalid binary split in joint certificate")
            for value, child in enumerate(proof["children"]):
                self.replay(child, {**fixes, split: value}, counts)
            counts["splits"] += 1
            return
        cut = proof["cut"]
        terms = Counter()
        upper = 0
        for weight, key in cut["rows"]:
            if key not in self.base_set and not (key[0] == "fix" and fixes.get(key[2]) == key[3]):
                raise ValueError("Certificate introduced a row outside its branch")
            if type(weight) is not int or weight <= 0:
                raise ValueError("Certificate used a nonpositive multiplier")
            columns, sign, bound = self.model.coefficients(key, self.budgets, audit=True)
            for position in columns:
                terms[position] += weight * sign
            upper += weight * bound
            counts["checked_rows"] += 1
            counts[f"row_{key[0]}"] += 1
        lower = sum(min(0, value) for value in terms.values())
        if upper >= lower or (upper, lower) != (cut["integer_upper"], cut["box_lower"]):
            raise ValueError("Replayed weighted clique inequalities do not contradict the box")
        counts["terminal_cuts"] += 1

    def solve(self):
        receipt = {"budgets": self.budgets, "clique_sizes": self.clique_sizes, "rows": len(self.base)}
        try:
            witness, proof = self.branch({})
            if witness is not None:
                self.remaining()
                receipt.update(status="FEASIBLE_PAIR_CLOCK_PROJECTION", witness=witness)
            else:
                counts = Counter()
                self.replay(proof, {}, counts)
                proof_bytes = json.dumps(proof, separators=(",", ":")).encode()
                receipt.update(status="INFEASIBLE_PROJECTION", replay=dict(counts),
                               proof_sha256=hashlib.sha256(proof_bytes).hexdigest(),
                               proof_bytes=len(proof_bytes))
                if len(proof_bytes) < 400_000:
                    receipt["proof"] = proof
        except SlowCell as error:
            receipt.update(status="UNKNOWN", reason=str(error))
        return {**receipt, "nodes": self.nodes, "cpu_seconds": time.process_time() - self.started}


def controls():
    rng = random.Random(SEED + 1)
    pairs = list(combinations(range(6), 2))
    graph_checks = 0
    for edge_ids in [set(), set(range(len(pairs))), *(set(rng.sample(range(15), i % 16)) for i in range(120))]:
        adjacency = [as_mask(y if x == i else x for n, (x, y) in enumerate(pairs)
                             if n in edge_ids and i in (x, y)) for i in range(6)]
        exact = []
        for size in range(1, 7):
            for clique in combinations(range(6), size):
                if any(not (adjacency[a] & (1 << b)) for a, b in combinations(clique, 2)):
                    continue
                outside = set(range(6)) - set(clique)
                if not any(all(adjacency[x] & (1 << y) for y in clique) for x in outside):
                    exact.append(clique)
        if maximal_cliques(adjacency) != sorted(exact):
            raise ValueError("Exact tiny maximal clique mismatch")
        graph_checks += 1
    model = Model([{0, 1}] * 8, (3, 4))
    tiny = []
    expected_cases = (
        ((2, 2), "INFEASIBLE_PROJECTION"),
        ((3, 3), "INFEASIBLE_PROJECTION"),
        ((3, 4), "FEASIBLE_PAIR_CLOCK_PROJECTION"),
    )
    for budgets, expected in expected_cases:
        row = ProofSearch(model, budgets, seconds=8).solve()
        if row["status"] != expected:
            raise ValueError(("Tiny clique/clock control disagrees", row))
        tiny.append(row)
    return {"graph_oracles": graph_checks, "tiny": tiny}


def main():
    resource.setrlimit(resource.RLIMIT_CPU, (CAP_CPU, CAP_CPU))
    started, wall = time.process_time(), time.monotonic()
    screen.write("cliques_started", {"utc": screen.stamp(), "process_cpu_cap_seconds": CAP_CPU,
                                     "cell_cpu_cap_seconds": CELL_CPU, "menu": BUDGETS,
                                     "sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest()})
    tiny = controls()
    normalized = json.loads((screen.OUTPUT / "primary.json").read_text())["normalization"]
    frames = {int(label): ticks for label, ticks in normalized["time_sets"].items()}
    labels = sorted(frames)
    model = Model([frames[x] for x in labels], EYE_LENGTHS)
    result = ProofSearch(model, BUDGETS).solve()
    if "witness" in result:
        result["witness"] = [[labels[x] for x in group] for group in result["witness"]]
    result.update(utc=screen.stamp(), rules=tiny, label_order=labels,
                  partition_support_floor=40 + (result["status"] == "INFEASIBLE_PROJECTION"),
                  stage_cpu_seconds=time.process_time() - started, wall_seconds=time.monotonic() - wall)
    screen.write("cliques", result)
    print(json.dumps({key: value for key, value in result.items() if key not in ("proof", "rules", "label_order")}), flush=True)


if __name__ == "__main__":
    main()
