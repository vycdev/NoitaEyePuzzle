"""Verify physical full-label covers and independently check exhausted targets."""

import argparse
import json
import random
from itertools import combinations
from time import perf_counter, process_time

import controls
import cover
import packing
import screen
import verify
import verify_packing

CPU_CAP = 360
STATE_CAP = 250_000


def independent_cover(blocks, labels, body_count, cliques, target, deadline):
    complete = [*blocks, *(packing.Block((label,), 0, True) for label in labels)]
    # Reverse the relative order of pool sizes and labels used by the primary solver.
    complete.sort(key=lambda block: (len(block.labels), block.labels))
    cliques = [set(clique) for clique in cliques]
    resources = [
        (
            block.label_mask,
            block.bodies,
            tuple(1 - len(set(block.labels) & clique) + packing.population(block.bodies) for clique in cliques),
        )
        for block in complete
    ]
    domains = {label: [] for label in labels}
    for i, block in enumerate(complete):
        for label in block.labels:
            domains[label].append(i)
    clique_masks = [cover.label_mask(labels) for labels in cliques]
    memo = set()
    nodes = 0

    def branch(left, used, slots):
        nonlocal nodes
        if process_time() >= deadline or len(memo) >= STATE_CAP:
            raise TimeoutError
        nodes += 1
        if not left:
            return True
        state = (left, used, slots)
        if not slots or state in memo:
            return False
        spare = body_count - packing.population(used)
        slack = [slots + spare - packing.population(left & clique) for clique in clique_masks]
        if any(value < 0 for value in slack):
            return False

        candidates = None
        for label in reversed(list(cover.bits(left))):
            choices = []
            for index in domains[label]:
                members, bodies, costs = resources[index]
                if members & left == members and not bodies & used:
                    if all(cost <= free for cost, free in zip(costs, slack)):
                        choices.append(index)
                        if candidates is not None and len(choices) >= len(candidates):
                            break
            if candidates is None or len(choices) < len(candidates):
                candidates = choices
                if len(candidates) <= 1:
                    break
        for index in candidates:
            members, bodies, _ = resources[index]
            if branch(left ^ members, used | bodies, slots - 1):
                return True
        memo.add(state)
        return False

    started = process_time()
    try:
        found = branch(cover.label_mask(labels), 0, target)
    except TimeoutError:
        status = "capped"
    else:
        status = "witness" if found else "exhausted"
    return {
        "target": target, "status": status, "nodes": nodes,
        "failed_states": len(memo), "cpu_seconds": process_time() - started,
    }


