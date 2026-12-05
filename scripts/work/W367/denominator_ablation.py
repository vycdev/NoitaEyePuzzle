"""Isolate the empirical versus exact denominator on the sealed W367 cohort."""

from argparse import ArgumentParser
from math import fsum, isclose
from statistics import median
import subprocess

import numpy as np

from study import ARMS, BULK, LENGTHS, PAIRS, RESULTS, SCALE, load, models, native
from study import predictive_parts, same_pairs, save, sha, total_cpu, utc
from opportunity import Opportunities
from replay import group_edges, replay_parts, train_bank


def fit(tickets, primary, banks, opp):
    result = {}
    for language, training in tickets.items():
        fitted = []
        for train, main in zip(training, primary[language], strict=True):
            assert train["index"] == main["index"]
            start = total_cpu()
            chosen = {}
            for arm, bodies in train["bodies"].items():
                parts = [predictive_parts(b, opp, banks[language], empirical=True) for b in bodies]
                order = np.stack([r[0] for r in parts]).sum(axis=0)
                gaps = np.stack([r[1] for r in parts]).sum(axis=0)
                weights = np.rint(SCALE * (order + gaps)).astype(np.int64)
                try:
                    chosen[arm] = native(weights, train["seed"], main["per_fit_cap"])
                except subprocess.TimeoutExpired:
                    chosen[arm] = {"status": "capped", "cause": "owned child watchdog"}
            status = "complete" if all(r["status"] == "complete" for r in chosen.values()) else "capped"
            fitted.append({"index": train["index"], "status": status, "picks": chosen,
                           "cpu_seconds": total_cpu() - start})
        result[language] = fitted
    return result


def grade_arm(main, extra, bodies, truth, bank, opp):
    labels = {k: same_pairs(v["groups"]) for k, v in main.items()}
    labels["empirical"] = same_pairs(extra["groups"])
    checks = {k: {"true_edges": 0, "loss": {law: [] for law in ("opportunity", "empirical")}}
              for k in (*labels, "oracle", "all_different")}
    events = 0
    for body, roster in zip(bodies, truth, strict=True):
        true = same_pairs(roster)
        pairs = {**labels, "oracle": true, "all_different": np.zeros(len(PAIRS), dtype=bool)}
        parts = {law: predictive_parts(body, opp, bank, empirical=(law == "empirical"))
                 for law in ("opportunity", "empirical")}
        events += parts["opportunity"][-1]
        for mode, picked in pairs.items():
            checks[mode]["true_edges"] += int((picked & true).sum())
            for law, values in parts.items():
                _, gain, baseline, _, _ = values
                checks[mode]["loss"][law].append(baseline - float(gain[picked].sum()))
    for mode, row in checks.items():
        row["f1"] = row["true_edges"] / 348
        row["loss"] = {law: fsum(values) / events for law, values in row["loss"].items()}
    return {"events": events, "models": checks}


def summary(rows):
    comparisons = {}
    for arm in ARMS:
        data = [r["arms"][arm]["models"] for r in rows if r["status"] == "complete"]
        if not data:
            comparisons[arm] = {"n": 0}
            continue
        med_f1 = {mode: median(r[mode]["f1"] for r in data) for mode in data[0]}
        comparisons[arm] = {"n": len(data), "median_f1": med_f1,
                            "opportunity_f1_increment": med_f1["timing"] - med_f1["empirical"], "banks": {}}
        for law in ("opportunity", "empirical"):
            def loss(row, method):
                return row[method]["loss"][law]

            wins = [loss(r, "timing") < loss(r, "empirical") for r in data]
            comparisons[arm]["banks"][law] = {
                "median_loss": {k: median(loss(r, k) for r in data) for k in data[0]},
                "opportunity_beats_empirical": sum(wins),
                "empirical_beats_order": sum(loss(r, "empirical") < loss(r, "order") for r in data),
                "opportunity_beats_order": sum(loss(r, "timing") < loss(r, "order") for r in data),
                "combined_flags": sum(w and r["timing"]["true_edges"] - r["empirical"]["true_edges"] >= 35
                                      for w, r in zip(wins, data, strict=True)),
            }
    slip = comparisons["slipped"]
    qualified = (all(v["n"] == 24 for v in comparisons.values()) and slip["opportunity_f1_increment"] >= .10
                 and slip["banks"]["empirical"]["opportunity_beats_empirical"] >= 18
                 and all(comparisons[k]["banks"]["empirical"]["combined_flags"] <= 2 for k in ("panel", "clock")))
    return {"by_arm": comparisons, "qualified": qualified}


def grade(held, primary, extra, banks, opp):
    results = {}
    for lang in held:
        rows = []
        for ho, first, second in zip(held[lang], primary[lang], extra[lang], strict=True):
            assert ho["index"] == first["index"] == second["index"]
            complete = first["status"] == second["status"] == "complete"
            arms = {a: grade_arm(first["picks"][a], second["picks"][a], ho["bodies"][a],
                                 ho["truth"][a][5:], banks[lang], opp) for a in ARMS} if complete else {}
            rows.append({"index": ho["index"], "status": "complete" if complete else "capped", "arms": arms})
        results[lang] = rows
    return results


