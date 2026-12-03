"""Finite two-body certificate for conditional physical-phase pooling."""

from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import product
from pathlib import Path
from time import perf_counter

from primary import NOTE, OUT, digest, utc, write


F = ((Fraction(4, 10), Fraction(2, 10), Fraction(4, 10)),
     (Fraction(3, 10), Fraction(6, 10), Fraction(1, 10)))


def weighted_rows(size, begin, overwrite, origin):
    output = defaultdict(Fraction)
    for latent in product(range(3), repeat=size):
        if any(latent[t] == latent[t - 1] for t in range(1, size)):
            continue
        physical = latent[:begin] + overwrite + latent[begin + len(overwrite):]
        if any(physical[t] == physical[t - 1] for t in range(1, size)):
            continue
        weight = F[origin][latent[0]]
        for x in range(size - 1):
            weights = F[(x + 1 + origin) % 2]
            normalizer = sum(weights[glyph] for glyph in range(3) if glyph != latent[x])
            weight *= weights[latent[x + 1]] / normalizer
        output[physical] += weight
    return output


def classes(records, cover, block):
    class_values = defaultdict(list)
    for physical, probability in records.items():
        fixed = tuple(physical[t] for t in sorted(cover))
        hist = [0] * 6
        for t, glyph in enumerate(physical):
            if t not in cover:
                hist[(t % 2) * 3 + glyph] += 1
        class_values[fixed, tuple(hist)].append(probability)
    return class_values


def count_masses(first, second, whole_pool):
    joint = defaultdict(Counter)
    state_sizes = 0
    for (fixed_left, hist_left), masses_left in first.items():
        for (fixed_right, hist_right), masses_right in second.items():
            shape = tuple(a + b for a, b in zip(hist_left, hist_right)) if whole_pool else (hist_left, hist_right)
            group = joint[fixed_left, fixed_right, shape]
            for a in masses_left:
                for b in masses_right:
                    group[a * b] += 1
                    state_sizes += 1
    return {
        "states": state_sizes,
        "groups": len(joint),
        "multi_state_groups": sum(sum(weights.values()) > 1 for weights in joint.values()),
        "unequal_mass_groups": sum(len(weights) > 1 for weights in joint.values()),
        "largest_group": max(sum(weights.values()) for weights in joint.values()),
    }


def main():
    before, clock = utc(), perf_counter()
    left = classes(weighted_rows(8, 2, (0,), 0), {0, 1, 2, 3, 7}, 0)
    right = classes(weighted_rows(9, 3, (0, 1), 0), {0, 2, 3, 4, 5, 8}, 1)
    shifted = classes(weighted_rows(9, 3, (0, 1), 1), {0, 2, 3, 4, 5, 8}, 1)
    passed = count_masses(left, right, True)
    failed = count_masses(left, shifted, True)
    isolated = count_masses(left, shifted, False)
    assert passed["unequal_mass_groups"] == isolated["unequal_mass_groups"] == 0
    assert min(passed["multi_state_groups"], isolated["multi_state_groups"]) > 0
    assert failed["unequal_mass_groups"] > 0
    section = NOTE.read_text().split("### Supplemental audit of conditional phase pooling",1)[1].split("## Limits",1)[0]
    write(OUT / "phase_exact.json", {
        "start_utc": before, "end_utc": utc(), "elapsed_seconds": perf_counter() - clock,
        "protocol_sha256": sha256(section.encode()).hexdigest(), "script_sha256": digest(Path(__file__)),
        "shared_chart_pooled": passed, "origin_offset_pooled": failed, "origin_offset_separate": isolated,
    })
    print(passed, failed, isolated)


if __name__ == "__main__":
    main()
