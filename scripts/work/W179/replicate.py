"""Synthetic transfer across independently generated terminal fork triplets."""

import argparse
import json
from fractions import Fraction
from itertools import product
from time import perf_counter

import numpy as np

from batched_null import conditioned_suffix
from calibrate import ARMS, make_packet, make_support
from screen import (COORDINATES, Geometry, LAGS, NULL_DRAWS, OUT, Scores, atlas_mask, dump, rotate,
                    suffix_permutations, traces)

DISCOVERY_SEED = 179214103
CONFIRM_SEED = 179214104
MECHANISMS = (*ARMS, "phase_clock", "partial_veto")
NULL_NAMES = ("suffix", "rotation")


def phase_clock(rng, baseline, pulses):
    assert not pulses
    phase = [rng.randrange(6) for _ in range(9)]
    extended = baseline.copy()
    for _ in range(5):
        extended.append(rng.random() < .28 if rng.random() < .12 else extended[-1])
    return lambda i, t: extended[t + phase[i]]


def partial_veto(rng, baseline, pulses):
    retained = {t: children for t, children in pulses.items() if rng.random() < .5}
    return lambda i, t: baseline[t] ^ (i in retained.get(t, ()))


def control_arm(arm):
    if arm == "phase_clock":
        return "autonomous_clock", phase_clock
    if arm == "partial_veto":
        return "shared_hold", partial_veto
    return arm, None


def score_block(packet, geo, s_seed, r_seed, sampler=suffix_permutations):
    bits = traces(packet[None])
    permuted, attempts = sampler(packet, geo, np.random.default_rng(s_seed), NULL_DRAWS)
    rotated, _ = rotate(bits[0], geo, np.random.default_rng(r_seed), NULL_DRAWS)
    return (Scores(bits, geo), Scores(traces(permuted), geo), Scores(rotated, geo),
            int(attempts.max()))


def pooled(blocks):
    training = blocks[0]
    draw = np.arange(len(training.pair))
    idx = (draw, training.pair, training.lag)
    contrasts = np.stack([block.scaled[1][idx] for block in blocks]).cumsum(axis=0)
    excesses = np.stack([block.excess_num[1][draw, training.pair]
                         for block in blocks]).cumsum(axis=0)
    return contrasts, excesses, training.train_ok[None] & (contrasts < 0) & (excesses > 0)


def independent_path(blocks, observed, geo, nominal_draw):
    """Recombine stored counts as rational rates, independently of scaling/cumsum."""
    selector = blocks[0]
    num0, excess0 = Fraction(), Fraction()
    thresholds = []
    obs_eligible = []
    p0, k0 = int(observed[0].pair[0]), int(observed[0].lag[0])

    def rates(block, draw, p, k):
        count = block.concordance[1][draw, p, k]
        assert all(int(v) in (1, 3) for v in count)
        numerator = sum(weight * int(value) for weight, value in zip((-1, 2, -1), count))
        excess = int(block.excess_num[1][draw, p])
        return Fraction(numerator, int(geo.denominators[1][k])), Fraction(excess, block.excess_den[1])

    for obs in observed:
        d, e = rates(obs, 0, p0, k0)
        num0 += d
        excess0 += e
        thresholds.append(num0)
        obs_eligible.append(bool(observed[0].train_ok[0]) and num0 < 0 and excess0 > 0)

    counts = [0] * len(blocks)
    for j in range(len(selector.pair)):
        if not selector.train_ok[j]:
            continue
        p, k = int(selector.pair[j]), int(selector.lag[j])
        total, residual = Fraction(), Fraction()
        for i, block in enumerate(blocks):
            d, e = rates(block, j, p, k)
            total += d
            residual += e
            counts[i] += total < 0 and residual > 0 and total <= thresholds[i]
    return [count if ok else nominal_draw for count, ok in zip(counts, obs_eligible)]


def for_trial(blocks, geo, target_pair, lag):
    observed, suffix, rotation, attempts = zip(*blocks)
    observed_contrast, observed_excess, observed_ok = pooled(observed)
    p, k = int(observed[0].pair[0]), int(observed[0].lag[0])
    target_exact = COORDINATES[p] == target_pair and k + 1 == lag
    suffix_contrast, _, suffix_ok = pooled(suffix)
    rotation_contrast, _, rotation_ok = pooled(rotation)
    el = observed_ok[:, 0]
    x_s = np.where(el, (suffix_ok & (suffix_contrast <= observed_contrast)).sum(axis=1), NULL_DRAWS)
    x_r = np.where(el, (rotation_ok & (rotation_contrast <= observed_contrast)).sum(axis=1), NULL_DRAWS)
    assert x_s.tolist() == independent_path(suffix, observed, geo, NULL_DRAWS)
    assert x_r.tolist() == independent_path(rotation, observed, geo, NULL_DRAWS)
    return {
        "target_exact": target_exact,
        "nominee": [p, k + 1],
        "pre_tail_pass": el.tolist(),
        "full_pass": (el & (x_s <= 19) & (x_r <= 19)).tolist(),
        "suffix_exceedances": x_s.tolist(), "rotation_exceedances": x_r.tolist(),
        "suffix_max_attempts": max(attempts),
        "pooled_held_contrast": [
            str(Fraction(int(n), count * geo.scales[1]))
            for count, n in enumerate(observed_contrast[:, 0], 1)],
        "pooled_held_excess": [
            str(Fraction(int(n), count * observed[0].excess_den[1]))
            for count, n in enumerate(observed_excess[:, 0], 1)],
    }


