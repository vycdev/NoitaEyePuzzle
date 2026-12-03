"""Guarded cyclic-pool feasibility with one literal omission per body."""

import argparse
import hashlib
import json
import sys
from itertools import combinations
from pathlib import Path
from time import perf_counter, process_time

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
from work.W019 import screen as strict
from work.W043 import screen as relaxed

CUTOFF = 24
LABELS = strict.LABELS
OUTPUT = ROOT / "results/work/W061"
W043_EYE = ROOT / "results/work/W043/eye.json"
CPU_CAP = 1_200
POOL_LIMIT = 30


def write_receipt(filename, receipt):
    with (OUTPUT / filename).open("x", encoding="utf-8") as handle:
        json.dump(receipt, handle, indent=2)
        handle.write("\n")


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def span(start, end):
    """Bit positions in [start, end)."""
    return ((1 << (end - start)) - 1) << start


class BodyRules:
    """Available repairs: no insertion or one label at one observed gap."""

    def __init__(self, body, labels, cutoff):
        self.cutoff = cutoff
        self.labels = tuple(labels)
        suffix = list(enumerate(body[cutoff:]))
        self.gaps = len(suffix) + 1
        self.label_base = {label: i * self.gaps for i, label in enumerate(labels)}
        self.no_insertion = 1 << (len(labels) * self.gaps)
        self.universal = 2 * self.no_insertion - 1
        self.faults = {}
        self.implications = {}
        self.literal = {}
        present = {label for _, label in suffix}
        for pair in combinations(sorted(present), 2):
            projection = [(offset, label) for offset, label in suffix if label in pair]
            failures = relaxed.equal_gaps(projection)
            if failures:
                faults = [
                    (left + cutoff, right + cutoff, sum(pair) - repeated)
                    for left, right, repeated in failures
                ]
                self.faults[pair] = faults
                mask = 0
                if len(faults) == 1:
                    left, right, missing = faults[0]
                    base = self.label_base[missing] - cutoff
                    mask = span(base + left + 1, base + right + 1)
                self.implications[pair] = mask
                self.literal[pair] = mask
            else:
                self.literal[pair] = self.clean_mask(pair, projection)

    def clean_mask(self, pair, projection):
        # A visible insertion into an already alternating pair can only extend an end.
        first, first_label = projection[0]
        last, last_label = projection[-1]
        mask = self.universal
        for label in pair:
            base = self.label_base[label]
            mask ^= span(base, base + self.gaps)
            if first_label != label:
                mask |= span(base, base + first + 1)
            if last_label != label:
                mask |= span(base + last + 1, base + self.gaps)
        return mask

    def encode(self, label, gap):
        return 1 << (self.label_base[label] + gap - self.cutoff)

    def decode(self, bit):
        if bit == self.no_insertion:
            return None
        label_index, local_gap = divmod(bit.bit_length() - 1, self.gaps)
        return [self.labels[label_index], self.cutoff + local_gap]

    def candidates(self, mask):
        while mask:
            bit = mask & -mask
            yield self.decode(bit)
            mask ^= bit

    def intersect(self, pairs, literal=False):
        constraints = self.literal if literal else self.implications
        mask = self.universal
        for pair in pairs:
            mask &= constraints.get(pair, self.universal)
        return mask


def partition_pairs(pools):
    return [pair for pool in pools for pair in combinations(sorted(pool), 2)]


def strict_graph(tables, labels):
    adjacency = {label: set() for label in labels}
    for table in tables:
        for a, b in table.faults:
            adjacency[a].add(b)
            adjacency[b].add(a)
    return adjacency


def coloring_audit(tables, pools):
    pairs = partition_pairs(pools)
    audit = []
    for table in tables:
        active = [(pair, table.faults[pair]) for pair in pairs if pair in table.faults]
        options = table.intersect(pairs)
        literal = table.intersect(pairs, literal=True)
        reason = None
        if not options:
            multiple = next((entry for entry in active if len(entry[1]) > 1), None)
            if multiple:
                reason = [multiple]
            else:
                reason = next(
                    [first, second]
                    for first, second in combinations(active, 2)
                    if not table.implications[first[0]] & table.implications[second[0]]
                )
        audit.append({
            "faulty_pairs": len(active),
            "pairs_with_multiple_faults": sum(len(faults) > 1 for _, faults in active),
            "implication_options": bin(options).count("1"),
            "literal_options": bin(literal).count("1"),
            "minimal_implication_conflict": reason,
        })
    return audit


