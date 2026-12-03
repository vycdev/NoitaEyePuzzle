"""Use the exact three-body held-out orbit to resolve tail discreteness."""

import json
import math
from collections import Counter
from fractions import Fraction
from itertools import product
from time import perf_counter

import numpy as np

from audit import physical
from calibrate import ARMS, SEED, make_packet, make_support
from screen import (COORDINATES, Geometry, OUT, Scores, atlas_mask, dump, pack, rotate,
                    suffix_permutations, traces)

DRAWS = 4095
ORBIT_SEED = 179214102
PATTERNS = tuple(product((False, True), repeat=3))


def numerator(a, b, c):
    agree = [3 if x == y == z else 1 for x, y, z in zip(a, b, c)]
    return 2 * agree[1] - agree[0] - agree[2]


def body_patterns(joint, times, rows):
    """One three-bit pattern per circular offset, keeping excluded rows fixed."""
    location = {t: i for i, t in enumerate(rows)}
    return [
        tuple(bool(joint[rows[(location[t] - shift) % len(rows)]] if t in location
                   else joint[t]) for t in times)
        for shift in range(len(rows))
    ]


def histogram(pattern_sets):
    out = Counter()
    for (x, nx), (y, ny), (z, nz) in product(*(Counter(p).items() for p in pattern_sets)):
        out[numerator(x, y, z)] += nx * ny * nz
    return dict(sorted(out.items()))


def orbit(bits, geo, nominated):
    cells = []
    for pair, (a, b) in enumerate(COORDINATES):
        joint = bits[0, :, :, a] & bits[0, :, :, b]
        for lag, eligible in enumerate(geo.windows[1]):
            assert [(i, j) for i, j, _ in eligible] == [(6, 7), (6, 8), (7, 8)]
            anchors = {t for _, _, t in eligible}
            assert len(anchors) == 1
            t = anchors.pop()
            sets = [body_patterns(joint[i], (t - 1, t, t + 1), geo.excess_rows[i])
                    for i in range(6, 9)]
            frequencies = histogram(sets)
            assert sum(frequencies.values()) == math.prod(map(len, sets))
            if (pair, lag) == nominated:
                # Direct offset products via pairwise comparisons avoid the compressed
                # three-pattern identity used by the histogram route.
                explicit = Counter()
                for x, y, z in product(*sets):
                    delta = sum(
                        weight * (left[t] == right[t])
                        for t, weight in enumerate((-1, 2, -1))
                        for left, right in ((x, y), (x, z), (y, z))
                    )
                    explicit[delta] += 1
                assert explicit == frequencies
            cells.append(frequencies)
    return cells


def selected_training_frequencies(scores):
    cell = scores.pair * 8 + scores.lag
    return np.bincount(cell[scores.train_ok], minlength=24)


def suffix_held_frequencies(scores, threshold):
    comparison = (scores.scaled[1] < 0) & (scores.scaled[1] <= threshold)
    positive = scores.excess_num[1] > 0
    return (comparison & positive[..., None]).sum(axis=0).reshape(24)


