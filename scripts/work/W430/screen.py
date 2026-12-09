"""Run the registered two-clause orientation chart screen."""

import argparse
import json
import random
from collections import Counter
from time import perf_counter

from controls import make_planted
from crib import (ARM_NAMES, LETTERS, SETTINGS, examine, make_windows, opportunity_counts,
                  shuffle_types, sources)
from layout import ROOT, anchor, read_eyes, short_name

OUT = ROOT / "results/work/W430"
SEED = 20261203430
N_NULL = 399


def controls(source_by_arm, master):
    controls = []
    for setting in SETTINGS:
        for _ in range(3):
            kind = "switched chart" if len(controls) % 2 == 0 else "crossed tail"
            controls.append(make_planted(master.getrandbits(64), setting, source_by_arm[setting[0]], kind))
    return controls


def null_trials(windows, source_by_arm, master):
    results = []
    for _ in range(N_NULL):
        seed = master.getrandbits(64)
        rng = random.Random(seed)
        shuffled, groups = {}, {}
        for arm in ARM_NAMES:
            shuffled[arm], groups[arm] = shuffle_types(source_by_arm[arm], rng)
        setting_scores = examine(windows, shuffled)
        results.append({
            "seed": seed,
            "changed_arms": [arm for arm in ARM_NAMES if shuffled[arm] != source_by_arm[arm]],
            "scores": list(setting_scores.values()),
            "score": max(setting_scores.values()),
        })
    return results, groups


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--utc", required=True, help="start timestamp reported by date -u")
    parser.add_argument("--controls-only", action="store_true")
    args = parser.parse_args()
    start = perf_counter()
    source_by_arm = sources()
    master = random.Random(SEED)
    plants = controls(source_by_arm, master)
    positives = sum(plant["positive"]["pass"] for plant in plants)
    wrong = sum(plant["wrong"]["pass"] for plant in plants)
    stages = Counter(plant["wrong"]["stage"] for plant in plants)
    print(f"plants {positives}/24, wrong {wrong}/24, stages {dict(stages)}", flush=True)
    if args.controls_only:
        return
    assert positives >= 18 and wrong <= 2, "registered plant/control criterion failed"

    panels = read_eyes()
    geometry = {
        short_name(name): {
            "raw": len(visits),
            "rail_changes": sum(a.rail != b.rail for a, b in zip(visits, visits[1:])),
            "native_pair_widths": list(Counter(slot.pair for slot in visits).values()),
            "anchor_body": min(visit.body for visit in visits if visit.pair == anchor(visits, "24+")),
        }
        for name, visits in panels.items()
    }
    windows = make_windows(panels, source_by_arm)
    observed = examine(windows, source_by_arm, detail=True)
    score = max(row["disjoint"] for row in observed.values())
    nulls, groups = null_trials(windows, source_by_arm, master)
    null_dist = Counter(row["score"] for row in nulls)
    exceed = sum(row["score"] >= score for row in nulls)
    receipt = {
        "utc_start": args.utc,
        "master_seed": SEED,
        "source_lengths": list(map(len, LETTERS)),
        "opportunities": {arm: opportunity_counts(source) for arm, source in source_by_arm.items()},
        "geometry": geometry,
        "raw_triangles_checked": sum(map(len, panels.values())),
        "setting_order": list(observed),
        "settings": observed,
        "score": score,
        "plants": plants,
        "positive_calls": positives,
        "wrong_calls": wrong,
        "null_group_sizes": groups,
        "null_score_distribution": null_dist,
        "inclusive_tail_numerator": exceed + 1,
        "inclusive_tail_denominator": N_NULL + 1,
        "null": nulls,
        "seconds": perf_counter() - start,
    }
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "screen.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps({
        "settings": len(observed),
        "eligible_directed_transfers": sum(row["eligible_directed_transfers"] for row in observed.values()),
        "eye_score": score,
        "null_histogram": null_dist,
        "tail": [exceed + 1, N_NULL + 1],
        "seconds": round(receipt["seconds"], 4),
    }), flush=True)


if __name__ == "__main__":
    main()