def make_tiny(seed):
    rng = random.Random(seed)
    labels = tuple(range(4 + seed % 3))
    body_count = 2 + seed % 2
    if seed % 2:
        pool_count = 2 + (seed // 2) % 2
        order = list(labels)
        rng.shuffle(order)
        pools = [order[index::pool_count] for index in range(pool_count)]
        bodies = []
        for _ in range(body_count):
            phases = [rng.randrange(len(pool)) for pool in pools]
            word = []
            for _ in range(rng.randrange(8, 14)):
                i = rng.randrange(pool_count)
                word.append(pools[i][phases[i]])
                phases[i] = (phases[i] + 1) % len(pools[i])
            del word[rng.randrange(1, len(word) - 1)]
            bodies.append(tuple(word))
    else:
        bodies = [tuple(rng.choices(labels, k=rng.randrange(5, 11))) for _ in range(body_count)]
    return labels, bodies


def run_controls():
    started = perf_counter()
    deadline = process_time() + 150
    checks = []
    for seed in range(61_410, 61_458):
        labels, bodies = make_tiny(seed)
        tables = [screen.BodyRules(body, labels, 0) for body in bodies]
        graph = screen.strict_graph(tables, labels)
        clique = screen.strict.greedy_clique(graph, screen.strict.degree_order(graph))
        cliques = [clique]
        first = [block for block in packing.blocks_by_intersection(tables, labels, deadline) if block.literal]
        second = [
            block for block in verify_packing.physical_blocks(
                [list(body) for body in bodies], 0, labels, deadline
            ) if block.literal
        ]
        assert sorted(first) == sorted(second)
        literal_min = min(
            len(pools) for pools in controls.partitions(labels)
            if all(controls.literal_options(body, pools, labels)[1] for body in bodies)
        )
        solver = cover.Cover(first, labels, len(bodies), cliques)
        calls = 0
        for target in range(1, len(labels) + 1):
            expected = "witness" if target >= literal_min else "exhausted"
            primary = solver.search(target, deadline)
            reference = independent_cover(second, labels, len(bodies), cliques, target, deadline)
            assert primary["status"] == reference["status"] == expected
            if expected == "witness":
                witness = packing.selected_partition(tables, labels, primary["blocks"], True)
                assert witness is not None and len(witness["pools"]) <= target
                for body, insertion in zip(bodies, witness["insertions"]):
                    pair_guards = verify.guarded_pairs(body, 0, witness["pools"])
                    assert verify.literal_pass(list(body), 0, pair_guards, insertion)
            calls += 1
        checks.append({
            "seed": seed, "plant": bool(seed % 2), "labels": len(labels), "bodies": len(bodies),
            "literal_pool_minimum": literal_min, "targets_checked": calls,
        })
    screen.write_receipt("full_cover_controls.json", {"controls": checks, "wall_seconds": perf_counter() - started})
    print(f"Verified both full-cover searches on {len(checks)} tiny packets")


def replay_eye():
    wall_start, cpu_start = perf_counter(), process_time()
    deadline = cpu_start + CPU_CAP
    receipt = json.loads((screen.OUTPUT / "full_cover.json").read_text())
    eye = json.loads((screen.OUTPUT / "eye.json").read_text())
    bodies, physical = verify.physical_bodies(verify.INPUT.read_bytes())
    assert [verify.digest(bytes(body)) for body in bodies] == eye["body_sha256"]
    cutoff = eye["cutoff"]
    body_faults = [verify.position_faults(body, cutoff) for body in bodies]
    library = receipt["clique_library"]
    examples = []
    clique_edges = 0
    for clique_index, clique in enumerate(library):
        assert sorted(set(clique)) == clique and set(clique) <= set(screen.LABELS)
        for pair in combinations(clique, 2):
            body_index, row = next((i, table) for i, table in enumerate(body_faults) if pair in table)
            body = bodies[body_index]
            left, right, missing = row[pair][0]
            partner = body.index(missing, cutoff)
            assert cutoff <= left < right < len(body)
            assert body[left] == body[right] and set((body[left], body[partner])) == set(pair)
            assert not set(pair).intersection(body[left + 1:right])
            if clique_index == 0:
                examples.append([*pair, body_index, left, right, partner])
            clique_edges += 1
    largest = max(map(len, library))
    assert largest - len(bodies) == receipt["clique_pool_lower"]

    witness = receipt["witness"]
    pools = witness["pools"]
    assert sorted(label for pool in pools for label in pool) == list(screen.LABELS)
    assert len(pools) == receipt["upper_bound"]
    pair_checks = 0
    for body, insertion in zip(bodies, witness["insertions"]):
        if insertion is not None:
            assert insertion[0] in screen.LABELS
        pairs = verify.guarded_pairs(body, cutoff, pools)
        assert verify.literal_pass(body, cutoff, pairs, insertion)
        pair_checks += len(pairs)

    verified = {
        "clique_edges_checked": clique_edges, "largest_clique": library[0],
        "largest_clique_edges": examples, "clique_pool_lower": receipt["clique_pool_lower"],
        "witness_pool_upper": len(pools), "witness_guarded_projections": pair_checks,
        "witness_body_omissions": sum(option is not None for option in witness["insertions"]),
        "reverse_block_enumeration": "capped", "independent_negative_search": None,
    }
    try:
        blocks = verify_packing.physical_blocks(bodies, cutoff, screen.LABELS, deadline)
    except TimeoutError:
        pass
    else:
        candidates = [block for block in blocks if block.literal]
        fingerprint = packing.block_fingerprint(candidates)
        if receipt["literal_block_fingerprint"] is not None:
            assert fingerprint == receipt["literal_block_fingerprint"]
        verified["reverse_block_enumeration"] = "complete"
        verified["literal_block_fingerprint"] = fingerprint
        negative = [trial["target"] for trial in receipt["targets"] if trial["status"] == "exhausted"]
        if negative:
            result = independent_cover(candidates, screen.LABELS, len(bodies), library, max(negative), deadline)
            assert result["status"] in ("capped", "exhausted")
            verified["independent_negative_search"] = result
            if result["status"] == "exhausted":
                verified["joint_pool_lower"] = max(negative) + 1
    assert sum(map(len, physical)) == 1_027
    verified["cpu_seconds"] = process_time() - cpu_start
    verified["wall_seconds"] = perf_counter() - wall_start
    screen.write_receipt("full_cover_verification.json", verified)
    print(f"Verified full-label bounds {verified.get('joint_pool_lower', largest - 9)}–{len(pools)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("controls", "eye"))
    args = parser.parse_args()
    if args.phase == "controls":
        run_controls()
    else:
        replay_eye()
