"""Reproduce the observed pooled calls and exact two-fork rotation floor."""

import json
from fractions import Fraction
from statistics import median
from time import perf_counter

from audit import AXES, intervals, mask_from_values, scalar_geometry, scalar_score
from orbit import body_patterns, histogram
from replicate import CONFIRM_SEED, DISCOVERY_SEED, MECHANISMS, carrier_packet
from screen import LENGTHS, OUT, dump


def exact_floor(bits, retained, windows, pair, lag):
    a, b = AXES[pair]
    required = (1 << a) | (1 << b)
    centers = {t for _, _, t in windows[1][lag]}
    assert len(centers) == 1
    center = centers.pop()
    patterns = [
        body_patterns([v & required == required for v in bits[i]],
                      (center - 1, center, center + 1), retained[i])
        for i in range(6, 9)
    ]
    dist = histogram(patterns)
    return Fraction(dist.get(-4, 0), sum(dist.values()))


def replay(filename, seed):
    receipt = json.loads((OUT / filename).read_text())
    masks = intervals()
    cohorts, packets = 0, 0
    probabilities = []
    for arm_i, arm in enumerate(MECHANISMS):
        for original in receipt["cohorts"][arm]:
            if not original.get("full_pass"):
                continue
            stages = len(original["full_pass"])
            case = original["case"]
            intended_axes = tuple(original["target_pair"])
            lag = original["target_lag"]
            bodies = []
            scores = []
            for block in range(stages):
                packet, _, _ = carrier_packet(seed, case, arm_i, block, intended_axes, lag)
                rows = [row[:n].tolist() for row, n in zip(packet, LENGTHS)]
                _, _, retained, windows = scalar_geometry(rows, masks)
                bits = mask_from_values(rows)
                scores.append(scalar_score(bits, retained, windows))
                bodies.append((bits, retained, windows))
            choice, k, train, *_ = scores[0]
            assert original["nominee"] == [choice, k + 1]
            assert original["target_exact"] == (AXES[choice] == intended_axes and k + 1 == lag)
            for n in range(1, stages + 1):
                mean = sum(s[5][1][choice][k] for s in scores[:n]) / n
                excess = sum(s[6][1][choice] for s in scores[:n]) / n
                cleared = train and mean < 0 and excess > 0
                assert mean == Fraction(original["pooled_held_contrast"][n - 1])
                assert excess == Fraction(original["pooled_held_excess"][n - 1])
                assert cleared == original["pre_tail_pass"][n - 1]
                suffix = original["suffix_exceedances"][n - 1]
                rotation = original["rotation_exceedances"][n - 1]
                assert original["full_pass"][n - 1] == (cleared and max(suffix, rotation) <= 19)
            if arm == "shared_hold" and stages >= 2:
                probs = [exact_floor(*body, choice, k) for body in bodies[:2]]
                probabilities.append((probs[0], probs[0] * probs[1]))
            packets += stages
            cohorts += 1
    return {
        "cohorts": cohorts, "carrier_packets": packets,
        "raw_floor_probabilities": [[str(v) for v in row] for row in probabilities],
        "median_raw_floor_one_and_two": [float(median(col)) for col in zip(*probabilities)],
    }


def main():
    start = perf_counter()
    data = {
        name: replay(f"replicate_{name}_batched.json", seed)
        for name, seed in (("discovery", DISCOVERY_SEED), ("confirmation", CONFIRM_SEED))
    }
    data["seconds"] = perf_counter() - start
    dump("replicate_audit.json", data)
    print(json.dumps({arm: {k: v for k, v in data[arm].items() if k != "raw_floor_probabilities"}
                      for arm in ("discovery", "confirmation")}))


if __name__ == "__main__":
    main()
