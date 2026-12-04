"""Audit exact source and annotation weights for certified W197 alternatives."""

import argparse
import math
import signal
from collections import Counter
from fractions import Fraction
from itertools import product
from time import perf_counter, process_time

import cue_tables as grid
import endpoint_screen as model
from audit import literal_source, mask_contains, mismatch_counts
from overhang_certificates import REPORT as CERTIFICATES
from support_search import optimize
from witness_weight import counts_by_labels, counts_by_partition, log_ratio, pair_count, source_weight, tiny_replay
from witnesses import rows_from_jsonl

w177 = model.w177
INPUT = model.WORK / "prior_challenges.json"
GRADE = model.WORK / "prior_truth.json"
SOLVED = model.WORK / "prior_solved.jsonl"
REPORT = model.RESULTS / "prior_audit.json"
ORACLE = model.RESULTS / "source_oracle.json"


def cue_weight(windows, cues):
    errors = [cue - window[2] for window, cue in zip(windows, cues)]
    return math.prod(model.ERRORS.count(e) for e in errors)


def public_truth(stem):
    paths = model.paths(stem)
    packets = {p["id"]: p for p in w177.read(paths["public"])}
    truth = w177.read(paths["truth"])["packets"]
    absent_leg = {p["seed"]: p["absent"] for p in truth if p["arm"] == "one"}
    return packets, truth, absent_leg


def prepare():
    packets, truth, omitted = public_truth("primary")
    plants = {p["id"]: p for p in truth if p["arm"] == "two"}
    challenges, labels = [], []
    for witness in w177.read(CERTIFICATES)["witnesses"]:
        if witness["status"] != "witness" or "tolerance2" not in witness["modes"]:
            continue
        challenge = witness["case"]
        packet, plant = packets[witness["packet"]], plants[witness["packet"]]
        source = literal_source(challenge["rows"], challenge["periods"], plant["chart"])
        planted = plant["tracts"]
        absent = omitted[plant["seed"]]
        raw, rate, _ = source_weight(source, planted, absent)
        alt_hint = cue_weight(challenge["windows"], packet["lengths"])
        plant_hint = cue_weight(planted, packet["lengths"])
        assert min(alt_hint, plant_hint) > 0
        target = (raw * rate * plant_hint) / alt_hint
        challenges.append({**challenge, "initial_chart": witness["chart"], "matched_leg": absent,
                           "target": [str(target.numerator), str(target.denominator)]})
        labels.append({"id": challenge["id"], "packet": packet["id"], "cues": packet["lengths"],
                       "chart": plant["chart"], "tracts": planted, "fixed_other": witness["fixed_other"]})
    w177.write(INPUT, {"protocol": grid.section_pin(3), "challenges": challenges})
    w177.write(GRADE, {"pin": w177.digest(INPUT), "labels": labels})
    return {"challenges": len(challenges), "packets": len({r["packet"] for r in labels})}


def recolor(case):
    source = literal_source(case["rows"], case["periods"], case["initial_chart"])
    raw, accepted, _ = source_weight(source, case["windows"], case["matched_leg"])
    target = Fraction(*map(int, case["target"]))
    ratio = (raw * accepted) / target
    if ratio >= 1:
        return {"id": case["id"], "hit": True, "chart": case["initial_chart"],
                "initial_log10_ratio": log_ratio(ratio), "best_log10_ratio": log_ratio(ratio),
                "proposals": 0}
    offset = 202612032225000 - 202612031840000
    answer = optimize({**case, "id": case["id"] + offset})
    return {**answer, "id": case["id"]}


def solve():
    inputs = w177.read(INPUT)
    assert inputs["protocol"] == grid.section_pin(3)
    assert not SOLVED.exists()
    pin = w177.digest(INPUT)
    cases = inputs["challenges"]
    completed = 0

    def cap(_sig, _frame):
        raise SystemExit("1,200-second cumulative prior search cap reached")

    signal.signal(signal.SIGPROF, cap)
    signal.setitimer(signal.ITIMER_PROF, 1199.5)
    started = process_time()
    try:
        for case in cases:
            w177.append(SOLVED, {"pin": pin, **recolor(case)})
            completed += 1
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
        print(w177.json.dumps({"completed": completed, "total": len(cases),
                               "cpu_seconds": process_time() - started}))


