"""Low-rate, one-direction stepping veto on fresh support carriers."""

import json
from itertools import product
from time import perf_counter

import numpy as np

from batched_null import batched_suffix, self_check
from calibrate import clock, make_packet, make_support
from replicate import for_trial, score_block
from screen import COORDINATES, Geometry, LAGS, atlas_mask, dump

SEED = 179214108
ARMS = ("force_hold", "force_step", "autonomous")
SOLOS = ((.27 - .06) / .94, (.20 - .06) / .94)
OFF_CLOCK_THIRD = .20 / .94


def mechanism(arm):
    def bind(rng, baseline, pulses):
        baseline = clock(rng, .06)
        if arm == "force_hold":
            return lambda i, t: baseline[t] or i in pulses.get(t, ())
        if arm == "force_step":
            return lambda i, t: baseline[t] and i not in pulses.get(t, ())
        assert not pulses
        return lambda i, t: baseline[t]
    return bind


def run_case(geo, case, arm_index, pair, lag):
    arm = ARMS[arm_index]
    carrier = "autonomous_clock" if arm == "autonomous" else "shared_hold"
    blocks = []
    for block in range(2):
        seed = np.random.SeedSequence([SEED, case, arm_index, block])
        support_seed, carrier_seed, s_seed, r_seed = seed.spawn(4)
        labels, successors, _ = make_support(support_seed)
        sample_seed = int(carrier_seed.generate_state(1, dtype=np.uint64)[0])
        packet, _ = make_packet(labels, successors, sample_seed, carrier, pair, lag,
                                mechanism(arm), SOLOS, OFF_CLOCK_THIRD)
        blocks.append(score_block(packet, geo, s_seed, r_seed, sampler=batched_suffix))
    result = for_trial(blocks, geo, pair, lag)
    position = COORDINATES.index(pair)
    held_contrasts = [int(block[0].numerator[1][0, position, lag - 1]) for block in blocks]
    assert set(held_contrasts) <= {-4, 0}
    result["active_held_forks"] = sum(d < 0 for d in held_contrasts)
    result["held_target_joint_rates"] = [
        float(block[0].joints[0, 6:, position].sum() / geo.excess_n[6:].sum())
        for block in blocks
    ]
    return result


def main():
    start = perf_counter()
    stream_checks = self_check()
    geo = Geometry(atlas_mask())
    cohorts = {arm: [] for arm in ARMS}
    for case, (pair, lag) in enumerate(product(COORDINATES, LAGS)):
        for index, arm in enumerate(ARMS):
            try:
                details = run_case(geo, case, index, pair, int(lag))
                cohorts[arm].append(dict(details, case=case, cap=None))
            except RuntimeError as err:
                cohorts[arm].append({"case": case, "cap": str(err)})
    summary = {}
    for arm, details in cohorts.items():
        complete = [d for d in details if not d["cap"]]
        summary[arm] = {
            "completed": len(complete),
            "active_held_fork_counts_0_1_2": [sum(d["active_held_forks"] == i for d in complete)
                                              for i in range(3)],
            "max_suffix_attempts": max((d["suffix_max_attempts"] for d in complete), default=0),
            "full": [sum(d["full_pass"][i] for d in complete) for i in range(2)],
            "target_exact_full": [sum(d["target_exact"] and d["full_pass"][i] for d in complete)
                                  for i in range(2)],
            "mean_held_joint_rate": float(np.mean([d["held_target_joint_rates"]
                                                  for d in complete])) if complete else None,
        }
    qualification = {
        arm: [summary[arm]["completed"] == summary["autonomous"]["completed"] == 24
              and summary[arm]["target_exact_full"][i] >= 18
              and summary["autonomous"]["full"][i] <= 2 for i in range(2)]
        for arm in ARMS[:2]
    }
    result = {"summary": summary, "cohorts": cohorts, "qualification": qualification,
              "scalar_first_accept_replays": stream_checks, "seconds": perf_counter() - start}
    dump("directional.json", result)
    print(json.dumps({k: v for k, v in result.items() if k != "cohorts"}), flush=True)


if __name__ == "__main__":
    main()
