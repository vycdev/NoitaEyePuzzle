"""Improve a guarded cover by exactly recombining released pools."""

import argparse
import json
import random
from time import perf_counter, process_time

import controls
import cover
import packing
import screen

CPU_CAP = 160
PER_TRIAL_CAP = 0.12
FAILED_STATE_CAP = 2_000
NEIGHBORHOOD_SIZES = (8, 12, 16, 20)
SEEDS = (63_001, 63_002, 63_003)
TRIALS_PER_SEED = 480


class Catalog:
    def __init__(self, blocks, labels, body_count):
        self.body_count = body_count
        self.blocks = sorted(blocks)
        self.labels = tuple(labels)
        self.by_tuple = {block.labels: block for block in self.blocks}
        self.by_tuple.update({(label,): packing.Block((label,), 0, True) for label in labels})
        self.every_block = (1 << len(self.blocks)) - 1
        self.inside = dict.fromkeys(labels, 0)
        self.uses_body = [0] * body_count
        self.suggestions = {label: [] for label in labels}
        for i, block in enumerate(self.blocks):
            bit = 1 << i
            for label in block.labels:
                self.inside[label] |= bit
                self.suggestions[label].append(block)
            for body in cover.bits(block.bodies):
                self.uses_body[body] |= bit

    def local(self, pools, chosen, cliques, global_deadline, trial_cap=PER_TRIAL_CAP, state_cap=FAILED_STATE_CAP):
        free = sorted(label for i in sorted(chosen) for label in pools[i].labels)
        free_set = set(free)
        fixed = [block for i, block in enumerate(pools) if i not in chosen]
        used = 0
        for block in fixed:
            assert not used & block.bodies
            used |= block.bodies

        candidates = self.every_block
        for label in self.labels:
            if label not in free_set:
                candidates &= ~self.inside[label]
        for body in cover.bits(used):
            candidates &= ~self.uses_body[body]
        free_bodies = [i for i in range(self.body_count) if not used & (1 << i)]
        remap = {
            mask: sum(1 << position for position, i in enumerate(free_bodies) if mask & (1 << i))
            for mask in range(1 << self.body_count) if not (mask & used)
        }
        eligible = (self.blocks[i] for i in cover.bits(candidates))
        incident = [packing.Block(block.labels, remap[block.bodies], True) for block in eligible]
        local_cliques = [sorted(free_set.intersection(clique)) for clique in cliques]
        subproblem = cover.Cover(incident, free, len(free_bodies), local_cliques)
        deadline = min(global_deadline, process_time() + trial_cap)
        result = subproblem.search(len(chosen) - 1, deadline, state_cap=state_cap)
        if result["status"] != "witness":
            return result["status"], None
        repaired = [self.by_tuple[block.labels] for block in result["blocks"]]
        return "witness", sorted([*fixed, *repaired])


def choose_neighborhood(catalog, pools, size, mode, rng, trial):
    indices = list(range(len(pools)))
    if mode == "random":
        chosen = {rng.choice(indices)}
    else:
        smallest = min(len(block.labels) for block in pools)
        chosen = {rng.choice([i for i, block in enumerate(pools) if len(block.labels) == smallest])}
        charged = [i for i, block in enumerate(pools) if block.bodies and i not in chosen]
        if charged and trial % 3 == 0:
            chosen.add(rng.choice(charged))
        holders = {label: i for i, block in enumerate(pools) for label in block.labels}
        body_holders = {body: i for i, block in enumerate(pools) for body in cover.bits(block.bodies)}
        while len(chosen) < size:
            active = sorted(label for i in sorted(chosen) for label in pools[i].labels)
            possible = []
            for _ in range(12):
                candidates = catalog.suggestions[rng.choice(active)]
                if not candidates:
                    continue
                proposed = rng.choice(candidates)
                required = {holders[label] for label in proposed.labels}
                required.update(body_holders[body] for body in cover.bits(proposed.bodies) if body in body_holders)
                new = required - chosen
                if not new or len(chosen) + len(new) > size:
                    continue
                overlap = sum(holders[label] in chosen for label in proposed.labels)
                quality = overlap - .4 * len(new) - .25 * packing.population(proposed.bodies)
                possible.append((quality, rng.random(), new))
            if not possible:
                break
            chosen.update(max(possible, key=lambda candidate: candidate[:2])[2])
    remaining = [i for i in indices if i not in chosen]
    chosen.update(rng.sample(remaining, size - len(chosen)))
    return chosen


