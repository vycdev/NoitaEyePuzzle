"""Use explicit slack columns to test the last guarded pool bounds."""

import argparse
import json
from itertools import combinations
from time import perf_counter, process_time

import controls
import cover
import packing
import screen
import verify_cover

CPU_CAP = 65
FIRST_CPU_CAP = 42
STATE_CAP = 150_000
PROOF_CAP = 10_000


def build_rows(blocks, labels, body_count, cliques, slack_count):
    largest = max(map(len, cliques))
    memberships = [set(clique) for clique in cliques]
    widths = [largest - len(clique) + slack_count for clique in cliques]
    label_ceiling = max(labels) + 1
    body_columns = [1 << (label_ceiling + i) for i in range(body_count)]
    slack_columns = [1 << (label_ceiling + body_count + i) for i in range(slack_count)]
    columns = cover.label_mask(labels) | sum(body_columns) | sum(slack_columns)
    rows = []
    singles = [packing.Block((label,), 0, True) for label in labels]
    for block in sorted([*blocks, *singles], reverse=True):
        body_uses = packing.population(block.bodies)
        costs = [1 + body_uses - len(set(block.labels) & clique) for clique in memberships]
        assert all(cost >= 0 for cost in costs)
        if all(cost <= spare for cost, spare in zip(costs, widths)):
            primary_cost = costs[0]
            cover_mask = block.label_mask | (block.bodies << label_ceiling)
            for slack in combinations(slack_columns, primary_cost):
                rows.append((cover_mask | sum(slack), block))
    for slack in slack_columns:
        rows.append((slack, None))
        rows.extend((body | slack, None) for body in body_columns)
    return rows, columns, sum(slack_columns)


def search(rows, columns, slack_columns, deadline):
    domains = {column: 0 for column in cover.bits(columns)}
    for i, row in enumerate(rows):
        for column in cover.bits(row):
            domains[column] |= 1 << i
    main_order = sorted(domains, key=lambda column: (packing.population(domains[column]), column))
    dead = {}
    nodes = 0

    def solve(left, available):
        nonlocal nodes
        if process_time() >= deadline or len(dead) >= STATE_CAP:
            raise TimeoutError
        nodes += 1
        if not left:
            return ()
        if left in dead:
            return None

        spare = left & slack_columns
        if spare:
            pivot = (spare & -spare).bit_length() - 1
            choices = available & domains[pivot]
        else:
            best = len(rows) + 1
            for column in main_order:
                if left & (1 << column):
                    options = available & domains[column]
                    count = packing.population(options)
                    if count < best:
                        choices, pivot, best = options, column, count
                    if best <= 1:
                        break
        for i in cover.bits(choices):
            chosen = rows[i]
            remaining = available
            for column in cover.bits(chosen):
                remaining &= ~domains[column]
            solution = solve(left ^ chosen, remaining)
            if solution is not None:
                return (i, *solution)
        dead[left] = pivot
        return None

    started = process_time()
    try:
        solved = solve(columns, (1 << len(rows)) - 1)
    except TimeoutError:
        status, solved = "capped", None
    else:
        status = "exhausted" if solved is None else "witness"
    proof = [[hex(mask), pivot] for mask, pivot in dead.items()] if status == "exhausted" and len(dead) <= PROOF_CAP else None
    return {
        "status": status, "nodes": nodes, "dead_column_states": len(dead),
        "cpu_seconds": process_time() - started, "row_indices": solved, "proof": proof,
    }


def test():
    deadline = process_time() + 30
    checks = []
    for seed in range(61_410, 61_418):
        labels, bodies = verify_cover.make_tiny(seed)
        rules = [screen.BodyRules(body, labels, 0) for body in bodies]
        blocks = [block for block in packing.blocks_by_intersection(rules, labels, deadline) if block.literal]
        graph = screen.strict_graph(rules, labels)
        clique = screen.strict.greedy_clique(graph, screen.strict.degree_order(graph))
        exact = min(
            len(pools) for pools in controls.partitions(labels)
            if all(controls.literal_options(body, pools, labels)[1] for body in bodies)
        )
        for slack in (1, 2):
            target = len(clique) - len(bodies) + slack
            instance, columns, special = build_rows(blocks, labels, len(bodies), [clique], slack)
            result = search([mask for mask, _ in instance], columns, special, deadline)
            assert result["status"] == ("witness" if exact <= target else "exhausted")
            if result["status"] == "witness":
                chosen = [instance[i][1] for i in result["row_indices"] if instance[i][1]]
                assert len(chosen) <= target
                assert packing.selected_partition(rules, labels, chosen, True) is not None
            checks.append({"seed": seed, "target": target, "minimum": exact, "search": result["status"]})
    screen.write_receipt("small_slack_controls.json", {"controls": checks})
    print(f"Verified {len(checks)} small-slack cases")


def main():
    wall_start, cpu_start = perf_counter(), process_time()
    deadline = cpu_start + CPU_CAP
    full = json.loads((screen.OUTPUT / "full_cover.json").read_text())
    eye = json.loads((screen.OUTPUT / "eye.json").read_text())
    bodies, digest = screen.strict.load_csv()
    assert digest == eye["csv_sha256"]
    rules = [screen.BodyRules(body, screen.LABELS, screen.CUTOFF) for body in bodies]
    blocks = [
        block for block in packing.blocks_by_intersection(rules, screen.LABELS, deadline, cap=cover.BLOCK_CAP)
        if block.literal
    ]
    fingerprint = packing.block_fingerprint(blocks)
    assert fingerprint == full["literal_block_fingerprint"]
    cliques = full["clique_library"]
    receipt = {"literal_block_fingerprint": fingerprint, "cpu_cap": CPU_CAP, "targets": []}
    for slack in (1, 2):
        local_deadline = min(deadline, process_time() + FIRST_CPU_CAP) if slack == 1 else deadline
        target = 39 + slack
        rows, columns, special = build_rows(blocks, screen.LABELS, len(bodies), cliques, slack)
        attempt = search([mask for mask, _ in rows], columns, special, local_deadline)
        chosen = attempt.pop("row_indices")
        proof = attempt.pop("proof")
        if chosen is not None:
            selected = [rows[i][1] for i in chosen if rows[i][1] is not None]
            witness = packing.selected_partition(rules, screen.LABELS, selected, True)
            assert witness is not None and len(witness["pools"]) <= target
            attempt["witness"] = witness
        if proof is not None:
            name = f"small_slack_{target}_proof.json"
            screen.write_receipt(name, {"target": target, "pivots": proof})
            attempt["proof"] = name
        receipt["targets"].append({"target": target, "candidate_rows": len(rows), **attempt})
        print(f"Explicit-slack target {target}: {attempt['status']} in {attempt['nodes']} nodes", flush=True)
        if chosen is not None:
            break
    receipt["wall_seconds"] = perf_counter() - wall_start
    receipt["cpu_seconds"] = process_time() - cpu_start
    screen.write_receipt("small_slack.json", receipt)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("controls", "eye"))
    args = parser.parse_args()
    (test if args.phase == "controls" else main)()
