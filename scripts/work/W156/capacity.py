"""Verify rank-space capacity cuts for the remaining support-only settings."""

import json
import time
from itertools import combinations, permutations, product

import global_support
import projective
import replay
import support
import trial


P = 83


def bit_count(bits):
    return bin(bits).count("1")


def domains(groups, allowed, size=P):
    full = (1 << size) - 1
    translates = [sum(1 << ((rank + t) % size) for rank in allowed) for t in range(size)]
    result = []
    for symbol in range(size):
        mask = full
        for t in groups.get(symbol, ()):
            mask &= translates[t]
        result.append(mask)
    return result


def cut_masks(complete_domains, size):
    full = (1 << size) - 1
    masks = {
        sum(1 << ((a + offset) % size) for offset in range(width))
        for a, width in product(range(size), range(1, size))
    }
    proper = sorted(set(complete_domains) - {0, full})
    masks.update(proper)
    for a, b in combinations(proper, 2):
        masks.add(a | b)
    for a, b, c in combinations(proper, 3):
        masks.add(a | b | c)
    masks.discard(full)
    return sorted(masks)


def strongest(complete_domains, size):
    assert 0 not in complete_domains and len(complete_domains) == size
    masks = cut_masks(complete_domains, size)
    best = None
    for cut in masks:
        capacity = bit_count(cut)
        demand = sum(domain & ~cut == 0 for domain in complete_domains)
        deficit = demand - capacity
        if deficit > 0 and (best is None or (deficit, -capacity, -cut) > best):
            best = deficit, -capacity, -cut
    if best is None:
        return None, len(masks)
    deficit, _, neg_mask = best
    cut = -neg_mask
    return {"deficit": deficit, "rank_set": [r for r in range(size) if cut >> r & 1],
            "confined_labels": [z for z, domain in enumerate(complete_domains) if not domain & ~cut]}, len(masks)


def physical_recount(groups, allowed, witness, size):
    allowed = set(allowed)
    cut = set(witness["rank_set"])
    confined = []
    for label in range(size):
        legal = {r for r in range(size) if all((r - t) % size in allowed for t in groups.get(label, ()))}
        assert legal
        if legal <= cut:
            confined.append(label)
    assert confined == witness["confined_labels"]
    assert len(confined) - len(cut) == witness["deficit"] > 0


def small_control():
    permutations_4 = list(permutations(range(4)))
    checked, rejected = 0, 0
    for masks in product(range(1, 16), repeat=4):
        possible = any(all(mask >> col & 1 for mask, col in zip(masks, perm)) for perm in permutations_4)
        witness, _ = strongest(masks, 4)
        if witness is not None:
            assert not possible
            rejected += 1
        checked += 1
    assert strongest([3, 3, 3, 31, 31], 5)[0]["deficit"] == 1
    return {"assignments": checked, "rejected": rejected}


def plant_check(plants):
    checked = 0
    for record in plants:
        if record["frame_phase"]:
            continue
        origin, slope = record["origin"], record["slope"]
        ranks, physical, frames, directions, allowed = global_support.build_plant(
            record["seed"], origin, slope, False
        )
        for lane, d in enumerate(directions):
            step = (1, slope)[lane]
            grouped = global_support.collect(ranks, frames, origin, step, False, d)
            assert grouped == global_support.independently_collect(physical, frames, origin, step, False, d)
            assert strongest(domains(grouped, allowed), P)[0] is None
            checked += 1
    return checked


def main():
    started = trial.utc()
    timer = time.perf_counter()
    tiny = small_control()
    global_result = json.loads((trial.RESULTS / "global_support.json").read_text(encoding="utf-8"))
    planted = plant_check(global_result["planted"])
    primary = json.loads((trial.RESULTS / "trial.json").read_text(encoding="utf-8"))
    csv_bytes, json_bytes = trial.CSV.read_bytes(), trial.JSON.read_bytes()
    for path, data in ((trial.CSV, csv_bytes), (trial.JSON, json_bytes)):
        assert trial.digest(data) == primary["inputs_sha256"][str(path.relative_to(trial.ROOT))]
    sequences = trial.read_eye(csv_bytes)
    physical = replay.read_physical(csv_bytes, json_bytes)
    chart = primary["chart"]
    ranks = {name: [chart.index(x) for x in values[1:]] for name, values in sequences.items()}
    physical_ranks = {
        name: [chart.index(slot["value"]) for slot in slots[1:]]
        for name, (_, slots, _) in physical.items()
    }
    frames = {name: values[0] for name, values in sequences.items()}
    allowed = tuple(sorted(trial.ALPHABET.index(x) for x in support.SUPPORTS[1]))
    results = []
    for reference in global_result["eye"]:
        origin, slope = reference["origin"], reference["slope"]
        if reference["frame_phase"]:
            continue
        possible = ({}, {})
        for lane, direction in product(range(2), range(84)):
            step = (1, slope)[lane]
            grouped = global_support.collect(ranks, frames, origin, step, False, direction)
            allowed_sets = domains(grouped, allowed)
            if 0 not in allowed_sets:
                witness, count = strongest(allowed_sets, P)
                if witness:
                    physical_groups = global_support.independently_collect(
                        physical_ranks, frames, origin, step, False, direction
                    )
                    physical_recount(physical_groups, allowed, witness, P)
                possible[lane][direction] = {"witness": witness, "cut_masks": count}
        pairs = sorted((a, b) for a, b in product(*possible) if a != b)
        assert len(pairs) == reference["support"][1]["histogram_any"].get("0", 0)
        compatible = [pair for pair in pairs if all(possible[lane][d]["witness"] is None
                                                    for lane, d in enumerate(pair))]
        results.append({"origin": origin, "slope": slope, "tested_pairs": pairs,
                        "remaining": compatible, "lane_evidence": possible})
    receipt = {
        "started_utc": started, "complete_utc": trial.utc(),
        "runtime_seconds": time.perf_counter() - timer,
        "command": "python3 -B scripts/work/W156/capacity.py",
        "tiny_controls": tiny, "supplied_lanes": planted, "eye": results,
    }
    assert sum(len(row["tested_pairs"]) for row in results) == 24
    trial.save_json(trial.RESULTS / "capacity.json", receipt)
    print(json.dumps({key: value for key, value in receipt.items() if key != "eye"}, indent=2))
    for row in results:
        print(row["origin"], row["slope"], len(row["tested_pairs"]), len(row["remaining"]))


if __name__ == "__main__":
    main()