def verify():
    public = w177.read(INPUT)
    assert public["protocol"] == grid.section_pin(3)
    grade = w177.read(GRADE)
    pin = w177.digest(INPUT)
    assert grade["pin"] == pin and len(grade["labels"]) == len(public["challenges"])
    results = rows_from_jsonl(SOLVED)
    assert len(results) <= len(public["challenges"])
    records = []
    for n, (case, planted) in enumerate(zip(public["challenges"], grade["labels"])):
        assert case["id"] == planted["id"]
        rows, periods, proposed = case["rows"], case["periods"], case["windows"]
        actual = planted["tracts"]
        cue = planted["cues"]
        absent = case["matched_leg"]
        plant = literal_source(rows, periods, planted["chart"])
        assert not any(mismatch_counts(plant, actual))
        assert any(mismatch_counts(plant, proposed))
        raw, rate, info = source_weight(plant, actual, absent)
        denominator = raw * rate * cue_weight(actual, cue)
        alt_cue = cue_weight(proposed, cue)
        assert Fraction(*map(int, case["target"])) == denominator / alt_cue

        def weight_of(chart):
            source = literal_source(rows, periods, chart)
            assert not any(mismatch_counts(source, proposed))
            raw, rate, details = source_weight(source, proposed, absent)
            return (raw * rate * alt_cue) / denominator, details

        initial, initial_info = weight_of(case["initial_chart"])
        entry = {"id": case["id"], "packet": planted["packet"], "fixed_other": planted["fixed_other"],
                 "cue_weights": [cue_weight(actual, cue), alt_cue], "initial_hit": initial >= 1,
                 "plant": info, "initial": initial_info, "initial_log10_ratio": log_ratio(initial)}
        if n < len(results):
            result = results[n]
            assert result["id"] == case["id"] and result["pin"] == pin
            best, details = weight_of(result["chart"])
            assert best >= initial
            assert (best >= 1) == result["hit"]
            assert math.isclose(result["best_log10_ratio"], log_ratio(best), abs_tol=1e-10)
            status = "competitive" if best >= 1 else "UNKNOWN"
            entry.update({**result, "best": details, "status": status})
        else:
            entry["status"] = "unrun"
        records.append(entry)
    hits = [record for record in records if record["status"] == "competitive"]
    initial_hits = [record for record in records if record["initial_hit"]]
    summary = {"counts": Counter(record["status"] for record in records),
               "proposals": sum(record.get("proposals", 0) for record in records),
               "initial_competitive": len(initial_hits), "initial_competitive_packets": len({
                   r["packet"] for r in initial_hits}),
               "competitive_packets": len({r["packet"] for r in hits}),
               "competitive_fixed_other_packets": len({r["packet"] for r in hits if r["fixed_other"]}),
               "tiny_occupancy_checks": tiny_replay()}
    w177.write(REPORT, {"pins": {"challenges": pin, "certificates": w177.digest(CERTIFICATES)},
                        **summary, "records": records})
    return summary


def same_source_weight(source, windows, omitted):
    a, _, width = windows[omitted - 1]
    matches = pair_count(source[0][a:a + width])
    counts = counts_by_partition(27, width)
    assert counts == counts_by_labels(27, width)
    exact_match = Fraction(counts[matches] - 1, 27 ** width)
    return 27 ** sum(w[2] for w in windows) * (1 - (1 - exact_match) ** 64)


def source_oracle(stem):
    packets, truth, absent = public_truth(stem)
    menu = w177.plant_menu()
    outcomes = []
    for plant in truth:
        if plant["arm"] != "two":
            continue
        packet = packets[plant["id"]]
        periods = w177.PERIODS[plant["tuple_index"]]
        source = literal_source(packet["rows"], periods, plant["chart"], tuple(map(tuple, plant["bank"])))
        actual = plant["tracts"]
        assert not any(mismatch_counts(source, actual))
        same_translation = [[window for window in menu if window[:2] == tuple(tract[:2])]
                            for tract in actual]
        compatible = []
        for candidate in product(*same_translation):
            if not any(mismatch_counts(source, candidate)):
                compatible.append(candidate)
        # Reconstruct the run of direct literal agreement from its disclosed start.
        independent = []
        for r, (a, b, _) in enumerate(actual, 1):
            bound = next((i for i in range(26 - max(a, b)) if source[0][a + i] != source[r][b + i]),
                         26 - max(a, b))
            legal = [(a, b, n) for n in range(12, min(18, bound) + 1)
                     if mask_contains((a, b, n), "hinted")]
            independent.append(legal)
        assert compatible == list(product(*independent))
        planted_pair = tuple(map(tuple, actual))
        assert planted_pair in compatible
        mass = {pair: same_source_weight(source, pair, absent[plant["seed"]]) for pair in compatible}
        observed = {pair: weight * cue_weight(pair, packet["lengths"]) for pair, weight in mass.items()
                    if cue_weight(pair, packet["lengths"])}
        best = max(observed.values())
        winners = [pair for pair, weight in observed.items() if weight == best]
        integrated_max, integrated_total = Fraction(0), Fraction(0)
        for cues in grid.PAIR_CUES:
            weights = [weight * cue_weight(pair, cues) for pair, weight in mass.items()]
            integrated_max += max(weights)
            integrated_total += sum(weights)
        assert integrated_total == 64 * sum(mass.values())
        outcomes.append({"id": plant["id"], "alternatives": compatible,
                         "observed_candidates": len(observed), "observed_winners": winners,
                         "exact": winners == [planted_pair],
                         "observed_posterior_true": float(observed[planted_pair] / sum(observed.values())),
                         "integrated_optimum": float(integrated_max / integrated_total)})
    return {"packets": len(outcomes), "ambiguous_before_cue": sum(len(r["alternatives"]) > 1 for r in outcomes),
            "ambiguous_after_cue": sum(r["observed_candidates"] > 1 for r in outcomes),
            "observed_exact": sum(r["exact"] for r in outcomes),
            "integrated_mean": sum(r["integrated_optimum"] for r in outcomes) / len(outcomes),
            "cases": outcomes}


def oracle():
    out = {cohort: source_oracle(cohort) for cohort in ("primary", *grid.COHORTS)}
    w177.write(ORACLE, out)
    return {cohort: {k: v for k, v in report.items() if k != "cases"}
            for cohort, report in out.items()}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("prepare", "solve", "verify", "oracle"))
    args = parser.parse_args()
    task = {"prepare": prepare, "solve": solve, "verify": verify, "oracle": oracle}[args.stage]
    start = perf_counter()
    print(w177.json.dumps({"result": task(), "wall_seconds": perf_counter() - start}, indent=2))
