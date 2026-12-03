"""Find full-label pool covers with optional single body-wide omissions."""

import json
import random
from collections import Counter
from time import perf_counter, process_time

import packing
import screen

CPU_CAP = 480
CLIQUE_CAP = 60
FAILED_STATE_CAP = 250_000
CLIQUE_LIBRARY_CAP = 12
BLOCK_CAP = 25_000


def bits(mask):
    while mask:
        choice = mask & -mask
        yield choice.bit_length() - 1
        mask ^= choice


def label_mask(labels):
    return sum(1 << label for label in labels)


def clique_library(graph, deadline):
    rng = random.Random(61_401)
    order = screen.strict.degree_order(graph)
    known = {tuple(screen.strict.greedy_clique(graph, order))}
    for _ in range(32):
        trial = sorted(graph, key=lambda a: (-len(graph[a]) + rng.uniform(-5, 5), a))
        known.add(tuple(screen.strict.greedy_clique(graph, trial)))
    next_target = max(map(len, known)) + 1
    searches = []
    while next_target <= len(graph):
        start = process_time()
        if start >= deadline:
            break
        status, found, nodes, cpu = screen.strict.exact_clique(graph, order, next_target, deadline - start)
        searches.append({"target": next_target, "status": status, "nodes": nodes, "cpu_seconds": cpu})
        if status != "found":
            break
        known.add(tuple(found))
        next_target += 1
    largest = max(map(len, known))
    library = sorted((clique for clique in known if len(clique) >= largest - 2), key=lambda c: (-len(c), c))
    return library[:CLIQUE_LIBRARY_CAP], searches


class Cover:
    """Exact cover over labels and at-most-once body resources."""

    def __init__(self, blocks, labels, body_count, cliques):
        self.blocks = sorted(
            [*blocks, *(packing.Block((label,), 0, True) for label in labels)],
            key=lambda b: (-len(b.labels), packing.population(b.bodies), b.labels),
        )
        self.full_labels = label_mask(labels)
        self.full_bodies = (1 << body_count) - 1
        self.all_blocks = (1 << len(self.blocks)) - 1
        self.label_masks = [block.label_mask for block in self.blocks]
        self.label_domains = dict.fromkeys(labels, 0)
        self.body_domains = [0] * body_count
        for i, block in enumerate(self.blocks):
            bit = 1 << i
            for label in block.labels:
                self.label_domains[label] |= bit
            for body in bits(block.bodies):
                self.body_domains[body] |= bit

        self.slack_tables = []
        for clique in cliques:
            members = label_mask(clique)
            levels = [0] * (body_count + 2)
            for i, block in enumerate(self.blocks):
                used = packing.population(block.bodies)
                inside = packing.population(self.label_masks[i] & members)
                distance = 1 - inside + used
                assert 0 <= distance < len(levels)
                levels[distance] |= 1 << i
            for k in range(1, len(levels)):
                levels[k] |= levels[k - 1]
            self.slack_tables.append((members, levels))

    def search(self, limit, deadline, state_cap=FAILED_STATE_CAP):
        visited = 0
        failed = set()

        def find(labels, bodies, slots, available):
            nonlocal visited
            if process_time() >= deadline or len(failed) >= state_cap:
                raise TimeoutError
            visited += 1
            if not labels:
                return ()
            key = labels, bodies, slots
            if key in failed:
                return None
            if slots == 0:
                return None

            must_use_bodies = False
            body_count = packing.population(bodies)
            for members, levels in self.slack_tables:
                slack = slots + body_count - packing.population(members & labels)
                if slack < 0:
                    return None
                if slack < len(levels):
                    available &= levels[slack]
                must_use_bodies |= slack == 0

            pivot_options = available
            smallest = len(self.blocks) + 1
            pivots = [self.label_domains[label] for label in bits(labels)]
            if must_use_bodies:
                pivots.extend(self.body_domains[body] for body in bits(bodies))
            for domain in pivots:
                eligible = domain & available
                count = packing.population(eligible)
                if count < smallest:
                    smallest = count
                    pivot_options = eligible
                    if not smallest:
                        break
            for index in bits(pivot_options):
                block = self.blocks[index]
                forbidden = 0
                for label in block.labels:
                    forbidden |= self.label_domains[label]
                for body in bits(block.bodies):
                    forbidden |= self.body_domains[body]
                solved = find(
                    labels ^ self.label_masks[index], bodies ^ block.bodies,
                    slots - 1, available & ~forbidden,
                )
                if solved is not None:
                    return (index, *solved)
            failed.add(key)
            return None

        start = process_time()
        try:
            solution = find(self.full_labels, self.full_bodies, limit, self.all_blocks)
        except TimeoutError:
            status, solution = "capped", None
        else:
            status = "witness" if solution is not None else "exhausted"
        return {
            "target": limit, "status": status, "nodes": visited,
            "failed_states": len(failed), "cpu_seconds": process_time() - start,
            "blocks": [] if solution is None else [self.blocks[i] for i in solution],
        }

    def greedy_upper(self, deadline):
        rng = random.Random(61_402)
        best = None
        nontrivial = [block for block in self.blocks if block.savings]
        for price in (.25, .50, .75, 1.00):
            for _ in range(16):
                if process_time() >= deadline:
                    return best
                order = sorted(
                    nontrivial,
                    key=lambda block: (
                        block.savings - price * packing.population(block.bodies), rng.random(),
                    ),
                    reverse=True,
                )
                occupied = used = 0
                chosen = []
                for block in order:
                    labels = block.label_mask
                    if labels & occupied or block.bodies & used:
                        continue
                    occupied |= labels
                    used |= block.bodies
                    chosen.append(block)
                chosen.extend(packing.Block((label,), 0, True) for label in bits(self.full_labels ^ occupied))
                if best is None or len(chosen) < len(best):
                    best = chosen
        return best


