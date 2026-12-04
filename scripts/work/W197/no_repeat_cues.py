"""Test W197 cue quality and independent reread counts in no-repeat cohorts."""

import argparse
import random
from collections import Counter
from itertools import product
from time import perf_counter

import cue_tables as grid
import endpoint_screen as model
import precision
from audit import independent_index
from verify_cues import load_and_replay, outcome, review_curve, quality_cases

w177 = model.w177
COHORTS = {
    "no_repeat_a": (202612032240000, 202612032241999),
    "no_repeat_b": (202612032242000, 202612032243999),
}
RUNG = (85, 90, 95)
CHECKPOINTS = (1, 2, 3, 5, 7, 9)
REPEATS = 399


def high_paths(cohort):
    return {stage: model.WORK / f"{cohort}_high_{stage}.json" for stage in ("public", "seal")}


def generate(cohort, seeds=None, separate_cues=False):
    stats = model.generate(cohort, *(seeds or COHORTS[cohort]), no_double=True, separate_cues=separate_cues)
    truth = w177.read(model.paths(cohort)["truth"])["packets"]
    packets = []
    for case in truth:
        widths = [item[2] for item in case["tracts"]]
        cue_seed = 2 * case["seed"] if separate_cues else case["seed"]
        tickets = [random.Random(cue_seed + 800000 + leg).randrange(80) for leg in range(2)]
        cues = {p: [width if ticket < (4 * p // 5) else width + (-2, -1, 1, 2)[ticket % 4]
                    for width, ticket in zip(widths, tickets)] for p in RUNG}
        packets.append({"id": case["id"], "cues": cues})
    w177.write(high_paths(cohort)["public"], {"protocol": grid.section_pin(7 if separate_cues else 4),
                                             "packets": packets})
    return stats


def seal(cohort, separate_cues=False):
    baseline, full_grid = model.seal(cohort), grid.seal_grid(cohort)
    paths = high_paths(cohort)
    annotations = w177.read(paths["public"])
    full = w177.read(grid.table_path(cohort))
    protocol = grid.section_pin(7 if separate_cues else 4)
    assert annotations["protocol"] == protocol
    output = []
    for packet, predicted in zip(annotations["packets"], full["packets"]):
        assert packet["id"] == predicted["id"]
        decided = {p: predicted["predictions"]["joint2"][grid.cue_index(cues)]
                   for p, cues in packet["cues"].items()}
        output.append({"id": packet["id"], "decided": decided})
    w177.write(paths["seal"], {"protocol": protocol, "public": w177.digest(paths["public"]),
                               "grid": w177.digest(grid.table_path(cohort)), "packets": output})
    return {"four_modes": baseline, "grid": full_grid, "high_sha256": w177.digest(paths["seal"])}


def check_sampling(public, truth, seed, order, separate_cues=False):
    """Reuse W177's independent no-repeat acceptance reconstruction."""
    packets = [{"stratum": "no_double", **record} for record in truth["packets"]]
    counts = [{"attempted": r["attempts"], "kept": r["kept"], "unmatched": r["failed_match"],
               "adjacent": r["repeated"]} for r in truth["counts"]]
    original = precision.STRATA, precision.BEGIN
    try:
        precision.STRATA, precision.BEGIN = ("no_double",), seed
        precision.validate_sampling(public, {"counts": {"no_double": counts}, "packets": packets})
    finally:
        precision.STRATA, precision.BEGIN = original
    keys = sorted((p["seed"], p["arm"]) for p in packets)
    arm_order = {arm: i for i, arm in enumerate(w177.ARMS)}
    keys.sort(key=lambda pair: (pair[0], arm_order[pair[1]]))
    random.Random(order).shuffle(keys)
    assert keys == [(p["seed"], p["arm"]) for p in packets]
    packet_by_id = {p["id"]: p for p in public}
    for record in packets:
        packet = packet_by_id[record["id"]]
        assert packet["starts"] == [span[1] for span in record["tracts"]]
        cue_seed = (record["seed"] << 1) if separate_cues else record["seed"]
        assert packet["lengths"] == [span[2] + model.ERRORS[random.Random(
            cue_seed + 600000 + leg).randrange(8)] for leg, span in enumerate(record["tracts"])]
    return [entry["kept"] for entry in counts]


def compare_high(cohort, groups, needed, separate_cues=False):
    paths = high_paths(cohort)
    public = w177.read(paths["public"])
    sealed = w177.read(paths["seal"])
    assert sealed["public"] == w177.digest(paths["public"])
    assert sealed["grid"] == w177.digest(grid.table_path(cohort))
    assert sealed["protocol"] == public["protocol"] == grid.section_pin(7 if separate_cues else 4)
    annotations = {p["id"]: p["cues"] for p in public["packets"]}
    outcomes = {p["id"]: p["decided"] for p in sealed["packets"]}
    totals = {p: [0, 0, 0] for p in RUNG}
    for seed, group in sorted(groups.items()):
        widths = [span[2] for span in group["two"]["tracts"]]
        cue_seed = (seed << 1) if separate_cues else seed
        tickets = [random.Random(cue_seed + 800000 + leg).randrange(80) for leg in range(2)]
        for p in RUNG:
            off_center = {68: (-2, -1, 1, 2) * 3, 72: (-2, -1, 1, 2) * 2, 76: (-2, -1, 1, 2)}[4*p//5]
            error_table = [0] * (4*p//5) + list(off_center)
            cues = [width + error_table[ticket] for width, ticket in zip(widths, tickets)]
            for arm, packet in group.items():
                pid = packet["packet"]["id"]
                assert annotations[pid][str(p)] == cues
                assert outcomes[pid][str(p)] == packet["cue"]["joint2"][grid.cue_index(cues)]
            observed = outcome(group, "joint2", cues)
            totals[p] = [a + b for a, b in zip(totals[p], observed)]
    cases, _ = quality_cases(groups, "joint2")
    curve, checks = review_curve(cases, needed)
    return {"actual": totals, "conditional": curve[2], "probability_replays": checks,
            "high_pins": {stage: w177.digest(path) for stage, path in paths.items()}}


def closure_candidates(cohort, groups):
    sealed = {p["id"]: p for p in w177.read(model.paths(cohort)["seal"])["packets"]}
    result = []
    for seed, group in sorted(groups.items()):
        arms = {}
        for arm, case in group.items():
            basis = sealed[case["packet"]["id"]]
            menus = basis["menus"]
            arms[arm] = [(menus[0][i][2], menus[1][j][2], (i, j, 1 << setting))
                         for setting, pairs in enumerate(basis["table"]) for i, j in pairs]
        widths = tuple(span[2] for span in group["two"]["tracts"])
        result.append((seed, widths, tuple(group["two"]["truth"]), arms))
    return result


def repeat_outcome(entries, cues, true):
    result = [0, 0, 0, 0]
    scores = []
    for series in cues:
        lo, hi = max(series) - 2, min(series) + 2
        scores.append({w: series.count(w) for w in range(lo, hi + 1)})
    for index, candidates in enumerate(entries.values()):
        found = []
        direct = []
        for left, right, proposal in candidates:
            if left in scores[0] and right in scores[1]:
                found.append((scores[0][left] + scores[1][right], proposal))
            likelihood = 1
            for width, readings in zip((left, right), cues):
                for reading in readings:
                    offset = abs(reading - width)
                    if offset > 2:
                        likelihood = 0
                        break
                    if offset == 0:
                        likelihood *= 4
            if likelihood:
                direct.append((likelihood, proposal))
        assert direct == [(4 ** hits, proposal) for hits, proposal in found]
        if index == 0:
            assert any(proposal == true for _, proposal in found)
            result[3] = int(len(found) == 1)
        if found:
            maximum = max(hits for hits, _ in found)
            choices = [proposal for hits, proposal in found if hits == maximum]
        else:
            choices = []
        chosen = choices[0] if len(choices) == 1 else None
        result[index] = int(chosen == true if index == 0 else chosen is not None)
    return result


def repeat_curves(loaded):
    all_seeds = sorted(seed for _, _, sets in loaded for seed, *_ in sets)
    seed_index = {seed: i for i, seed in enumerate(all_seeds)}
    assert len(seed_index) == 96
    report = {}
    for cohort, needed, sets in loaded:
        records = {mode: {n: [] for n in CHECKPOINTS} for mode in ("independent", "shared")}
        for r in range(REPEATS):
            count = {mode: {n: [0, 0, 0, 0] for n in CHECKPOINTS} for mode in records}
            for seed, widths, truth, hypotheses in sets:
                rngs = [random.Random(202612033000000 + 4096*r + 2*seed_index[seed] + leg)
                        for leg in range(2)]
                cue_sets = {mode: [] for mode in records}
                for width, rng in zip(widths, rngs):
                    shared = rng.randrange(4) == 0
                    common = rng.choice(model.ERRORS)
                    independent = [width + rng.choice(model.ERRORS) for _ in range(max(CHECKPOINTS))]
                    cue_sets["independent"].append(independent)
                    cue_sets["shared"].append([width + common] * len(independent) if shared else independent)
                for mode, cues in cue_sets.items():
                    for n in CHECKPOINTS:
                        values = repeat_outcome(hypotheses, [series[:n] for series in cues], truth)
                        count[mode][n] = [x + y for x, y in zip(count[mode][n], values)]
            for mode in records:
                for n in CHECKPOINTS:
                    records[mode][n].append(count[mode][n])
        summary = {mode: {n: {
            "qualifications": sum(r[0] >= needed and max(r[1:3]) <= 4 for r in runs),
            "means": [sum(r[i] for r in runs) / len(runs) for i in range(4)],
            "ranges": [[min(r[i] for r in runs), max(r[i] for r in runs)] for i in range(4)],
        } for n, runs in counts.items()} for mode, counts in records.items()}
        report[cohort] = {"summary": summary, "replicates": records}
    return report


def verify():
    index = independent_index()
    reports, loaded = {}, []
    for cohort, seeds in COHORTS.items():
        groups, checks = load_and_replay(cohort, index, seeds, check_sampling)
        baseline = sum(g["two"]["baseline"] == g["two"]["truth"] for g in groups.values())
        needed = max(36, baseline + 12)
        # Keep receiver-arm indexing identical independent of the shuffled packet stream.
        groups = {seed: {arm: group[arm] for arm in w177.ARMS} for seed, group in groups.items()}
        report = compare_high(cohort, groups, needed)
        actual = report["actual"][90]
        curve = next(row for row in report["conditional"] if row["p"] == 0.90)
        qualifies = actual[0] >= needed and max(actual[1:]) <= 4 and curve["above_90"]
        reports[cohort] = {**checks, **report, "baseline_exact": baseline, "required": needed,
                           "p90_pass": qualifies}
        loaded.append((cohort, needed, closure_candidates(cohort, groups)))
    repeated = repeat_curves(loaded)
    qualifying_counts = {mode: [n for n in CHECKPOINTS if all(
        cohort["summary"][mode][n]["qualifications"] * 10 >= 9 * REPEATS
        for cohort in repeated.values())] for mode in ("independent", "shared")}
    summary = {"baseline": {k: v["baseline_exact"] for k, v in reports.items()},
               "high_actual": {k: v["actual"] for k, v in reports.items()},
               "p90_transfer": all(r["p90_pass"] for r in reports.values()),
               "high_conditional_at_90": {k: next(r["probability"] for r in v["conditional"]
                                                if r["p"] == .90) for k, v in reports.items()},
               "repeated_qualifying_counts": qualifying_counts,
               "replicates_per_arm_and_checkpoint": REPEATS}
    w177.write(model.RESULTS / "no_repeat_cues.json", {
        **summary, "cohorts": reports, "repeated": repeated,
        "columns": ["exact_dual", "false_one", "false_renamed", "sole_true_closure"],
    })
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("generate", "seal", "verify"))
    parser.add_argument("cohort", nargs="?", choices=COHORTS)
    args = parser.parse_args()
    task = {"generate": generate, "seal": seal, "verify": verify}[args.stage]
    start = perf_counter()
    if args.stage == "verify":
        result = task()
    else:
        if args.cohort is None:
            parser.error("generate and seal need a cohort")
        result = task(args.cohort)
    print(w177.json.dumps({"result": result, "wall_seconds": perf_counter() - start}, indent=2))
