"""Replay explicit-slack witnesses or verify a compact exact-cover contradiction."""

import json
from itertools import combinations
from time import perf_counter, process_time

import cover
import packing
import screen
import verify

CPU_CAP = 20


def verify_proof(proof, blocks, cliques, body_count, deadline):
    """Check all allowed descendants of every reached residual proof state."""
    labels = len(screen.LABELS)
    slack_count = proof["target"] - (len(cliques[0]) - body_count)
    body_columns = set(range(labels, labels + body_count))
    slack_columns = set(range(labels + body_count, labels + body_count + slack_count))
    domains = {index: [] for index in range(labels + body_count + slack_count)}
    for label in screen.LABELS:
        blocks.append(packing.Block((label,), 0, True))
    max_clique = set(cliques[0])
    clique_sets = [set(clique) for clique in cliques]

    def add(row):
        mask = sum(1 << column for column in row)
        for column in row:
            domains[column].append(mask)

    for block in blocks:
        body_rows = {label + labels for label in cover.bits(block.bodies)}
        block_labels = set(block.labels)
        if any(1 + len(body_rows) - len(block_labels & clique) > len(max_clique) - len(clique) + slack_count
               for clique in clique_sets):
            continue
        debt = 1 + len(body_rows) - len(block_labels & max_clique)
        assert debt >= 0
        for supply in combinations(sorted(slack_columns), debt):
            add(block_labels | body_rows | set(supply))
    for slack in slack_columns:
        add({slack})
        for body in body_columns:
            add({slack, body})

    mapping = {int(state, 16): pivot for state, pivot in proof["pivots"]}
    assert len(mapping) == len(proof["pivots"]) <= 10_000 and 0 not in mapping
    done = set()

    def check(left):
        if process_time() >= deadline:
            raise TimeoutError
        if left in done:
            return
        assert left in mapping and left != 0
        pivot = mapping[left]
        assert left & (1 << pivot)
        for row in domains[pivot]:
            if left & row == row:
                check(left ^ row)
        done.add(left)

    check((1 << len(domains)) - 1)
    return len(done)


def main():
    wall_start, cpu_start = perf_counter(), process_time()
    deadline = cpu_start + CPU_CAP
    run = json.loads((screen.OUTPUT / "small_slack.json").read_text())
    eye = json.loads((screen.OUTPUT / "eye.json").read_text())
    bodies, _ = verify.physical_bodies(verify.INPUT.read_bytes())
    assert [verify.digest(bytes(body)) for body in bodies] == eye["body_sha256"]
    cutoff = eye["cutoff"]
    results = []
    for trial in run["targets"]:
        result = {"target": trial["target"], "primary_status": trial["status"], "replay": "no_certificate"}
        if "witness" in trial:
            witness = trial["witness"]
            pools = witness["pools"]
            assert sorted(label for pool in pools for label in pool) == list(screen.LABELS)
            assert len(pools) <= trial["target"] and len(witness["insertions"]) == len(bodies)
            for body, insertion in zip(bodies, witness["insertions"]):
                allowed = verify.guarded_pairs(body, cutoff, pools)
                assert insertion is None or insertion[0] in screen.LABELS
                assert verify.literal_pass(body, cutoff, allowed, insertion)
            result.update({"replay": "witness", "verified_upper": len(pools)})
        if "proof" in trial:
            proof = json.loads((screen.OUTPUT / trial["proof"]).read_text())
            assert proof["target"] == trial["target"] and trial["status"] == "exhausted"
            tables = [screen.BodyRules(body, screen.LABELS, cutoff) for body in bodies]
            try:
                blocks = [
                    block for block in packing.blocks_by_intersection(tables, screen.LABELS, deadline, cap=cover.BLOCK_CAP)
                    if block.literal
                ]
                prior = json.loads((screen.OUTPUT / "full_cover_verification.json").read_text())
                assert packing.block_fingerprint(blocks) == prior["literal_block_fingerprint"] == run["literal_block_fingerprint"]
                full = json.loads((screen.OUTPUT / "full_cover.json").read_text())
                verified = verify_proof(proof, blocks, full["clique_library"], len(bodies), deadline)
            except TimeoutError:
                result["replay"] = "capped"
            else:
                result.update({"replay": "exhausted", "verified_lower": trial["target"] + 1, "verified_states": verified})
        results.append(result)
    screen.write_receipt("small_slack_verification.json", {
        "targets": results, "cpu_cap": CPU_CAP,
        "wall_seconds": perf_counter() - wall_start, "cpu_seconds": process_time() - cpu_start,
    })
    print("Explicit-slack replay: " + str({x["target"]: x["replay"] for x in results}))


if __name__ == "__main__":
    main()