def main():
    wall_start, cpu_start = perf_counter(), process_time()
    deadline = cpu_start + CPU_CAP
    eye = json.loads((screen.OUTPUT / "eye.json").read_text())
    bodies, digest = screen.strict.load_csv()
    assert digest == eye["csv_sha256"]
    tables = [screen.BodyRules(body, screen.LABELS, screen.CUTOFF) for body in bodies]
    graph = screen.strict_graph(tables, screen.LABELS)
    cliques, searches = clique_library(graph, min(deadline, process_time() + CLIQUE_CAP))
    largest = max(map(len, cliques))
    assert largest >= len(eye["clique"])
    strict_colors = screen.relaxed.dsatur(graph)
    strict_pools = [
        [label for label, color in sorted(strict_colors.items()) if color == group]
        for group in sorted(set(strict_colors.values()))
    ]
    witness = screen.make_witness(tables, strict_pools, literal=True)
    assert witness is not None
    receipt = {
        "literal_block_fingerprint": None, "clique_library": cliques, "strict_clique_searches": searches,
        "strict_dsatur_upper": len(strict_pools), "targets": [],
        "clique_pool_lower": largest - len(bodies), "cpu_cap": CPU_CAP,
        "failed_state_cap": FAILED_STATE_CAP, "block_cap": BLOCK_CAP,
    }
    try:
        all_blocks = packing.blocks_by_intersection(tables, screen.LABELS, deadline, cap=BLOCK_CAP)
    except TimeoutError:
        receipt["status"] = "capped_block_enumeration"
    else:
        literal_blocks = [block for block in all_blocks if block.literal]
        receipt["literal_block_fingerprint"] = packing.block_fingerprint(literal_blocks)
        receipt["literal_block_sizes"] = dict(sorted(Counter(len(b.labels) for b in literal_blocks).items()))
        receipt["healthy_nonsingletons"] = sum(not block.bodies for block in literal_blocks)
        cover = Cover(literal_blocks, screen.LABELS, len(bodies), cliques)
        greedy = cover.greedy_upper(deadline)
        receipt["greedy_upper"] = None if greedy is None else len(greedy)
        if greedy is not None and len(greedy) < len(witness["pools"]):
            witness = packing.selected_partition(tables, screen.LABELS, greedy, True)
            assert witness is not None
        receipt["status"] = "complete"
        for limit in range(receipt["clique_pool_lower"], len(witness["pools"])):
            result = cover.search(limit, deadline)
            chosen = result.pop("blocks")
            receipt["targets"].append(result)
            print(f"Full cover {limit}: {result['status']} in {result['nodes']} nodes", flush=True)
            if result["status"] == "witness":
                witness = packing.selected_partition(tables, screen.LABELS, chosen, True)
                assert witness is not None
                break
            if result["status"] == "capped":
                receipt["status"] = "capped_cover"
                break
    receipt["witness"] = witness
    receipt["upper_bound"] = len(witness["pools"])
    receipt["cpu_seconds"] = process_time() - cpu_start
    receipt["wall_seconds"] = perf_counter() - wall_start
    screen.write_receipt("full_cover.json", receipt)
    print(f"Full cover {receipt['status']}: clique lower {receipt['clique_pool_lower']}, upper {receipt['upper_bound']}")


if __name__ == "__main__":
    main()