def feasible(tables, order, pool_limit, clique, deadline, literal=False):
    """Exact restricted-growth partition search with a physical clique root bound."""
    nodes = 0
    pools = []
    constraints = [table.literal if literal else table.implications for table in tables]
    universals = tuple(table.universal for table in tables)
    lower_bound = max(0, len(clique) - len(tables))

    def search(depth, masks):
        nonlocal nodes
        if process_time() >= deadline:
            raise TimeoutError
        nodes += 1
        if depth == len(order):
            chosen = [
                None if mask & table.no_insertion else table.decode(mask & -mask)
                for table, mask in zip(tables, masks)
            ]
            return {"pools": [pool.copy() for pool in pools], "insertions": chosen}

        vertex = order[depth]
        for pool in pools:
            neighbor_pairs = [tuple(sorted((vertex, other))) for other in pool]
            next_masks = list(masks)
            for index, (body_constraints, universal) in enumerate(zip(constraints, universals)):
                for pair in neighbor_pairs:
                    next_masks[index] &= body_constraints.get(pair, universal)
                if not next_masks[index]:
                    break
            else:
                pool.append(vertex)
                witness = search(depth + 1, next_masks)
                pool.pop()
                if witness is not None:
                    return witness

        if len(pools) < pool_limit:
            pools.append([vertex])
            witness = search(depth + 1, masks)
            pools.pop()
            return witness
        return None

    if process_time() >= deadline:
        return {"status": "capped", "nodes": 0}
    if lower_bound > pool_limit:
        return {"status": "root_infeasible", "nodes": 1, "pool_lower_bound": lower_bound}
    try:
        witness = search(0, universals)
    except TimeoutError:
        return {"status": "capped", "nodes": nodes}
    return {"status": "witness" if witness else "exhausted", "nodes": nodes, "witness": witness}


def make_witness(tables, pools, literal):
    pairs = partition_pairs(pools)
    insertions = []
    for table in tables:
        mask = table.intersect(pairs, literal)
        if not mask:
            return None
        insertions.append(None if mask & table.no_insertion else table.decode(mask & -mask))
    return {"pools": pools, "insertions": insertions}


def eye():
    wall_start = perf_counter()
    bodies, digest = strict.load_csv()
    saved_raw = W043_EYE.read_bytes()
    saved = json.loads(saved_raw)
    by_label = {int(label): color for label, color in saved["coloring"].items()}
    assert set(by_label) == set(LABELS) and len(set(by_label.values())) == 22
    old_pools = [
        [label for label in LABELS if by_label[label] == color]
        for color in sorted(set(by_label.values()))
    ]
    tables = [BodyRules(body, LABELS, CUTOFF) for body in bodies]
    assert [sha256(bytes(body)) for body in bodies] == saved["body_sha256"]
    old_audit = coloring_audit(tables, old_pools)
    assert all(row["pairs_with_multiple_faults"] == 0 for row in old_audit)

    graph = strict_graph(tables, LABELS)
    order = strict.degree_order(graph)
    clique = strict.greedy_clique(graph, order)
    search_start = process_time()
    deadline = search_start + CPU_CAP
    searches = []
    witness = make_witness(tables, old_pools, literal=True)
    if witness is None:
        result = feasible(tables, order, POOL_LIMIT, clique, deadline)
        searches.append({"mode": "implications", **result})
        if result["status"] == "witness":
            witness = make_witness(tables, result["witness"]["pools"], literal=True)
            if witness is None:
                result = feasible(tables, order, POOL_LIMIT, clique, deadline, literal=True)
                searches.append({"mode": "literal", **result})
                witness = result.get("witness")
    search_seconds = process_time() - search_start

    edges = []
    for pair in combinations(clique, 2):
        body_index, table = next((i, table) for i, table in enumerate(tables) if pair in table.faults)
        left, right, missing = table.faults[pair][0]
        edges.append({
            "pair": pair, "body": body_index, "left": left, "right": right,
            "partner": bodies[body_index].index(missing, CUTOFF),
        })
    write_receipt("eye.json", {
        "csv_sha256": digest, "body_names": strict.NAMES,
        "body_sha256": [sha256(bytes(body)) for body in bodies],
        "w043_sha256": sha256(saved_raw),
        "cutoff": CUTOFF, "pool_limit": POOL_LIMIT, "cpu_cap": CPU_CAP,
        "strict_edges": sum(map(len, graph.values())) // 2,
        "strict_edge_pairs": [pair for pair in combinations(LABELS, 2) if pair[1] in graph[pair[0]]],
        "saved_pools": old_pools, "saved_coloring_audit": old_audit,
        "clique": clique, "clique_edges": edges, "feasibility_searches": searches, "witness": witness,
        "search_cpu_seconds": search_seconds, "wall_seconds": perf_counter() - wall_start,
    })
    print(f"Strict clique {len(clique)}, feasibility {[row['status'] for row in searches]}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("eye",))
    parser.parse_args()
    eye()
