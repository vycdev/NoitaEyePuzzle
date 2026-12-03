"""Verify the tight clique lower target as ordinary exact cover."""

import argparse
import json
from time import perf_counter, process_time

import controls
import cover
import packing
import screen
import verify
import verify_packing

CPU_CAP = 70
STATE_CAP = 150_000


def saturated_rows(blocks, labels, body_count, cliques):
    largest = max(map(len, cliques))
    memberships = [set(clique) for clique in cliques]
    widths = [largest - len(clique) for clique in cliques]
    label_ceiling = max(labels) + 1
    result = []
    singles = [packing.Block((label,), 0, True) for label in labels]
    for block in sorted([*blocks, *singles], reverse=True):
        body_uses = packing.population(block.bodies)
        slots = [1 + body_uses - len(set(block.labels) & clique) for clique in memberships]
        assert all(cost >= 0 for cost in slots)
        if all(cost <= spare for cost, spare in zip(slots, widths)):
            result.append((block.label_mask | (block.bodies << label_ceiling), block))
    columns = cover.label_mask(labels) | (((1 << body_count) - 1) << label_ceiling)
    return result, columns


def exact_cover(rows, columns, deadline):
    domains = {column: 0 for column in cover.bits(columns)}
    for i, row in enumerate(rows):
        for column in cover.bits(row):
            domains[column] |= 1 << i
    dead = set()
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
        choices = min((available & domains[column] for column in cover.bits(left)), key=packing.population)
        for i in cover.bits(choices):
            selected = rows[i]
            remaining = available
            for column in cover.bits(selected):
                remaining &= ~domains[column]
            answer = solve(left ^ selected, remaining)
            if answer is not None:
                return (i, *answer)
        dead.add(left)
        return None

    try:
        witness = solve(columns, (1 << len(rows)) - 1)
    except TimeoutError:
        return {"status": "capped", "nodes": nodes, "dead_column_states": len(dead)}
    return {
        "status": "exhausted" if witness is None else "witness",
        "nodes": nodes, "dead_column_states": len(dead), "witness_row_indices": witness,
    }


def test():
    cases = (
        ("one affordable pair", [(0, 0, 1, 1, 2)], True),
        ("all pairs have multiple faults", [(0, 0, 0, 1, 1, 1, 2, 2, 2)], False),
    )
    labels = (0, 1, 2)
    results = []
    for name, bodies, expected in cases:
        deadline = process_time() + 10
        lists = [list(body) for body in bodies]
        assert len(verify.position_faults(lists[0], 0)) == 3
        blocks = [block for block in verify_packing.physical_blocks(lists, 0, labels, deadline) if block.literal]
        rows, columns = saturated_rows(blocks, labels, len(bodies), [labels])
        result = exact_cover([mask for mask, _ in rows], columns, deadline)
        exhaustive = any(
            len(pools) <= 2 and all(controls.literal_options(body, pools, labels)[1] for body in bodies)
            for pools in controls.partitions(labels)
        )
        assert expected == exhaustive == (result["status"] == "witness")
        results.append({"name": name, "exact_cover_status": result["status"]})
    screen.write_receipt("saturated_controls.json", {"controls": results})
    print(f"Verified {len(results)} saturated target controls")


def main():
    wall_start, cpu_start = perf_counter(), process_time()
    deadline = cpu_start + CPU_CAP
    full = json.loads((screen.OUTPUT / "full_cover.json").read_text())
    verified = json.loads((screen.OUTPUT / "full_cover_verification.json").read_text())
    eye = json.loads((screen.OUTPUT / "eye.json").read_text())
    bodies, _ = verify.physical_bodies(verify.INPUT.read_bytes())
    assert [verify.digest(bytes(body)) for body in bodies] == eye["body_sha256"]
    cliques = full["clique_library"]
    target = len(cliques[0]) - len(bodies)
    assert target == 39 == verified["clique_pool_lower"]
    assert any(trial["target"] == target and trial["status"] == "exhausted" for trial in full["targets"])
    cutoff = eye["cutoff"]
    record = {"target": target, "cpu_cap": CPU_CAP, "state_cap": STATE_CAP}
    try:
        blocks = [
            block for block in verify_packing.physical_blocks(bodies, cutoff, screen.LABELS, deadline)
            if block.literal
        ]
    except TimeoutError:
        record["status"] = "capped_block_enumeration"
    else:
        fingerprint = packing.block_fingerprint(blocks)
        assert fingerprint == full["literal_block_fingerprint"] == verified["literal_block_fingerprint"]
        rows, columns = saturated_rows(blocks, screen.LABELS, len(bodies), cliques)
        result = exact_cover([mask for mask, _ in rows], columns, deadline)
        record.update({
            "literal_blocks": len(blocks), "literal_block_fingerprint": fingerprint,
            "verified_cliques": len(cliques), "columns": packing.population(columns),
            "candidate_rows": len(rows), **result,
        })
        if result["status"] == "exhausted":
            record["verified_lower"] = target + 1
        elif result["status"] == "witness":
            record["conflicting_cover"] = [rows[index][1] for index in result["witness_row_indices"]]
    record["wall_seconds"] = perf_counter() - wall_start
    record["cpu_seconds"] = process_time() - cpu_start
    screen.write_receipt("saturated_verification.json", record)
    print(f"Saturated exact-cover replay at {target}: {record['status']}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("controls", "eye"))
    args = parser.parse_args()
    (test if args.phase == "controls" else main)()
