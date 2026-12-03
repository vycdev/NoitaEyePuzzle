"""Synthetic comparison of a momentary hold inversion and a three-tick inversion."""

import argparse
import json
import math
from fractions import Fraction
from itertools import combinations, product
from time import perf_counter

import numpy as np

from batched_null import conditioned_suffix
from calibrate import clock, make_packet, make_support
from directional import OFF_CLOCK_THIRD, SOLOS, mechanism
from replicate import for_trial, phase_clock
from screen import (COORDINATES, DEPTHS, LAGS, LENGTHS, NULL_DRAWS, OUT, SPLITS, Geometry, Scores,
                    atlas_mask, dump, rotate, suffix_permutations, traces)

SEED = 179214107
LOW_SEED = 179214109
ARMS = ("sustained_veto", "point_veto", "autonomous_clock", "phase_clock", "copied_opening")
LOW_ARMS = ARMS[:-1]
WEIGHTS = (-3, 2, 2, 2, -3)
OFFSETS = (-1, 0, 1, 2, 3)


def sustained(rng, baseline, pulses):
    return lambda i, t: baseline[t] ^ any(i in pulses.get(t - k, ()) for k in range(3))


def sustained_hold(rng, baseline, pulses):
    baseline = clock(rng, .06)
    return lambda i, t: baseline[t] or any(i in pulses.get(t - k, ()) for k in range(3))


def low_phase(rng, baseline, pulses):
    assert not pulses
    phase = [rng.randrange(6) for _ in range(9)]
    baseline = clock(rng, .06)
    for _ in range(5):
        baseline.append(rng.random() < .06 if rng.random() < .12 else baseline[-1])
    return lambda i, t: baseline[t + phase[i]]


class PulseGeometry:
    def __init__(self, base):
        self.base = base
        self.eligible = []
        self.denominators = []
        self.scales = []
        for split in SPLITS:
            eligible = []
            for k in LAGS:
                pairs = []
                for i, j in combinations(split, 2):
                    center = DEPTHS[i, j] + k
                    if (center + 3 < min(LENGTHS[i], LENGTHS[j])
                            and not base.mask[[i, j], center - 2:center + 4].any()):
                        pairs.append((i, j, center))
                eligible.append(pairs)
            den = np.array([6 * len(pairs) for pairs in eligible])
            self.eligible.append(eligible)
            self.denominators.append(den)
            self.scales.append(math.lcm(*(int(n) for n in den if n)))
        assert self.denominators[1].tolist() == [18] * 8


def shape(counts):
    return np.max(counts[..., 1:4], axis=-1) < np.minimum(counts[..., 0], counts[..., 4])


