"""Follow-up G. Certify lower bounds by covering contradictory glyph supports."""

import argparse
import gzip
import io
import itertools
import json
import random
import struct
import time

from chart_bound import physical_cycle, supports
from parity_replay import from_physical_rows
from robust import relations
from wheel import RESULTS, ROOT, charts, digest, read_csv, unpack_ranks, write_json


BULK = ROOT / "generated/work_W165"
NODE_LIMIT = 2_000_000
CPU_LIMIT = 600.0
BRANCH_SAMPLE = 14
EMPTY, ZERO, PACK, BRANCH = range(4)
HEADER = struct.Struct("<BIB")
INDEX = struct.Struct("<I")


def iterate_bits(value):
    while value:
        flag = value & -value
        yield flag.bit_length() - 1
        value ^= flag


def popcount(value):
    return bin(value).count("1")


def least(value):
    return (value & -value).bit_length() - 1


def mask(labels):
    return sum(1 << item for item in labels)


def minimal_supports(certificates):
    items = sorted((len(labels), labels) for labels in certificates)
    root = {}
    retained = []

    def includes_terminal(branch, labels, first):
        if None in branch:
            return True
        for offset in range(first, len(labels)):
            child = branch.get(labels[offset])
            if child is not None and includes_terminal(child, labels, offset + 1):
                return True
        return False

    for _, labels in items:
        if includes_terminal(root, labels, 0):
            continue
        retained.append((labels, mask(labels)))
        branch = root
        for label in labels:
            branch = branch.setdefault(label, {})
        branch[None] = {}
    return retained


class Capped(Exception):
    pass


class Budget:
    def __init__(self, nodes=NODE_LIMIT, seconds=CPU_LIMIT):
        self.nodes = 0
        self.limit = nodes
        self.started = time.process_time()
        self.timeout = self.started + seconds

    def visit(self):
        self.nodes += 1
        if self.nodes > self.limit:
            raise Capped("nodes")
        if self.nodes % 1024 == 0 and time.process_time() > self.timeout:
            raise Capped("cpu")


class Search:
    def __init__(self, constraints, labels, budget):
        self.constraints = constraints
        self.by_label = [0] * labels
        for index, support in enumerate(constraints):
            for label in iterate_bits(support):
                self.by_label[label] |= 1 << index
        self.degrees = [popcount(occurrences) for occurrences in self.by_label]
        self.overlaps = [self.clear_mask(support) for support in constraints]
        self.budget = budget

    def clear_mask(self, support):
        covers = 0
        for label in iterate_bits(support):
            covers |= self.by_label[label]
        return covers

    def search(self, limit, proof):
        constraints = self.constraints
        by_label = self.by_label
        overlaps = self.overlaps
        degrees = self.degrees
        budget = self.budget

        def exact(remaining, denied, spare, selected):
            budget.visit()
            if not remaining:
                return selected
            first = least(remaining)
            if spare == 0:
                proof.write(HEADER.pack(ZERO, first, 0))
                return None
            if (constraints[first] & ~denied) == 0:
                proof.write(HEADER.pack(EMPTY, first, 0))
                return None

            pool = remaining
            packing = []
            while pool:
                index = least(pool)
                original = constraints[index]
                allowed = original & ~denied
                if allowed == 0:
                    proof.write(HEADER.pack(EMPTY, index, 0))
                    return None
                packing.append(index)
                if len(packing) > spare:
                    proof.write(HEADER.pack(PACK, 0, len(packing)))
                    proof.write(b"".join(INDEX.pack(i) for i in packing))
                    return None
                pool &= ~(overlaps[index] if allowed == original else self.clear_mask(allowed))

            branch = first
            options = 0
            priority = None
            for index in itertools.islice(iterate_bits(remaining), BRANCH_SAMPLE):
                available = constraints[index] & ~denied
                if not available:
                    proof.write(HEADER.pack(EMPTY, index, 0))
                    return None
                score = (popcount(available), -sum(degrees[i] for i in iterate_bits(available)))
                if priority is None or score < priority:
                    priority = score
                    branch, options = index, available
            candidates = sorted(iterate_bits(options), key=lambda i: (-degrees[i], i))
            proof.write(HEADER.pack(BRANCH, branch, len(candidates)))
            proof.write(bytes(candidates))
            for chosen in candidates:
                result = exact(remaining & ~by_label[chosen], denied, spare - 1, selected | (1 << chosen))
                if result is not None:
                    return result
                denied |= 1 << chosen
            return None

        return exact((1 << len(constraints)) - 1, 0, limit, 0)


def verify_tree(proof, support_sets, budget):
    """Read the proof using explicit sets, independently of the search's bitsets."""
    totals = {"branches": 0, "disjoint_leaves": 0, "zero_budget_leaves": 0, "empty_leaves": 0}

    def visit(selected, forbidden, remaining):
        instruction, index, length = HEADER.unpack(proof.read(HEADER.size))
        if instruction != PACK:
            current = support_sets[index]
            assert selected.isdisjoint(current)
            legal_labels = current - forbidden
        if instruction == EMPTY:
            assert not legal_labels and length == 0
            totals["empty_leaves"] += 1
        elif instruction == ZERO:
            assert remaining == 0 and length == 0
            totals["zero_budget_leaves"] += 1
        elif instruction == PACK:
            assert length > remaining
            reserved = set()
            for _ in range(length):
                index, = INDEX.unpack(proof.read(INDEX.size))
                original = support_sets[index]
                assert selected.isdisjoint(original)
                available = original - forbidden
                assert available and reserved.isdisjoint(available)
                reserved |= available
            totals["disjoint_leaves"] += 1
        else:
            assert instruction == BRANCH and remaining > 0 and length > 0
            options = list(proof.read(length))
            assert len(options) == length and len(set(options)) == length and set(options) == legal_labels
            totals["branches"] += 1
            previous = set(forbidden)
            for label in options:
                visit(selected | {label}, previous, remaining - 1)
                previous.add(label)

    visit(set(), set(), budget)
    assert proof.read(1) == b""
    return totals


