"""Equal-budget integer improvement of both sealed primary slipped objectives."""

from argparse import ArgumentParser
from collections import Counter
from math import fsum, isclose
from statistics import median
import warnings

import numpy as np
from scipy.optimize import OptimizeWarning

from objective_bound import audit_certs, encoded_roster
from opportunity import Opportunities
from optimize import Catalog, cell
from replay import group_edges, replay_parts, train_bank
from study import BULK, LENGTHS, MODES, PAIRS, RESULTS, SCALE, grade_arm, load, models
from study import predictive_parts, save, sha, total_cpu, utc


def objective(weights, groups):
    edges = group_edges(groups)
    return sum(int(w) for p, w in zip(PAIRS, weights, strict=True) if p in edges)


def primary_weights(bodies, opp, bank):
    observed = [predictive_parts(b, opp, bank) for b in bodies]
    order = sum(p[0] for p in observed)
    increment = sum(p[1] for p in observed)
    return {k: np.rint(SCALE * score).astype(np.int64) for k, score in zip(MODES, (order, order + increment), strict=True)}


def fit(training, primary, cal, opp):
    catalog = Catalog()
    selections = {}
    for language in training:
        bank = models(cal[language])
        output = []
        for train, first in zip(training[language], primary[language], strict=True):
            assert train["index"] == first["index"] and first["status"] == "complete"
            seed_rosters = {k: v["groups"] for k, v in first["picks"]["slipped"].items()}
            weights = primary_weights(train["bodies"]["slipped"], opp, bank)
            picks = {}
            for mode in MODES:
                other = "order" if mode == "timing" else "timing"
                assert objective(weights[mode], seed_rosters[mode]) == first["picks"]["slipped"][mode]["score"]
                start_value = objective(weights[mode], seed_rosters[mode])
                cross_value = objective(weights[mode], seed_rosters[other])
                incumbent = seed_rosters[other if cross_value > start_value else mode]
                attempt = cell(catalog, weights[mode], incumbent, incumbent, 0, 8)
                assert attempt["original_score"] == max(start_value, cross_value)
                if attempt["within_cell_cap"]:
                    roster, score = attempt["groups"], attempt["score"]
                else:
                    roster, score = incumbent, max(start_value, cross_value)
                assert objective(weights[mode], roster) == score
                picks[mode] = {"groups": roster, "score": int(score), "original_own_score": start_value,
                               "seed_score": max(start_value, cross_value), "certificate": attempt["cert"],
                               "within_cell_cap": attempt["within_cell_cap"], "solver": attempt["improvement"],
                               "cpu_seconds": attempt["cpu_seconds"]}
            output.append({"index": train["index"], "picks": picks})
            print(language, train["index"], {k: p["score"] - p["original_own_score"] for k, p in picks.items()}, flush=True)
        selections[language] = output
    return selections


