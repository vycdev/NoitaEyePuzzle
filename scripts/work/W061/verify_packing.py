"""Reproduce the clique packing from physical positions and forward states."""

import argparse
import json
from itertools import combinations
from time import perf_counter, process_time

import controls
import packing
import screen
import verify


def block_profile(bodies, faults, cutoff, block):
    pairs = list(combinations(block, 2))
    body_mask = 0
    literal = True
    for i, body in enumerate(bodies):
        windows = [window for pair in pairs for window in faults[i].get(pair, ())]
        if not windows:
            continue
        left = max(window[0] for window in windows)
        right = min(window[1] for window in windows)
        missing = {window[2] for window in windows}
        if left >= right or len(missing) != 1:
            return None
        body_mask |= 1 << i
        label = missing.pop()
        guarded = verify.guarded_pairs(body, cutoff, [block])
        literal &= any(verify.literal_pass(body, cutoff, guarded, (label, gap)) for gap in range(left + 1, right + 1))
    return packing.Block(block, body_mask, literal)


def physical_blocks(bodies, cutoff, labels, deadline):
    faults = [verify.position_faults(body, cutoff) for body in bodies]
    neighbors = {label: set() for label in labels}
    for a, b in combinations(sorted(labels), 2):
        if all(len(row.get((a, b), ())) < 2 for row in faults):
            neighbors[b].add(a)
    blocks = []

    def descend(block, candidates):
        for label in sorted(candidates, reverse=True):
            if process_time() >= deadline or len(blocks) >= packing.STATE_CAP:
                raise TimeoutError
            larger = (label, *block)
            if block:
                profile = block_profile(bodies, faults, cutoff, larger)
                if profile is None:
                    continue
                blocks.append(profile)
            descend(larger, candidates & neighbors[label])

    descend((), set(labels))
    return blocks


def forward_maximum(blocks, body_count, deadline):
    """Keep (used bodies, used labels) states in increasing body-mask order."""
    levels = [{} for _ in range(1 << body_count)]
    levels[0][0] = 0
    states = 1
    best = (0, 0)
    candidates = [(block.bodies, block.label_mask, block.savings) for block in blocks]
    for used, states_at_level in enumerate(levels):
        remaining = [(mask, labels, savings) for mask, labels, savings in candidates if not used & mask]
        for occupied, gain in states_at_level.items():
            if process_time() >= deadline or states > packing.STATE_CAP:
                raise TimeoutError
            best = max(best, (gain, -packing.population(used)))
            for mask, labels, savings in remaining:
                if occupied & labels:
                    continue
                target = levels[used | mask]
                union = occupied | labels
                if union not in target:
                    states += 1
                    target[union] = gain + savings
                elif gain + savings > target[union]:
                    target[union] = gain + savings
    return best[0], -best[1], states


def small_controls():
    deadline = process_time() + 30
    ideal = (0, 1, 2) * 3
    cases = (
        ("triangle restored by two distinct bodies",
         [ideal[:4] + ideal[5:], ideal[:3] + ideal[4:]], (0, 1, 2), None, 2),
        ("competing independent blocks in one body",
         [(0, 2, 0, 2, 1, 3, 4, 5)], tuple(range(6)), {(0, 1), (2, 3)}, 1),
    )
    results = []
    for name, words, labels, allowed, expected in cases:
        tables = [screen.BodyRules(word, labels, 0) for word in words]
        primary = packing.blocks_by_intersection(tables, labels, deadline)
        reference = physical_blocks([list(word) for word in words], 0, labels, deadline)
        assert sorted(primary) == sorted(reference)
        if allowed:
            primary = [block for block in primary if block.labels in allowed]
        assert all(block.bodies for block in primary)
        for literal in (False, True):
            best = 0
            for pools in controls.partitions(labels):
                if allowed and any(pool not in allowed for pool in pools if len(pool) > 1):
                    continue
                if all(controls.literal_options(word, pools, labels)[literal] for word in words):
                    best = max(best, len(labels) - len(pools))
            candidates = [b for b in primary if not literal or b.literal]
            got = packing.packing(candidates, len(words), deadline)
            independent = forward_maximum(candidates, len(words), deadline)
            assert best == expected == got["savings"] == independent[0]
            assert got["minimum_bodies"] == independent[1]
        results.append({"name": name, "best_savings": expected})

    first = packing.Block((0, 1), 1, True)
    collisions = (
        ("body conflict", packing.Block((2, 3), 1, True), 1),
        ("label conflict", packing.Block((0, 2), 2, True), 2),
    )
    for name, second, upper in collisions:
        candidates = [first, second]
        got = packing.packing(candidates, 2, deadline)
        assert got["body_only_upper"] == upper and got["savings"] == 1
        assert forward_maximum(candidates, 2, deadline)[:2] == (1, 1)
        results.append({"name": name, "best_savings": 1, "body_only_upper": upper})
    return results


