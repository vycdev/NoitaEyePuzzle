"""Bound required out-of-inventory cells, keeping no candidate shifts or text."""

import hashlib
import json
import random
import time
from itertools import permutations, product
from pathlib import Path

from coverage import FRAMES, PARTITIONS, SIZE, partition_indices
from ring_order import (
    FORWARD,
    INVENTORY,
    PLAIN_RANKS,
    SIGNS,
    distinct_walks,
    observations,
    subsets_with_capacity,
    walk_masks,
    words_for,
)
from trial import NOTE, PRIMARY_SEED, RECEIPTS, load_inputs, pin


def minimum_bad(masks, full):
    # Each bit position is one walk pair. Add 1 to its count when ineligible.
    planes = []
    for mask in masks:
        carry = full ^ mask
        for i, current in enumerate(planes):
            if not carry:
                break
            planes[i], carry = current ^ carry, current & carry
        if carry:
            planes.append(carry)

    lowest, eligible = 0, full
    for i in range(len(planes) - 1, -1, -1):
        zero_here = eligible & ~planes[i]
        if zero_here:
            eligible = zero_here
        else:
            lowest += 1 << i
    return lowest


def longest_run(masks, full):
    longest = 0
    for start in range(len(masks)):
        if len(masks) - start <= longest:
            break
        eligible = full
        for end in range(start, len(masks)):
            eligible &= masks[end]
            if not eligible:
                break
            longest = max(longest, end - start + 1)
    return longest


def encoded_cells(bodies, partition):
    return {
        name: [(i, j, c) for (i, j), c in zip(partition_indices(row, partition), row[1:])]
        for name, row in bodies.items()
    }


def literal_bounds(cells, outer, inner):
    masks = walk_masks(outer, inner)
    full = (1 << (len(outer) * len(inner))) - 1
    cache = {}
    settings_by_cell, results = [], {}
    for name, row in cells.items():
        compatible = []
        for i, j, label in row:
            key = i, j, label
            if key not in cache:
                keep = 0
                for a, first_mask in masks[0][i].items():
                    for b, second_mask in masks[1][j].items():
                        if (label - a - b) % SIZE in PLAIN_RANKS:
                            keep |= first_mask & second_mask
                cache[key] = keep
            compatible.append(cache[key])
        settings_by_cell.extend(compatible)
        results[name] = {
            "minimum_outside": minimum_bad(compatible, full),
            "longest_possible_run": longest_run(compatible, full),
        }
    return minimum_bad(settings_by_cell, full), results


def literal_bounds_scalar(cells, outer, inner):
    pooled_min = sum(map(len, cells.values()))
    minima = {name: len(row) for name, row in cells.items()}
    longest = dict.fromkeys(cells, 0)
    for clock, second in product(outer, inner):
        packet_bad = 0
        for name, row in cells.items():
            bad = run = 0
            for i, j, label in row:
                if label in FORWARD[(clock[i] + second[j]) % SIZE]:
                    run += 1
                    longest[name] = max(longest[name], run)
                else:
                    bad += 1
                    run = 0
            minima[name] = min(minima[name], bad)
            packet_bad += bad
        pooled_min = min(pooled_min, packet_bad)
    return pooled_min, {
        name: {"minimum_outside": minima[name], "longest_possible_run": longest[name]} for name in cells
    }


def matching_deficit(domains, word):
    owners = {}

    def augment(site, visited):
        for index, rank in enumerate(word):
            if rank not in domains[site] or index in visited:
                continue
            visited.add(index)
            if index not in owners or augment(owners[index], visited):
                owners[index] = site
                return True
        return False

    return sum(not augment(i, set()) for i in range(len(domains)))


def threshold_bound(costs, word):
    subsets = [(frozenset(), 0)] + subsets_with_capacity(word)
    total = 0
    max_cost = max(max(row.values()) for row in costs)
    for threshold in range(1, max_cost + 1):
        domains = [{rank for rank, cost in row.items() if cost < threshold} for row in costs]
        deficit = max(sum(domain <= letters for domain in domains) - cap for letters, cap in subsets)
        assert deficit == matching_deficit(domains, word)
        total += deficit
    return total


