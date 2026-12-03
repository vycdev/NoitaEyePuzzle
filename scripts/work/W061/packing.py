"""Price guarded clique merges by the bodies in which they require an omission."""

import json
from collections import Counter
from functools import lru_cache
from itertools import combinations
from time import perf_counter, process_time
from typing import NamedTuple

import screen

CPU_CAP = 120
STATE_CAP = 500_000


class Block(NamedTuple):
    labels: tuple
    bodies: int
    literal: bool

    @property
    def label_mask(self):
        return sum(1 << label for label in self.labels)

    @property
    def savings(self):
        return len(self.labels) - 1


def blocks_by_intersection(tables, labels, deadline, cap=STATE_CAP):
    universals = tuple(table.universal for table in tables)
    pairs = {}
    adjacency = {a: set() for a in labels}
    for pair in combinations(sorted(labels), 2):
        implication = tuple(table.implications.get(pair, table.universal) for table in tables)
        if all(implication):
            literal = tuple(table.literal.get(pair, table.universal) for table in tables)
            body_mask = sum(1 << i for i, t in enumerate(tables) if pair in t.faults)
            pairs[pair] = implication, literal, body_mask
            adjacency[pair[0]].add(pair[1])

    blocks = []

    def extend(prefix, available, broad, exact, body_mask):
        for label in available:
            if process_time() >= deadline or len(blocks) >= cap:
                raise TimeoutError
            broad_next = list(broad)
            exact_next = list(exact)
            bodies = body_mask
            for other in prefix:
                imp, lit, pair_bodies = pairs[(other, label)]
                broad_next = [current & allowed for current, allowed in zip(broad_next, imp)]
                if not all(broad_next):
                    break
                exact_next = [current & allowed for current, allowed in zip(exact_next, lit)]
                bodies |= pair_bodies
            else:
                block = (*prefix, label)
                if prefix:
                    blocks.append(Block(block, bodies, all(exact_next)))
                extend(block, tuple(a for a in available if a in adjacency[label]), broad_next, exact_next, bodies)

    extend((), tuple(sorted(labels)), universals, universals, 0)
    return blocks


def population(mask):
    return bin(mask).count("1")


def by_body_bound(blocks, body_count):
    """Best possible savings with body exclusivity alone."""
    gains = {}
    for block in blocks:
        assert block.bodies
        gains[block.bodies] = max(gains.get(block.bodies, 0), block.savings)
    upper = [0] * (1 << body_count)
    for resource in range(1, len(upper)):
        upper[resource] = max(
            (savings + upper[resource ^ used] for used, savings in gains.items() if used & resource == used),
            default=0,
        )
    return upper


def packing(blocks, body_count, deadline):
    upper = by_body_bound(blocks, body_count)
    prepared = [(block, block.label_mask) for block in blocks]
    incident = [
        [i for i, block in enumerate(blocks) if block.bodies & (1 << body)]
        for body in range(body_count)
    ]
    live_labels = [0] * (1 << body_count)
    for resource in range(1, len(live_labels)):
        for block, label_mask in prepared:
            if block.bodies & resource == block.bodies:
                live_labels[resource] |= label_mask
    states = 0

    @lru_cache(maxsize=None)
    def visit(resource, occupied):
        nonlocal states
        states += 1
        if states > STATE_CAP or process_time() >= deadline:
            raise TimeoutError
        if not upper[resource]:
            return 0, 0, ()
        pivot = resource & -resource
        remainder = resource ^ pivot
        best = visit(remainder, occupied & live_labels[remainder])
        for index in incident[pivot.bit_length() - 1]:
            block, label_mask = prepared[index]
            if block.bodies & resource != block.bodies or label_mask & occupied:
                continue
            remainder = resource ^ block.bodies
            if block.savings + upper[remainder] < best[0]:
                continue
            gain, neg_spent, chosen = visit(remainder, (occupied | label_mask) & live_labels[remainder])
            candidate = (gain + block.savings, neg_spent - population(block.bodies), (index, *chosen))
            best = max(best, candidate)
        return best

    try:
        gain, neg_spent, chosen = visit(len(upper) - 1, 0)
    finally:
        visit.cache_clear()
    return {
        "savings": gain, "minimum_bodies": -neg_spent, "states": states,
        "body_only_upper": upper[-1], "chosen": [blocks[i] for i in chosen],
    }


def block_fingerprint(blocks):
    canonical = json.dumps(sorted(blocks), separators=(",", ":")).encode("ascii")
    return screen.sha256(canonical)


def selected_partition(tables, labels, selected, literal):
    pools = [list(block.labels) for block in selected]
    assigned = {label for pool in pools for label in pool}
    pools.extend([label] for label in labels if label not in assigned)
    return screen.make_witness(tables, pools, literal)


def main():
    wall_start, cpu_start = perf_counter(), process_time()
    deadline = cpu_start + CPU_CAP
    eye = json.loads((screen.OUTPUT / "eye.json").read_text())
    bodies, digest = screen.strict.load_csv()
    assert digest == eye["csv_sha256"]
    tables = [screen.BodyRules(body, screen.LABELS, screen.CUTOFF) for body in bodies]
    clique = eye["clique"]
    receipt = {"clique": clique, "cpu_cap": CPU_CAP, "state_cap": STATE_CAP, "arms": {}}
    try:
        blocks = blocks_by_intersection(tables, clique, deadline)
        assert all(block.bodies for block in blocks)
        receipt["block_fingerprint"] = block_fingerprint(blocks)
        for name in ("implications", "literal"):
            eligible = [block for block in blocks if name == "implications" or block.literal]
            result = packing(eligible, len(bodies), deadline)
            chosen = result.pop("chosen")
            witness = selected_partition(tables, clique, chosen, literal=name == "literal")
            assert witness is not None
            receipt["arms"][name] = {
                **result, "block_sizes": dict(sorted(Counter(len(block.labels) for block in eligible).items())),
                "body_masks": dict(sorted(Counter(block.bodies for block in eligible).items())),
                "clique_pool_minimum": len(clique) - result["savings"],
                "chosen": chosen, "witness": witness,
            }
    except TimeoutError:
        receipt["status"] = "capped"
    else:
        receipt["status"] = "complete"
    receipt["wall_seconds"] = perf_counter() - wall_start
    receipt["cpu_seconds"] = process_time() - cpu_start
    screen.write_receipt("clique_packing.json", receipt)
    print(f"Clique packing {receipt['status']}: " + str({
        name: arm["clique_pool_minimum"] for name, arm in receipt["arms"].items()
    }))


if __name__ == "__main__":
    main()