class PulseScores:
    def __init__(self, bits, base_score, geo):
        self.base_score = base_score
        self.counts = []
        self.scaled = []
        joint = np.stack([bits[..., a] & bits[..., b] for a, b in COORDINATES], axis=-1)
        for rows, den, scale in zip(geo.eligible, geo.denominators, geo.scales):
            concordance = np.zeros((len(bits), len(COORDINATES), len(LAGS), len(OFFSETS)),
                                   dtype=np.int64)
            for k, windows in enumerate(rows):
                if windows:
                    i, j, anchors = np.array(windows).T
                    times = anchors[:, None] + np.array(OFFSETS)
                    same = joint[:, i[:, None], times] == joint[:, j[:, None], times]
                    concordance[:, :, k] = same.sum(axis=1).transpose(0, 2, 1)
            self.counts.append(concordance)
            scaled = np.full(concordance.shape[:-1], 2 * scale, dtype=np.int64)
            present = den > 0
            scaled[:, :, present] = (concordance[:, :, present] @ np.array(WEIGHTS)) * (
                scale // den[present])
            self.scaled.append(scaled)
        self.pair, self.lag = np.divmod(self.scaled[0].reshape(len(bits), -1).argmin(axis=1), 8)
        draw = np.arange(len(bits))
        idx = (draw, self.pair, self.lag)
        self.train_ok = ((self.scaled[0][idx] < 0)
                         & (base_score.excess_num[0][draw, self.pair] > 0)
                         & shape(self.counts[0][idx]))


def pooled(blocks):
    train = blocks[0]
    draw = np.arange(len(train.pair))
    idx = (draw, train.pair, train.lag)
    held_contrast = sum(block.scaled[1][idx] for block in blocks)
    excess = sum(block.base_score.excess_num[1][draw, train.pair] for block in blocks)
    counts = sum(block.counts[1][idx] for block in blocks)
    return held_contrast, train.train_ok & (held_contrast < 0) & (excess > 0) & shape(counts)


def replay_counts(observed, shuffled, trials):
    def one(blocks, draw):
        base = blocks[0]
        p, k = int(base.pair[draw]), int(base.lag[draw])
        cols = [sum(map(int, col)) for col in zip(*(b.counts[1][draw, p, k] for b in blocks))]
        covariance = sum(Fraction(int(b.base_score.excess_num[1][draw, p]),
                                  b.base_score.excess_den[1]) for b in blocks)
        contrast = Fraction(sum(cols[1:4]), 3) - Fraction(cols[0] + cols[-1], 2)
        good = (base.train_ok[draw] and covariance > 0
                and all(v < min(cols[0], cols[-1]) for v in cols[1:4]))
        return contrast, good

    threshold, eligible = one(observed, 0)
    if not eligible:
        return trials
    return sum(good and value <= threshold for value, good in
               (one(shuffled, j) for j in range(trials)))


def tiny_replay():
    patterns = tuple(product((0, 1), repeat=5))
    for a, b, c in product(patterns, repeat=3):
        ca = tuple(3 if x == y == z else 1 for x, y, z in zip(a, b, c))
        direct = [sum(x == y for x, y in combinations(v, 2)) for v in zip(a, b, c)]
        assert list(ca) == direct
        left, *middle, right = ca
        per_pair = sum(Fraction(sum(x[t] == y[t] for t in (1, 2, 3)), 3)
                       - Fraction((x[0] == y[0]) + (x[-1] == y[-1]), 2)
                       for x, y in combinations((a, b, c), 2))
        assert Fraction(sum(x * w for x, w in zip(ca, WEIGHTS)), 6) == per_pair
        assert shape(np.array(ca)) == all(x < y for x in middle for y in (left, right))
    return len(patterns) ** 3


def carrier_packet(case, arm_index, block, pair, lag, low_rate):
    seed_family = LOW_SEED if low_rate else SEED
    seeds = np.random.SeedSequence([seed_family, case, arm_index, block]).spawn(4)
    labels, successors, _ = make_support(seeds[0])
    designs = (
        ("shared_hold", sustained), ("shared_hold", None), ("autonomous_clock", None),
        ("autonomous_clock", phase_clock), ("copied_opening", None)
    )
    low_designs = (
        ("shared_hold", sustained_hold), ("shared_hold", mechanism("force_hold")),
        ("autonomous_clock", mechanism("autonomous")), ("autonomous_clock", low_phase)
    )
    law, control = (low_designs if low_rate else designs)[arm_index]
    carrier = int(seeds[1].generate_state(1, dtype=np.uint64)[0])
    rates = {"solos": SOLOS, "off_clock_third": OFF_CLOCK_THIRD} if low_rate else {}
    packet, _ = make_packet(labels, successors, carrier, law, pair, lag, control, **rates)
    return packet, seeds[2], seeds[3]


def new_block(case, arm_index, block, pair, lag, geo, sampler, low_rate):
    packet, suffix_seed, rotation_seed = carrier_packet(case, arm_index, block, pair, lag, low_rate)
    obs = traces(packet[None])
    suffix, attempts = sampler(packet, geo.base, np.random.default_rng(suffix_seed), NULL_DRAWS)
    rot, _ = rotate(obs[0], geo.base, np.random.default_rng(rotation_seed), NULL_DRAWS)
    bits = obs, traces(suffix), rot
    base = tuple(Scores(rows, geo.base) for rows in bits)
    return (*base, int(attempts.max())), tuple(PulseScores(rows, score, geo)
                                             for rows, score in zip(bits, base))


def trial(blocks, pulse_blocks, geo, pair, lag):
    point = for_trial(blocks, geo.base, pair, lag)
    obs, suffix, rot = zip(*pulse_blocks)
    contrast, passed = pooled(obs)
    nominee = int(obs[0].pair[0]), int(obs[0].lag[0]) + 1
    p = []
    for draws in (suffix, rot):
        d, q = pooled(draws)
        count = int((q & (d <= contrast[0])).sum()) if passed[0] else NULL_DRAWS
        assert count == replay_counts(obs, draws, NULL_DRAWS)
        p.append((count + 1) / (NULL_DRAWS + 1))
    return {
        "point": point,
        "pulse_exact": COORDINATES[nominee[0]] == pair and nominee[1] == lag,
        "pulse_nominee": nominee,
        "pulse_pre_tail": bool(passed[0]),
        "pulse_p": p,
        "pulse_full_pass": bool(passed[0] and max(p) <= .05),
        "pulse_held_contrast": str(Fraction(int(contrast[0]), 2 * geo.scales[1])),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--recover", action="store_true", help="retry only unresolved suffix draws")
    mode.add_argument("--batched", action="store_true", help="score with the exact faster sampler")
    mode.add_argument("--low-rate", action="store_true", help="run the lower-rate synthetic cohort")
    args = parser.parse_args()
    start = perf_counter()
    original = json.loads((OUT / "sustained.json").read_text())["rows"] if args.recover else None
    sampler = (conditioned_suffix if args.recover or args.batched or args.low_rate
               else suffix_permutations)
    tag = "_low_rate" if args.low_rate else "_recovered" if args.recover else "_batched" if args.batched else ""
    path = f"sustained{tag}.json"
    tiny_checks = tiny_replay()
    geo = PulseGeometry(Geometry(atlas_mask()))
    arms = LOW_ARMS if args.low_rate else ARMS
    results = {arm: [] for arm in arms}
    for case, (pair, lag) in enumerate(product(COORDINATES, LAGS)):
        for arm_index, arm in enumerate(arms):
            if original is not None:
                previous = original[arm][case]
                if "suffix" not in (previous["cap"] or ""):
                    results[arm].append(previous)
                    continue
            try:
                blocks, pulses = zip(*(new_block(case, arm_index, block, pair, int(lag), geo,
                                                sampler, args.low_rate)
                                       for block in range(2)))
                record = trial(blocks, pulses, geo, pair, int(lag))
                results[arm].append(dict(record, case=case, cap=None))
            except RuntimeError as err:
                results[arm].append({"case": case, "cap": str(err)})
        dump(path, {"in_progress": True, "completed_cases": case + 1, "rows": results})
        if case in (3, 7, 11, 15, 19, 23):
            print(f"{case + 1}/24 sustained-veto cases scored", flush=True)
    summary = {}
    for arm, results_by_arm in results.items():
        complete = [r for r in results_by_arm if not r["cap"]]
        summary[arm] = {
            "completed": len(complete),
            "pulse_pre_tail": sum(r["pulse_pre_tail"] for r in complete),
            "pulse_full": sum(r["pulse_full_pass"] for r in complete),
            "pulse_exact_call": sum(r["pulse_exact"] and r["pulse_full_pass"] for r in complete),
            "original_full": sum(r["point"]["full_pass"][1] for r in complete),
            "original_exact_call": sum(r["point"]["target_exact"] and r["point"]["full_pass"][1]
                                       for r in complete),
        }
    qualified = (all(s["completed"] == 24 for s in summary.values())
                 and summary[arms[0]]["pulse_exact_call"] >= 18
                 and all(summary[a]["pulse_full"] <= 2 for a in arms[1:]))
    dump(path, {"summary": summary, "qualified": qualified, "rows": results,
                "tiny_replay": tiny_checks, "seconds": perf_counter() - start})
    print(json.dumps({"summary": summary, "qualified": qualified}), flush=True)


if __name__ == "__main__":
    main()