def oracle():
    rng = random.Random(20261203165)
    cases = [
        (4, ((0, 1), (2, 3))),
        (3, ((0, 1), (0, 2), (1, 2))),
        (5, ((), (3, 4))),
        (5, ()),
    ]
    for _ in range(60):
        labels = rng.randint(4, 12)
        hypergraph = tuple(
            tuple(sorted(rng.sample(range(labels), rng.randint(1, min(5, labels)))))
            for _ in range(rng.randint(3, 24))
        )
        cases.append((labels, hypergraph))
    counts = {"packets": len(cases), "layers": 0, "rejected": 0, "successful": 0, "verified_branching": 0}
    for size, certificates in cases:
        filtered = minimal_supports(set(certificates))
        search = Search([item[1] for item in filtered], size, Budget())
        physical = [frozenset(item[0]) for item in filtered]
        for k in range(min(5, size) + 1):
            goal = any(
                all(set(c).intersection(labels) for c in certificates)
                for labels in itertools.combinations(range(size), k)
            )
            stream = io.BytesIO()
            observed = search.search(k, stream)
            assert (observed is not None) == goal
            if not goal:
                stream.seek(0)
                tree = verify_tree(stream, physical, k)
                counts["verified_branching"] += tree["branches"] > 0
            else:
                selection = set(iterate_bits(observed))
                assert len(selection) <= k
                assert all(not selection.isdisjoint(c) for c in certificates)
            counts["layers"] += 1
            counts["rejected" if not goal else "successful"] += 1
    assert counts["verified_branching"]
    return counts


def physical_supports(label):
    bodies = from_physical_rows()
    assert bodies == read_csv()
    chart = charts()[label]
    traces = unpack_ranks(bodies, chart)
    rows = relations(traces)
    candidates, recipe_count, capped = supports(rows, bodies)
    minimal = minimal_supports(candidates)
    physical = [frozenset(item[0]) for item in minimal]
    for labels, _ in minimal:
        cycle = candidates[labels]
        positions = [(rows[i].body, rows[i].jump) for i in cycle]
        assert physical_cycle(positions, bodies, chart) == labels
    return candidates, recipe_count, capped, minimal, physical


def replay_existing(label):
    _, _, _, _, physical = physical_supports(label)
    compact = json.loads((RESULTS / f"cover_{label}.json").read_text(encoding="utf-8"))
    assert compact["minimal_support"] == len(physical)
    for layer in compact["layers"]:
        if layer["status"] != "excluded":
            continue
        path = BULK / layer["proof"]
        assert path.stat().st_size == layer["proof_bytes"] and digest(path) == layer["proof_sha256"]
        with gzip.open(path, "rb") as stream:
            assert verify_tree(stream, physical, layer["budget"]) == layer["verified"]
    print(f"{label} previous proof trees replayed against the rebuilt supports", flush=True)


def eye(label):
    start = time.perf_counter()
    validation = oracle()
    candidates, recipe_count, capped, minimal, physical = physical_supports(label)
    budget = Budget()
    brancher = Search([item[1] for item in minimal], len(charts()[label]), budget)
    result = {
        "chart": label, "oracle": validation, "recipes": recipe_count, "recipe_cap": capped,
        "distinct_support": len(candidates), "minimal_support": len(minimal), "layers": [],
        "certified_lower_bound": 11,
    }
    for k in range(11, 19):
        node_start = budget.nodes
        output_path = BULK / f"cover_{label}_{k}.proof.gz"
        print(f"{label} layer {k} started", flush=True)
        try:
            with gzip.open(output_path, "wb", compresslevel=3) as proof:
                witness = brancher.search(k, proof)
        except Capped as cap:
            output_path.unlink()
            result["layers"].append({"budget": k, "status": "cap", "reason": str(cap),
                                     "nodes": budget.nodes - node_start})
            print(f"{label} layer {k} capped on {cap} at {budget.nodes - node_start} nodes", flush=True)
            break
        if witness is not None:
            output_path.unlink()
            labels = set(iterate_bits(witness))
            assert len(labels) <= k and all(not labels.isdisjoint(c) for c in candidates)
            result["layers"].append({"budget": k, "status": "cover", "cover_size": len(labels),
                                     "nodes": budget.nodes - node_start})
            print(f"{label} layer {k} admits a cover of {len(labels)} labels", flush=True)
            break
        with gzip.open(output_path, "rb") as proof:
            checked = verify_tree(proof, physical, k)
        assert sum(checked.values()) == budget.nodes - node_start
        result["layers"].append({
            "budget": k, "status": "excluded", "proof": output_path.name, "proof_sha256": digest(output_path),
            "proof_bytes": output_path.stat().st_size, "nodes": budget.nodes - node_start, "verified": checked,
        })
        result["certified_lower_bound"] = k + 1
        print(f"{label} layer {k} excluded in {budget.nodes - node_start} nodes", flush=True)
    result["production_and_replay_seconds"] = round(time.perf_counter() - start, 6)
    result["production_and_replay_cpu"] = round(time.process_time(), 6)
    write_json(RESULTS / f"cover_{label}.json", result)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("chart", choices=(*charts(), "oracle"))
    parser.add_argument("--replay-existing", action="store_true")
    args = parser.parse_args()
    if args.chart == "oracle":
        print(oracle())
    elif args.replay_existing:
        replay_existing(args.chart)
    else:
        eye(args.chart)


if __name__ == "__main__":
    main()
