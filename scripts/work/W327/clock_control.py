"""Attribute the clock-control loss gain and extract integer-certified F1 ceilings."""

from collections import Counter, defaultdict
from fractions import Fraction
from math import fsum, isclose, log
from random import Random
from statistics import median
from time import process_time

import numpy as np

from audit import group_edges, literal_features
from bench import BULK, N, PAIR_ID, PAIRS, RESULTS, features, load, probabilities, save, sha, utc


def cap_f1():
    proof = load(RESULTS / "optimization.json")
    audit = load(RESULTS / "optimization_verify.json")
    assert audit["optimization_sha256"] == sha(RESULTS / "optimization.json")
    main = load(RESULTS / "main.json")
    limits = []
    for row in proof["packets"]:
        cells = row["cells"]
        receipt = cells["gap_at_f1_floor"]["cert"]
        price = receipt["lambda"] if receipt else 0
        if price <= 0 or not cells["gap_at_f1_floor"]["within_cell_cap"]:
            limits.append(87)
            continue
        cutoff = receipt["floor"]
        fixed = sum(receipt["label_prices"]) + 25 * receipt["size_prices"][0] + 2 * receipt["size_prices"][1]
        lower = cells["gap"]["score"]
        assert fixed == receipt["upper"] + price * cutoff
        maximum = min(87, (fixed - lower) // price)
        assert maximum == min(87, cutoff + (receipt["upper"] - lower) // price)
        assert price * maximum <= fixed - lower
        assert maximum == 87 or price * (maximum + 1) > fixed - lower
        limits.append(maximum)
    med_cap = median(Fraction(c, 87) for c in limits)
    baseline = median(Fraction(d["metrics"]["visit"]["marginal"]["tp"], 348) for d in main["graded"])
    assert float(baseline) == main["summary"]["visit"]["median_f1"]["marginal"]
    cutoff = baseline + Fraction(1, 10)
    return {"upper_true_edges": limits, "median_f1_upper": str(med_cap), "marginal_median_f1": str(baseline),
            "improvement_upper": str(med_cap - baseline), "primary_f1_floor_unreachable": med_cap < cutoff}


def clock_types(key, phase):
    types = [None] * N
    for block, p in zip(key, phase, strict=True):
        m = len(block)
        for t, x in enumerate(block):
            types[x] = (m, (t - p) % m)
    assert None not in types
    return types


def phase_fit(i, tag, train, truth, fit, cal, grading):
    key, phase = truth["pools"], truth["starts"]
    types = clock_types(key, phase)
    observed = [set() for _ in range(N)]
    positions = 0
    for body in train["arms"]["clock"] + truth["arms"]["clock"]:
        for p, label in enumerate(body):
            m, residue = types[label]
            observed[label].add((m, p % m))
            assert p % m == residue
            positions += 1
    assert all(not x or x == {y} for x, y in zip(observed, types))
    body_features = []
    literal_bank = []
    for body in truth["arms"]["clock"]:
        h, _ = features(body)
        literal, _ = literal_features(body)
        assert np.array_equal(h, literal)
        body_features.append(h)
        literal_bank.append(literal)
    bank = sum(body_features)
    counts = int(bank.sum())
    ln = np.log(np.array(cal["gap"][1]) / np.array(cal["gap"][0]))
    gain = bank @ ln
    manual = [log(x / y) for x, y in zip(cal["gap"][1], cal["gap"][0])]
    literal_gain = [fsum(int(q) * p for q, p in zip(column, manual)) for column in sum(literal_bank)]
    assert np.allclose(literal_gain, gain, rtol=0, atol=1e-12)
    defs = fit["selected"]["clock"]
    selected = {k: np.asarray(sorted(group_edges(v["groups"]))) for k, v in defs.items()}
    edge_pair_ids = {k: PAIR_ID[v[:, 0], v[:, 1]] for k, v in selected.items()}
    contrast = float((gain[edge_pair_ids["gap"]].sum() - gain[edge_pair_ids["marginal"]].sum()) / counts)
    reported = grading["metrics"]["clock"]
    assert abs(contrast - (reported["marginal"]["loss"] - reported["gap"]["loss"])) < 2e-15
    totals = Counter(x for body in train["arms"]["clock"] for x in body)
    flat_count = {x: sum(totals[x] >= b for b in (1, 2, 3, 5, 8, 13)) for x in range(N)}
    strata = []
    for include_count in (False, True):
        group = defaultdict(list)
        for x, label in enumerate(types):
            signature = (*label, flat_count[x]) if include_count else label
            group[signature].append(x)
        strata.append([values for _, values in sorted(group.items())])
    phase_relation = {
        k: Counter(str(tuple(sorted((types[a], types[b])))) for a, b in v) for k, v in selected.items()
    }
    truth_mask = np.array([p in group_edges(key) for p in PAIRS])
    return {"index": i, "cohort": tag, "train_and_held_clock_positions": positions, "gaps": counts,
            "original_advantage": contrast, "gain": gain, "literal_gain": literal_gain,
            "selected": selected, "phase_relation": phase_relation,
            "strata": strata, "truth_mask": truth_mask}


def relabel(order, rng):
    permutation = list(range(N))
    for labels in order:
        assigned = rng.sample(labels, len(labels))
        for a, b in zip(labels, assigned, strict=True):
            permutation[a] = b
    assert len(set(permutation)) == N
    return np.asarray(permutation)


def compare(tag, cohort_index):
    flat = tag == "flat"
    first = ("flat_" if flat else "")
    draw_path = RESULTS / (first + "draw.json")
    train_path = BULK / (first + "train.json")
    hold_path = BULK / ("flat_held.json" if flat else "held_and_truth.json")
    grade_path = RESULTS / ("flat_graded.json" if flat else "main.json")
    cal_path = RESULTS / (first + "calibration.json")
    draw = load(draw_path)
    assert draw["train_sha256"] == sha(train_path)
    assert draw["held_sha256"] == sha(hold_path)
    cals = load(cal_path)
    cal = ({k: probabilities(v) for k, v in cals["counts"].items()} if flat
           else cals["probabilities_other_then_same"])
    picks = load(RESULTS / (first + "selection.json"))["fit"]
    rows = []
    for i, (tr, ho, fit, evaluation) in enumerate(zip(
            load(train_path), load(hold_path), picks, load(grade_path)["graded"], strict=True)):
        assert fit["status"] == evaluation["status"] == "complete"
        rows.append(phase_fit(i, tag, tr, ho, fit, cal, evaluation))

    actual = fsum(x["original_advantage"] for x in rows) / len(rows)
    sampled = []
    for variant in range(2):
        null = []
        f1_null = []
        for i in range(399):
            rng = Random(32780000 + 100000 * cohort_index + 10000 * variant + i)
            gains, alternative, pool_hits = [], [], []
            for row in rows:
                perm = relabel(row["strata"][variant], rng)
                ids = {}
                for k, edges in row["selected"].items():
                    ids[k] = PAIR_ID[perm[edges[:, 0]], perm[edges[:, 1]]]
                gap_ids, marginal_ids = ids["gap"], ids["marginal"]
                g = row["gain"]
                gains.append(float((g[gap_ids].sum() - g[marginal_ids].sum()) / row["gaps"]))
                exact = row["literal_gain"]
                terms = [exact[j] for j in gap_ids] + [-exact[j] for j in marginal_ids]
                alternative.append(fsum(terms) / row["gaps"])
                pool_hits.append(int(row["truth_mask"][gap_ids].sum()))
            score = fsum(gains) / len(rows)
            replayed = fsum(alternative) / len(rows)
            assert isclose(score, replayed, abs_tol=1e-14)
            null.append(replayed)
            f1_null.append(sum(pool_hits) / (87 * len(rows)))
        ordered = sorted(null)
        middle = median(ordered)
        interval = [ordered[9], ordered[389]]
        fraction = middle / actual
        sampled.append({
            "actual": actual, "sham_median": middle, "middle_95pct": interval, "median_fraction": fraction,
            "mostly_reproduced": fraction >= .75 and interval[0] <= actual <= interval[1],
            "upper_tail": (1 + sum(g >= actual - 1e-14 for g in null)) / 400,
            "sham_gap_f1_median": median(f1_null), "sham_advantages": null,
        })
    relation = {k: sum((r["phase_relation"][k] for r in rows), Counter()) for k in ("gap", "marginal")}
    brief = {"cohort": tag, "clock_glyphs": sum(r["train_and_held_clock_positions"] for r in rows),
             "held_gap_events": sum(r["gaps"] for r in rows), "phase_edges": relation,
             "phase_only": sampled[0], "phase_and_count": sampled[1]}
    return brief


def main():
    start = utc()
    cpu_start = process_time()
    cohorts = [compare(label, i) for i, label in enumerate(("main", "flat"))]
    tests = [c[k] for c in cohorts for k in ("phase_only", "phase_and_count")]
    maximum = 0
    for rank, record in enumerate(sorted(tests, key=lambda x: x["upper_tail"])):
        maximum = max(maximum, (len(tests) - rank) * record["upper_tail"])
        record["holm"] = min(1.0, maximum)
    cap = cap_f1()
    save(RESULTS / "clock_control.json", {
        "utc_started": start, "utc_finished": utc(), "cpu_seconds": process_time() - cpu_start,
        "clock_cohorts": cohorts, "gap_fit_cap": cap, "null_draws_per_menu_cell": 399,
    })
    for cohort in cohorts:
        print(cohort["cohort"], [
            {k: v for k, v in cohort[variant].items() if k != "sham_advantages"}
            for variant in ("phase_only", "phase_and_count")
        ], flush=True)
    print("median F1 cap", cap, flush=True)


if __name__ == "__main__":
    main()