def exact_held_frequencies(orbit_cells, scores, threshold):
    eligible_pair = scores.excess_num[1][0] > 0
    return [
        Fraction(sum(n for val, n in freq.items() if val <= threshold and val < 0),
                 sum(freq.values())) if eligible_pair[i // 8] else Fraction()
        for i, freq in enumerate(orbit_cells)
    ]


def paired(scores, threshold):
    return int(np.count_nonzero(scores.eligible & (scores.held_score <= threshold)))


def wilson(hits, n):
    p = hits / n
    q = 1.959963984540054 ** 2 / n
    center = (p + q / 2) / (1 + q)
    spread = math.sqrt(q * p * (1 - p) + q ** 2 / 4) / (1 + q)
    return center - spread, center + spread


def assess(case, packet, geo):
    bits = traces(packet[None])
    real = Scores(bits, geo)
    pair, lag = int(real.pair[0]), int(real.lag[0])
    cells = orbit(bits, geo, (pair, lag))
    window = cells[8 * pair + lag]
    d_obs = int(real.held_score[0])
    assert geo.scales[1] == 6
    optimistic = -4
    extremes = {
        "attainable_numerators": sorted({numerator(*xs) for xs in product(PATTERNS, repeat=3)}),
        "nominated_orbit": window,
        "raw_exact_at_observed": sum(n for v, n in window.items() if v <= d_obs) / sum(window.values()),
        "raw_exact_at_max_drop": window.get(optimistic, 0) / sum(window.values()),
    }
    if case == 24:
        held_contributions = []
        for i in range(6, 9):
            n = int(geo.excess_n[i])
            h_a, h_b = (int(real.margins[0, i, a]) for a in COORDINATES[pair])
            observed = int(real.joints[0, i, pair])
            residual = observed - Fraction(h_a * h_b, n)
            held_contributions.append((observed, [h_a, h_b], n, float(residual / n)))
        return {"actual": real.summary(geo), "geometry": extremes,
                "held_body_contributions": held_contributions}

    seed_suffix, seed_rotate = np.random.SeedSequence([ORBIT_SEED, case]).spawn(2)
    permutations, attempts = suffix_permutations(packet, geo, np.random.default_rng(seed_suffix),
                                                 DRAWS)
    rotations, _ = rotate(bits[0], geo, np.random.default_rng(seed_rotate), DRAWS)
    suffix_score = Scores(traces(permutations), geo)
    rotation_score = Scores(rotations, geo)
    suffix_train = selected_training_frequencies(suffix_score)
    rotation_train = selected_training_frequencies(rotation_score)
    suffix_held = suffix_held_frequencies(suffix_score, optimistic)
    rotation_held = exact_held_frequencies(cells, real, optimistic)
    sx = paired(suffix_score, optimistic)
    rt = paired(rotation_score, optimistic)
    return {
        "case": case, "actual": real.summary(geo), "geometry": extremes,
        "suffix": {"paired_count": sx, "paired_p": (sx + 1) / (DRAWS + 1),
                   "paired_wilson_95": wilson(sx, DRAWS),
                   "factored_tail": float(suffix_train @ suffix_held / DRAWS ** 2),
                   "training_cell_counts": suffix_train.tolist(),
                   "held_cell_counts": suffix_held.tolist(),
                   "max_attempts": int(attempts.max())},
        "rotation": {"paired_count": rt, "paired_p": (rt + 1) / (DRAWS + 1),
                     "paired_wilson_95": wilson(rt, DRAWS),
                     "factored_tail": float(sum(int(c) * p for c, p in
                                                zip(rotation_train, rotation_held)) / DRAWS),
                     "training_cell_counts": rotation_train.tolist(),
                     "held_cell_probabilities_exact": [str(p) for p in rotation_held]},
    }


def main():
    start = perf_counter()
    geo = Geometry(atlas_mask())
    main_record = json.loads((OUT / "calibration.json").read_text())
    plants = []
    for case, record in enumerate(main_record["cases"][ARMS[0]]):
        pair = tuple(d - 1 for d in record["design_pair"])
        lag = record["design_lag"]
        support_seed = np.random.SeedSequence([SEED, case]).spawn(1)[0]
        labels, successors, _ = make_support(support_seed)
        packet, _ = make_packet(labels, successors, record["carrier_seed"], ARMS[0], pair, lag)
        plants.append(assess(case, packet, geo))
    values, _ = physical()
    eye = assess(24, pack(values), geo)
    receipt = json.loads((OUT / "eye.json").read_text())
    assert eye["actual"]["pair"] == receipt["pair"] and eye["actual"]["lag"] == receipt["lag"]
    summary = {
        "both_arms": sum(p["actual"]["pre_tail_pass"] and p["suffix"]["paired_p"] <= .05
                         and p["rotation"]["factored_tail"] <= .05 for p in plants),
        "robust_suffix_failure": sum(p["actual"]["pre_tail_pass"]
                                     and p["suffix"]["paired_wilson_95"][0] > .05
                                     for p in plants),
        "robust_rotation_failure": sum(p["actual"]["pre_tail_pass"]
                                       and p["rotation"]["paired_wilson_95"][0] > .05
                                       for p in plants),
    }
    dump("orbit.json", {"summary": summary, "eye": eye, "plants": plants,
                        "draws_per_arm": DRAWS, "seconds": perf_counter() - start})
    print(json.dumps({"summary": summary, "eye": eye}, indent=2))


if __name__ == "__main__":
    main()