def arbitrary_order_bound(groups, words, inventory):
    ranks = [sorted(set(word)) for word in words]
    costs = [[dict.fromkeys(values, 0) for _ in word] for word, values in zip(words, ranks)]
    pair_bound = 0
    for (i, j), labels in groups.items():
        losses = {
            (a, b): sum((label - a - b) % SIZE not in inventory for label in labels)
            for a in ranks[0] for b in ranks[1]
        }
        pair_bound += min(losses.values())
        for a in ranks[0]:
            costs[0][i][a] += min(losses[a, b] for b in ranks[1])
        for b in ranks[1]:
            costs[1][j][b] += min(losses[a, b] for a in ranks[0])
    by_rank = [threshold_bound(site_costs, word) for site_costs, word in zip(costs, words)]
    return {"lower_bound": max(pair_bound, *by_rank), "pair_lower_bound": pair_bound, "quota_bounds": by_rank}


def verify_controls():
    assert minimum_bad([7] * 8, 7) == 0 and longest_run([7] * 8, 7) == 8
    forced = [1, 0, 1, 1, 0, 0, 1]
    assert minimum_bad(forced, 1) == 3 and longest_run(forced, 1) == 2
    quota_case = arbitrary_order_bound({(i, 0): [0] for i in range(3)}, ((0, 0, 1), (0,)), {0})
    assert quota_case == {"lower_bound": 1, "pair_lower_bound": 0, "quota_bounds": [1, 0]}
    rng = random.Random(PRIMARY_SEED)
    for _ in range(96):
        count = rng.randint(1, 83)
        full = (1 << count) - 1
        sample = [rng.getrandbits(count) for _ in range(rng.randint(1, 40))]
        candidates = [
            "".join("0" if mask & (1 << index) else "1" for mask in sample)
            for index in range(count)
        ]
        assert minimum_bad(sample, full) == min(row.count("1") for row in candidates)
        assert longest_run(sample, full) == max(len(run) for row in candidates for run in row.split("1"))

        words = ((0, 0, 1, 2), (0, 1, 2))
        groups = {
            (i, j): [rng.randrange(8) for _ in range(rng.randrange(4))]
            for i in range(4)
            for j in range(3)
        }
        inventory = set(rng.sample(range(8), 4))
        bound = arbitrary_order_bound(groups, words, inventory)["lower_bound"]
        exact = min(
            sum((c - a[i] - b[j]) % SIZE not in inventory for (i, j), labels in groups.items() for c in labels)
            for a in set(permutations(words[0]))
            for b in set(permutations(words[1]))
        )
        assert bound <= exact
    return {"hand_controls": 3, "bit_mask_controls": 96, "tiny_exhaustive_quota_controls": 96}


def main():
    started = time.perf_counter()
    protocol = NOTE.read_text(encoding="utf-8").split("### Follow-up 4", 1)[1]
    protocol = protocol.split("\n##", 1)[0].strip().encode()
    controls = verify_controls()
    eyes, _, chart, pins = load_inputs()
    chart_ranks = {glyph: rank for rank, glyph in enumerate(chart)}
    summaries = []
    for frame, prefix in FRAMES.items():
        ranks = {name: [chart_ranks[glyph] for glyph in row[prefix:]] for name, row in eyes.items()}
        for mode, partition in PARTITIONS.items():
            cells = encoded_cells(ranks, partition)
            scopes = {name: observations({name: row}, partition) for name, row in ranks.items()}
            scopes["pooled"] = observations(ranks, partition)
            for signs in SIGNS:
                words = words_for(mode, signs)
                outer, inner = (distinct_walks(word) for word in words)
                joint, individual = literal_bounds(cells, outer, inner)
                assert (joint, individual) == literal_bounds_scalar(cells, outer, inner)
                arbitrary = {
                    name: arbitrary_order_bound(groups, words, PLAIN_RANKS) for name, groups in scopes.items()
                }
                assert arbitrary["pooled"]["lower_bound"] <= joint
                assert all(arbitrary[name]["lower_bound"] <= r["minimum_outside"] for name, r in individual.items())
                summaries.append({
                    "frame": frame, "mode": mode, "signs": signs,
                    "literal_pooled_minimum": joint, "literal_bodies": individual, "arbitrary_order": arbitrary,
                })
    receipt = {
        "command": "python3 -B scripts/work/W079/robustness.py",
        "protocol_sha256": hashlib.sha256(protocol).hexdigest(),
        "script": pin(Path(__file__).resolve(), Path(__file__).read_bytes()),
        "input_pins": pins,
        "controls": controls,
        "inventory": INVENTORY,
        "summaries": summaries,
        "elapsed_seconds": time.perf_counter() - started,
    }
    path = RECEIPTS / "robustness.json"
    path.write_text(json.dumps(receipt, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    print({"controls": controls, "menu_arms": len(summaries), "elapsed_seconds": receipt["elapsed_seconds"]})


if __name__ == "__main__":
    main()
