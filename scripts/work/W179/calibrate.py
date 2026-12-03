"""Label-level carrier plants and sham arms for the frozen projection screen."""

import json
from itertools import product
from random import Random
from time import perf_counter

import numpy as np

from screen import (COORDINATES, DEPTHS, DIGITS, FORK_NODES, Geometry, LAGS,
                    LENGTHS, WIDTH, assess, atlas_mask, check_packet, dump)

SEED = 179214100
SUPPORT_CAP = 4096
PACKET_CAP = 256
ARMS = ("shared_hold", "independent_holds", "autonomous_clock", "copied_opening")
WEIGHTS = (1, 2, 4)


def trie_nodes():
    result = []
    for t in range(WIDTH):
        remaining = {i for i, size in enumerate(LENGTHS) if t < size}
        while remaining:
            i = min(remaining)
            group = [i] + [j for j in sorted(remaining - {i}) if DEPTHS[i, j] > t]
            remaining.difference_update(group)
            previous = min(j for j in range(i + 1)
                           if j == i or DEPTHS[j, i] >= t)
            result.append((t, i, group, previous))
    return result


NODES = trie_nodes()


def make_support(seed):
    rng = np.random.default_rng(seed)
    for attempt in range(1, SUPPORT_CAP + 1):
        labels = np.sort(rng.choice(125, 83, replace=False))
        digs = DIGITS[labels]
        masks = (digs[:, None] == digs[None, :]) @ np.array(WEIGHTS)
        if not all(np.any(masks == mask, axis=1).all() for mask in range(7)):
            continue
        successors = {
            int(label): [labels[masks[i] == mask].tolist() for mask in range(7)]
            for i, label in enumerate(labels)
        }
        return labels.tolist(), successors, attempt
    raise RuntimeError("support generation exhausted")


def clock(rng, probability):
    prev = rng.random() < probability
    schedule = []
    for _ in range(WIDTH):
        if rng.random() < .12:
            prev = rng.random() < probability
        schedule.append(prev)
    return schedule


def emit(labels, successors, rng, arm, pair, lag, control=None,
         solos=(.12, .12), off_clock_third=.20 / .72):
    a, b = [WEIGHTS[axis] for axis in pair]
    c = 7 - a - b
    packet = np.zeros((len(LENGTHS), WIDTH), dtype=np.int16)
    latent = np.zeros((len(LENGTHS), WIDTH, 2), dtype=bool)
    shared = clock(rng, .28)
    pulses = {}
    if arm == "shared_hold":
        pulses = {depth + lag: rng.choice(children) for depth, children in FORK_NODES}
    study_joint = control(rng, shared, pulses) if control is not None else None
    sibling_values = {}
    for t, i, group, previous in NODES:
        if not t:
            value = rng.choice(labels)
            packet[group, t] = value
            latent[group, t] = [rng.random() < .3664, rng.random() < .3664]
            continue
        before = int(packet[i, t - 1])
        seen = sibling_values.setdefault((t, previous), set())
        if arm == "copied_opening":
            available = [value for value in labels if value != before and value not in seen]
        else:
            if arm == "independent_holds":
                x, y = [rng.random() < .3664 if rng.random() < .12 else bool(v)
                        for v in latent[i, t - 1]]
                latent[group, t] = [x, y]
                third = .20 / (1 - .3664 ** 2)
            else:
                joint = shared[t] ^ (i in pulses.get(t, ()))
                if study_joint is not None:
                    joint = study_joint(i, t)
                solo = rng.random()
                x, y = joint or solo < solos[0], joint or solos[0] <= solo < sum(solos)
                third = off_clock_third
            z = not (x and y) and rng.random() < third
            mask = a * x + b * y + c * z
            available = [value for value in successors[before][mask] if value not in seen]
        if not available:
            return None
        value = rng.choice(available)
        seen.add(value)
        packet[group, t] = value
    if len({v for row, n in zip(packet, LENGTHS) for v in row[:n]}) != 83:
        return None
    return packet


def make_packet(labels, successors, seed, arm, pair, lag, control=None,
                solos=(.12, .12), off_clock_third=.20 / .72):
    rng = Random(seed)
    for attempt in range(1, PACKET_CAP + 1):
        packet = emit(labels, successors, rng, arm, pair, lag, control, solos, off_clock_third)
        if packet is not None:
            check_packet(packet)
            return packet, attempt
    raise RuntimeError(f"carrier generation exhausted for {arm}: {(pair, lag)}")


def main():
    start = perf_counter()
    geometry = Geometry(atlas_mask())
    stats = {arm: [] for arm in ARMS}
    for case, (pair, lag) in enumerate(product(COORDINATES, LAGS)):
        base = np.random.SeedSequence([SEED, case])
        support_seed, *seeds = base.spawn(1 + 2 * len(ARMS))
        labels, successors, attempts = make_support(support_seed)
        for arm_index, arm in enumerate(ARMS):
            plant_seed = int(seeds[2 * arm_index].generate_state(1, dtype=np.uint64)[0])
            packet, retries = make_packet(labels, successors, plant_seed, arm, pair, int(lag))
            result = assess(packet, geometry, seeds[2 * arm_index + 1])
            expected = [axis + 1 for axis in pair]
            result["case"] = case
            result["design_pair"] = expected
            result["design_lag"] = int(lag)
            result["target_exact"] = result["pair"] == expected and result["lag"] == lag
            result["target_exact"] = bool(result["target_exact"])
            result["carrier_seed"] = plant_seed
            result["support_attempts"] = attempts
            result["packet_attempts"] = retries
            margin_counts = sum(
                (DIGITS[packet[i, rows]] == DIGITS[packet[i, rows - 1]]).sum(axis=0)
                for i, rows in enumerate(geometry.excess_rows)
            )
            result["margin_rates"] = (margin_counts / geometry.excess_n.sum()).tolist()
            stats[arm].append(result)
    summary = {}
    for arm, results in stats.items():
        counts = {
            "exact_nominees": sum(r["target_exact"] for r in results),
            "pre_tail_passes": sum(r["pre_tail_pass"] for r in results),
            "full_passes": sum(r["screen_pass"] for r in results),
            "exact_full_passes": sum(r["target_exact"] and r["screen_pass"] for r in results),
        }
        summary[arm] = counts
    power = (summary[ARMS[0]]["exact_full_passes"] >= 18
             and all(summary[arm]["full_passes"] <= 2 for arm in ARMS[1:]))
    result = {"power_pass": power, "summary": summary, "cases": stats,
              "seconds": perf_counter() - start}
    dump("calibration.json", result)
    print(json.dumps({key: value for key, value in result.items() if key != "cases"}, indent=2))


if __name__ == "__main__":
    main()