def grade(training, held, fitted, cal, previous, first, opp):
    results = {}
    applications = []
    seen = set()
    for lang in training:
        bank = models(cal[lang])
        literal_bank = train_bank(cal[lang])
        rows = []
        for tr, ho, fit, bounds in zip(training[lang], held[lang], fitted[lang], previous[lang]["rows"], strict=True):
            assert tr["index"] == ho["index"] == fit["index"] == bounds["index"]
            weights = primary_weights(tr["bodies"]["slipped"], opp, bank)
            checked = [replay_parts(b, literal_bank, opp, seen) for b in tr["bodies"]["slipped"]]
            order = sum(r[0] for r in checked)
            timing = order + sum(r[1] - r[2] for r in checked)
            independent = {k: np.rint(SCALE * score).astype(np.int64) for k, score in zip(MODES, (order, timing), strict=True)}
            labels = {}
            upper = {}
            for mode, pick in fit["picks"].items():
                assert np.array_equal(weights[mode], independent[mode])
                roster = pick["groups"]
                encoded_roster(roster)
                labels[mode] = group_edges(roster)
                assert objective(independent[mode], roster) == pick["score"]
                cert = pick["certificate"]
                if cert is not None:
                    applications.append((pick, [0] * 83, independent[mode]))
                    upper[mode] = cert["upper"]
                    assert upper[mode] >= pick["score"]
            truth = ho["truth"]["slipped"][5:]
            bodies = ho["bodies"]["slipped"]
            metrics = grade_arm(fit["picks"], bodies, truth, opp, bank)
            independent_held = [replay_parts(body, literal_bank, opp, seen) for body in bodies]
            for mode in MODES:
                tp = sum(len(labels[mode] & group_edges(p)) for p in truth)
                total_gaps = sum(int(r[3].sum()) for r in independent_held)
                nll = fsum(r[2][i] if pair in labels[mode] else r[1][i]
                           for r in independent_held for i, pair in enumerate(PAIRS))
                assert tp == metrics[mode]["tp"] and total_gaps == metrics[mode]["gap_count"]
                assert isclose(nll / total_gaps, metrics[mode]["held_loss"], rel_tol=1e-12)
            timing_weights = independent["timing"]
            best_lower = max(bounds["timing_lower_bound"], objective(timing_weights, fit["picks"]["order"]["groups"]),
                             fit["picks"]["timing"]["score"])
            certified = [c["floor"] for c in bounds["cells"] if c["certificate"] is not None
                         and c["certificate"]["upper"] < best_lower and c["cpu_seconds"] <= 6]
            for record in bounds["cells"]:
                if record["floor"] in certified:
                    applications.append((record, encoded_roster(ho["pools"]), timing_weights))
            upper_edges = min([87, *(floor - 1 for floor in certified)])
            exact = {m: upper.get(m) == fit["picks"][m]["score"] for m in MODES}
            rows.append({"index": fit["index"], "metrics": metrics, "best_timing_lower": best_lower,
                         "new_excluded_floors": certified, "timing_true_edge_upper": upper_edges,
                         "exact_optimum": exact, "unconditioned_upper": upper})
        summaries = {"f1": {m: median(r["metrics"][m]["f1"] for r in rows) for m in MODES},
                     "held_loss_wins": sum(r["metrics"]["timing"]["held_loss"] < r["metrics"]["order"]["held_loss"] for r in rows),
                     "exact_optimum_counts": dict(Counter(m for r in rows for m, proved in r["exact_optimum"].items() if proved)),
                     "newly_excluded_floors": sum(len(r["new_excluded_floors"]) for r in rows),
                     "median_edge_upper": median(r["timing_true_edge_upper"] for r in rows),
                     "roster_changes": {m: sum(r["picks"][m]["groups"] != p["picks"]["slipped"][m]["groups"]
                                                for r, p in zip(fitted[lang], first[lang], strict=True)) for m in MODES},
                     "strict_objective_improvements": {m: sum(r["picks"][m]["score"] > r["picks"][m]["original_own_score"]
                                                               for r in fitted[lang]) for m in MODES},
                     "within_objective_budget": {m: sum(r["picks"][m]["within_cell_cap"] for r in fitted[lang]) for m in MODES}}
        summaries["f1_gain"] = summaries["f1"]["timing"] - summaries["f1"]["order"]
        summaries["meets_slipped_criterion"] = summaries["f1_gain"] >= .10 and summaries["held_loss_wins"] >= 18
        results[lang] = {"rows": rows, "summary": summaries}
    return {"audited_full_column_bounds": audit_certs(applications),
            "exposure_rows_replayed": len(seen), "languages": results}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("fit", "grade"))
    phase = parser.parse_args().phase
    warnings.filterwarnings("ignore", category=OptimizeWarning, message="Unrecognized options detected.*")
    started, cpu = utc(), total_cpu()
    draw = load(RESULTS / "draw.json")["commitments"]
    assert draw["training.json"] == sha(BULK / "training.json")
    assert draw["calibration.json"] == sha(RESULTS / "calibration.json")
    training = load(BULK / "training.json")
    cal = load(RESULTS / "calibration.json")
    primary_file = RESULTS / "selection.json"
    primary = load(primary_file)["tickets"]
    opp = Opportunities(max(LENGTHS))
    selection_file = RESULTS / "stronger_selection.json"
    if phase == "fit":
        results = fit(training, primary, cal, opp)
        path = selection_file
        payload = {"primary_selection_sha256": sha(primary_file), "train_sha256": draw["training.json"], "tickets": results}
    else:
        held_file = BULK / "held.json"
        assert sha(held_file) == draw["held.json"]
        fitted = load(selection_file)
        assert fitted["primary_selection_sha256"] == sha(primary_file) and fitted["train_sha256"] == draw["training.json"]
        bounds_file = RESULTS / "objective_bound.json"
        payload = grade(training, load(held_file), fitted["tickets"], cal, load(bounds_file)["languages"], primary, opp)
        payload.update({"selection_sha256": sha(selection_file), "prior_bounds_sha256": sha(bounds_file)})
        path = RESULTS / "stronger_grade.json"
    save(path, {"utc_started": started, "utc_finished": utc(), "cpu_seconds": total_cpu() - cpu, **payload})
    print(path.name, round(total_cpu() - cpu, 4), flush=True)


if __name__ == "__main__":
    main()