def pretest():
    cases = (
        ("reserved body blocks candidate pair", [(0, 2, 0, 2, 1, 3)], False),
        ("distinct bodies allow both pairs", [(0, 0, 1, 2, 3), (0, 1, 2, 2, 3)], True),
        ("free body index is preserved through remapping", [(0, 0, 1), (0, 1), (2, 2, 3)], True),
    )
    labels = tuple(range(4))
    result = []
    for name, bodies, expected in cases:
        deadline = process_time() + 10
        tables = [screen.BodyRules(body, labels, 0) for body in bodies]
        blocks = [b for b in packing.blocks_by_intersection(tables, labels, deadline) if b.literal]
        catalog = Catalog(blocks, labels, len(bodies))
        pools = [catalog.by_tuple[key] for key in [(0, 1), (2,), (3,)]]
        outcome, repaired = catalog.local(pools, {1, 2}, [], deadline, trial_cap=2)
        exhaustive = any(
            all(controls.literal_options(body, [(0, 1), *parts], labels)[1] for body in bodies)
            for parts in controls.partitions((2, 3)) if len(parts) == 1
        )
        assert expected == exhaustive == (outcome == "witness")
        if repaired:
            assert {block.labels for block in repaired} == {(0, 1), (2, 3)}
            assert screen.make_witness(tables, [list(block.labels) for block in repaired], literal=True)
        result.append({"name": name, "joint_merge": expected, "search_status": outcome})
    screen.write_receipt("neighborhood_controls.json", {"controls": result})
    print(f"Verified {len(result)} frozen-pool controls")


def main():
    wall_start, cpu_start = perf_counter(), process_time()
    deadline = cpu_start + CPU_CAP
    initial = json.loads((screen.OUTPUT / "full_cover.json").read_text())
    verified = json.loads((screen.OUTPUT / "full_cover_verification.json").read_text())
    known_lower = verified.get("joint_pool_lower", verified["clique_pool_lower"])
    bodies, digest = screen.strict.load_csv()
    assert digest == json.loads((screen.OUTPUT / "eye.json").read_text())["csv_sha256"]
    tables = [screen.BodyRules(body, screen.LABELS, screen.CUTOFF) for body in bodies]
    blocks = [
        block for block in packing.blocks_by_intersection(tables, screen.LABELS, deadline, cap=cover.BLOCK_CAP)
        if block.literal
    ]
    assert packing.block_fingerprint(blocks) == initial["literal_block_fingerprint"]
    catalog = Catalog(blocks, screen.LABELS, len(bodies))
    pools = sorted(catalog.by_tuple[tuple(sorted(pool))] for pool in initial["witness"]["pools"])
    assert len(pools) == 45
    cliques = initial["clique_library"]
    statistics = {
        mode: {str(size): {"witness": 0, "exhausted": 0, "capped": 0} for size in NEIGHBORHOOD_SIZES}
        for mode in ("random", "expanded")
    }
    trace = [{"pools": len(pools), "time_cpu_seconds": process_time() - cpu_start}]
    status = "menu_complete"
    for seed in SEEDS:
        rng = random.Random(seed)
        for trial in range(TRIALS_PER_SEED):
            if process_time() >= deadline:
                status = "cpu_cap"
                break
            mode = "expanded" if trial % 2 else "random"
            size = NEIGHBORHOOD_SIZES[(trial // 2) % len(NEIGHBORHOOD_SIZES)]
            chosen = choose_neighborhood(catalog, pools, size, mode, rng, trial)
            outcome, new_cover = catalog.local(pools, chosen, cliques, deadline)
            statistics[mode][str(size)][outcome] += 1
            if new_cover:
                assert len(new_cover) < len(pools)
                pools = new_cover
                trace.append({
                    "pools": len(pools), "seed": seed, "trial": trial,
                    "mode": mode, "neighborhood_size": size,
                    "time_cpu_seconds": process_time() - cpu_start,
                })
                print(f"Improved full-pool witness to {len(pools)} pools", flush=True)
                if len(pools) == known_lower:
                    status = "reached_lower_bound"
                    break
        if status != "menu_complete":
            break
    witness = screen.make_witness(tables, [list(block.labels) for block in pools], literal=True)
    assert witness is not None
    screen.write_receipt("neighborhood.json", {
        "status": status, "verified_starting_lower": known_lower, "upper_bound": len(pools),
        "witness": witness, "trace": trace, "statistics": statistics,
        "cpu_cap": CPU_CAP, "per_trial_cap": PER_TRIAL_CAP, "per_trial_state_cap": FAILED_STATE_CAP,
        "wall_seconds": perf_counter() - wall_start, "cpu_seconds": process_time() - cpu_start,
    })
    print(f"Neighborhood completion: {status}, upper {len(pools)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("controls", "eye"))
    args = parser.parse_args()
    (pretest if args.phase == "controls" else main)()