def audit(training, held, primary, extra, results, cals, opp):
    seen = set()
    cases = rosters = gap_events = 0
    for lang in held:
        bank = train_bank(cals[lang])
        for tr, ho, first, second, result in zip(training[lang], held[lang], primary[lang],
                                                  extra[lang], results[lang], strict=True):
            assert tr["index"] == ho["index"] == first["index"] == second["index"] == result["index"]
            if result["status"] != "complete":
                continue
            cases += 1
            for arm in ARMS:
                fit = second["picks"][arm]
                assert sorted(map(len, fit["groups"])) == [3] * 25 + [4, 4]
                assert sorted(g for b in fit["groups"] for g in b) == list(range(83))
                picks = {"empirical": group_edges(fit["groups"]), "all_different": set(),
                         **{k: group_edges(v["groups"]) for k, v in first["picks"][arm].items()}}
                checked = [replay_parts(b, bank, opp, seen, ratios="empirical") for b in tr["bodies"][arm]]
                weights = np.stack([a[0] for a in checked]).sum(axis=0)
                weights += np.stack([a[1] - a[2] for a in checked]).sum(axis=0)
                value = sum(round(float(weights[j]) * SCALE) for j, p in enumerate(PAIRS) if p in picks["empirical"])
                assert value == fit["score"]
                rosters += 1
                arm_result = result["arms"][arm]
                for law in ("opportunity", "empirical"):
                    total = 0
                    losses = {k: [] for k in (*picks, "oracle")}
                    overlap = {k: 0 for k in losses}
                    for body, key in zip(ho["bodies"][arm], ho["truth"][arm][5:], strict=True):
                        truth = group_edges(key)
                        _, different, same, hist = replay_parts(body, bank, opp, seen, ratios=law)
                        total += int(hist.sum())
                        for k, chosen in {**picks, "oracle": truth}.items():
                            losses[k].append(fsum(same[j] if p in chosen else different[j] for j, p in enumerate(PAIRS)))
                            overlap[k] += len(chosen & truth)
                    assert total == arm_result["events"]
                    gap_events += total
                    for k, loss in losses.items():
                        resolved = arm_result["models"][k]
                        assert resolved["true_edges"] == overlap[k] and resolved["f1"] == overlap[k] / 348
                        assert isclose(resolved["loss"][law], fsum(loss) / total, rel_tol=1e-12)
    return {"cases": cases, "new_rosters": rosters, "held_gap_bank_evaluations": gap_events,
            "exact_rows_rechecked": len(seen)}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("fit", "grade", "audit"))
    phase = parser.parse_args().phase
    started, cpu = utc(), total_cpu()
    opp = Opportunities(max(LENGTHS))
    draws = load(RESULTS / "draw.json")["commitments"]
    assert draws["calibration.json"] == sha(RESULTS / "calibration.json")
    cals = load(RESULTS / "calibration.json")
    banks = {k: models(v) for k, v in cals.items()}
    selection_file = RESULTS / "selection.json"
    primary = load(selection_file)["tickets"]
    fitted_file = RESULTS / "denominator_fit.json"
    grade_file = RESULTS / "denominator_grade.json"
    if phase == "fit":
        assert draws["training.json"] == sha(BULK / "training.json")
        selected = fit(load(BULK / "training.json"), primary, banks, opp)
        payload = {"first_five_sha256": draws["training.json"], "primary_sha256": sha(selection_file),
                   "tickets": selected}
        path = fitted_file
    else:
        assert draws["held.json"] == sha(BULK / "held.json")
        fits = load(fitted_file)
        assert fits["primary_sha256"] == sha(selection_file)
        assert fits["first_five_sha256"] == draws["training.json"]
        held = load(BULK / "held.json")
        if phase == "grade":
            rows = grade(held, primary, fits["tickets"], banks, opp)
            payload = {"fit_sha256": sha(fitted_file), "held_sha256": draws["held.json"],
                       "rows": rows, "summary": {k: summary(v) for k, v in rows.items()}}
            path = grade_file
        else:
            graded = load(grade_file)
            assert graded["fit_sha256"] == sha(fitted_file) and graded["held_sha256"] == draws["held.json"]
            assert draws["training.json"] == sha(BULK / "training.json")
            payload = audit(load(BULK / "training.json"), held, primary, fits["tickets"], graded["rows"], cals, opp)
            path = RESULTS / "denominator_audit.json"
    save(path, {"utc_started": started, "utc_finished": utc(), "cpu_seconds": total_cpu() - cpu, **payload})
    print(path.name, round(total_cpu() - cpu, 4), flush=True)


if __name__ == "__main__":
    main()