def carrier_packet(seed, case, arm, block, pair, lag):
    base = np.random.SeedSequence([seed, case, arm, block])
    support_seed, carrier_seed, s_seed, r_seed = base.spawn(4)
    labels, successors, _ = make_support(support_seed)
    law, control = control_arm(MECHANISMS[arm])
    draw = int(carrier_seed.generate_state(1, dtype=np.uint64)[0])
    packet, _ = make_packet(labels, successors, draw, law, pair, lag, control)
    return packet, s_seed, r_seed


def new_block(seed, case, arm, block, pair, lag, geo, sampler=suffix_permutations):
    packet, s_seed, r_seed = carrier_packet(seed, case, arm, block, pair, lag)
    return score_block(packet, geo, s_seed, r_seed, sampler)


def cohorts(geo, seed, fork_count, original=None, use_batched=False, checkpoint=None):
    results = {arm: [] for arm in MECHANISMS}
    for case, (pair, lag) in enumerate(product(COORDINATES, LAGS)):
        for index, arm in enumerate(MECHANISMS):
            previous = original[arm][case] if original is not None else None
            if previous is not None and "suffix" not in (previous["cap"] or ""):
                results[arm].append(previous)
                continue
            completed = len(previous.get("full_pass", [])) if previous is not None else 0
            samples = []
            cap = None
            for block in range(fork_count):
                try:
                    sampler = (conditioned_suffix if use_batched and block >= completed
                               else suffix_permutations)
                    samples.append(new_block(seed, case, index, block, pair, int(lag), geo, sampler))
                except RuntimeError as err:
                    cap = str(err)
                    break
            result = for_trial(samples, geo, pair, int(lag)) if samples else {}
            if completed:
                assert result["full_pass"][:completed] == previous["full_pass"]
                assert result["suffix_exceedances"][:completed] == previous["suffix_exceedances"]
                assert result["rotation_exceedances"][:completed] == previous["rotation_exceedances"]
            results[arm].append(dict(result, case=case, target_pair=pair, target_lag=int(lag), cap=cap))
        if checkpoint is not None:
            dump(checkpoint, {"in_progress": True, "completed_cases": case + 1,
                              "cohorts": results, "seed": seed})
        if case in (3, 7, 11, 15, 19, 23):
            print(f"Seed {seed}: {case + 1}/24 cohorts scored", flush=True)
    summary = {}
    for arm, trials in results.items():
        counts = {}
        for i in range(fork_count):
            completed = [r for r in trials if len(r.get("full_pass", [])) > i]
            counts[i + 1] = {
                "complete": len(completed),
                "pre_tail_pass": sum(r["pre_tail_pass"][i] for r in completed),
                "full_pass": sum(r["full_pass"][i] for r in completed),
                "exact_full_pass": sum(r["target_exact"] and r["full_pass"][i] for r in completed),
            }
        summary[arm] = counts
    return summary, results


def passes(summary, k):
    core, *controls, partial = MECHANISMS
    return (all(summary[arm][k]["complete"] == 24 for arm in (core, *controls))
            and summary[core][k]["exact_full_pass"] >= 18
            and all(summary[arm][k]["full_pass"] <= 2 for arm in controls))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--recover", action="store_true", help="retry only unresolved suffix draws")
    mode.add_argument("--batched", action="store_true", help="score with the exact faster sampler")
    args = parser.parse_args()
    geo = Geometry(atlas_mask())
    start = perf_counter()
    original = json.loads((OUT / "replicate_discovery.json").read_text()) if args.recover else None
    tag = "_recovered" if args.recover else "_batched" if args.batched else ""
    discovery_path = f"replicate_discovery{tag}.json"
    summary, data = cohorts(geo, DISCOVERY_SEED, 4, original["cohorts"] if original else None,
                            args.recover or args.batched, discovery_path)
    fixed_choice = original["choice"] if original else None
    choice = fixed_choice if fixed_choice is not None else next(
        (k for k in range(1, 5) if passes(summary, k)), None)
    dump(discovery_path, {"summary": summary, "cohorts": data, "choice": choice,
                          "seconds": perf_counter() - start})
    print(json.dumps({"discovery": summary, "choice": choice}), flush=True)
    if choice is not None:
        start = perf_counter()
        confirmation_path = f"replicate_confirmation{tag}.json"
        prior_path = OUT / "replicate_confirmation.json"
        prior = json.loads(prior_path.read_text()) if args.recover and prior_path.exists() else None
        if prior is not None:
            assert prior["choice"] == choice
        summary, data = cohorts(geo, CONFIRM_SEED, choice, prior["cohorts"] if prior else None,
                                args.recover or args.batched, confirmation_path)
        confirmed = passes(summary, choice)
        dump(confirmation_path, {"summary": summary, "cohorts": data, "choice": choice,
                                 "confirmed": confirmed, "seconds": perf_counter() - start})
        print(json.dumps({"confirmation": summary, "choice": choice, "confirmed": confirmed}),
              flush=True)


if __name__ == "__main__":
    main()