def replay_primary_witness(bodies, faults, cutoff, clique, arm, literal):
    pools = arm["witness"]["pools"]
    insertions = arm["witness"]["insertions"]
    assert sorted(label for pool in pools for label in pool) == clique
    assert len(clique) - len(pools) == arm["savings"]
    assert sum(option is not None for option in insertions) == arm["minimum_bodies"]
    for body, table, option in zip(bodies, faults, insertions):
        if literal:
            pairs = verify.guarded_pairs(body, cutoff, pools)
        else:
            pairs = [set(pair) for pool in pools for pair in combinations(sorted(pool), 2) if pair in table]
        assert verify.literal_pass(body, cutoff, pairs, option)


def replay_eye(certificate_only=False):
    wall_start, cpu_start = perf_counter(), process_time()
    deadline = cpu_start + packing.CPU_CAP
    primary = json.loads((screen.OUTPUT / "clique_packing.json").read_text())
    eye = json.loads((screen.OUTPUT / "eye.json").read_text())
    bodies, _ = verify.physical_bodies(verify.INPUT.read_bytes())
    assert [verify.digest(bytes(body)) for body in bodies] == eye["body_sha256"]
    clique = primary["clique"]
    assert clique == eye["clique"]
    cutoff = eye["cutoff"]
    receipt = {"arms": {}, "state_cap": packing.STATE_CAP, "cpu_cap": packing.CPU_CAP}
    try:
        blocks = physical_blocks(bodies, cutoff, clique, deadline)
        assert all(block.bodies for block in blocks)
        receipt["block_fingerprint"] = packing.block_fingerprint(blocks)
        if "block_fingerprint" in primary:
            assert receipt["block_fingerprint"] == primary["block_fingerprint"]
        faults = [verify.position_faults(body, cutoff) for body in bodies]
        for name in ("implications", "literal"):
            eligible = [block for block in blocks if name == "implications" or block.literal]
            if certificate_only:
                # Disjoint selected blocks cannot spend a body twice.
                assert all(block.savings <= packing.population(block.bodies) for block in eligible)
                arm = primary["arms"][name]
                best, spent, states = arm["savings"], arm["minimum_bodies"], 0
                assert best == spent == len(bodies)
            else:
                best, spent, states = forward_maximum(eligible, len(bodies), deadline)
            if name in primary["arms"]:
                arm = primary["arms"][name]
                assert (best, spent) == (arm["savings"], arm["minimum_bodies"])
                replay_primary_witness(bodies, faults, cutoff, clique, arm, literal=name == "literal")
            receipt["arms"][name] = {
                "savings": best, "minimum_bodies": spent,
                "independent_states": states, "clique_pool_minimum": len(clique) - best,
            }
    except TimeoutError:
        receipt["status"] = "capped"
    else:
        receipt["status"] = "complete"
    receipt["wall_seconds"] = perf_counter() - wall_start
    receipt["cpu_seconds"] = process_time() - cpu_start
    filename = "clique_packing_certificate.json" if certificate_only else "clique_packing_verification.json"
    screen.write_receipt(filename, receipt)
    print(f"Physical clique packing replay {receipt['status']}: " + str({
        name: arm["clique_pool_minimum"] for name, arm in receipt["arms"].items()
    }))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("controls", "eye", "certificate"))
    args = parser.parse_args()
    if args.phase == "controls":
        started = perf_counter()
        passed = small_controls()
        screen.write_receipt("packing_controls.json", {"controls": passed, "wall_seconds": perf_counter() - started})
        print(f"Passed {len(passed)} packing controls")
    else:
        replay_eye(certificate_only=args.phase == "certificate")
