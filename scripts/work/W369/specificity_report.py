"""Match likelihood scores to the three fixed background laws."""

import json
from math import exp, log, log1p
from pathlib import Path
import sys

from equal_replay import packet, panel_log_probabilities
from primary_report import read_table, wilson


def log_mean(a, b):
    return max(a, b) + log1p(exp(-abs(a - b))) - log(2)


def summary(rows, cut_original, cut_broad):
    n = len(rows)
    original = sum(row[0] > cut_original for row in rows)
    broad = sum(row[1] > cut_broad for row in rows)
    return {
        "n": n,
        "fixed_call_count": original,
        "fixed_rate_interval": wilson(original, n),
        "broader_call_count": broad,
        "broader_rate_interval": wilson(broad, n),
    }


def main():
    scores, replay, independent_coverage, coverages, output = sys.argv[1:]
    names = ("shared mixture", "fixed", "equal weight", "independent panel rates")
    groups = {(arm, phase): [] for arm in names for phase in ("0", "1")}
    components = {"slow": [], "fast": []}
    cov = json.loads(Path(coverages).read_text())
    probability = dict(cov["inclusion_exclusion"], **{"shared mixture": cov["shared_mixture"]})
    independent = float(Path(independent_coverage).read_text())
    assert abs(independent - probability["independent panel rates"]) < 1e-10
    worst = 0.0
    audited = 0
    with open(replay, "rb") as selected:
        for row in read_table(scores):
            name = names[int(row["arm"])]
            q01, q10, q055, independent_lp, iid_lp = (
                float(row[key]) for key in ("log_slow", "log_fast", "log_fixed", "log_independent", "log_iid")
            )
            if int(row["index"]) < 16:
                log_panel = [tuple(panel_log_probabilities(panel)) for panel in packet(selected)]
                expected = (*map(sum, zip(*log_panel)), sum(log_mean(a, b) for a, b, _ in log_panel), -811 * log(82))
                worst = max(worst, *(abs(a - b) for a, b in zip(expected, (q01, q10, q055, independent_lp, iid_lp))))
                audited += 1
            mixed = log_mean(q01, q10) - log(probability["shared mixture"])
            adjusted = [a - log(probability[control]) for a, control in zip(
                (q055, iid_lp, independent_lp), names[1:]
            )]
            original_score = mixed - adjusted[0], int(row["tie_fixed"])
            guarded_score = mixed - max(adjusted), int(row["tie_broad"])
            groups[name, row["phase"]].append((original_score, guarded_score))
            if name == "shared mixture" and row["phase"] == "1":
                components["slow" if row["component"] == "0" else "fast"].append((original_score, guarded_score))
        assert not selected.read(1)
    assert audited == 112 and worst <= 1e-10
    assert all(len(groups[arm, "0"]) == 2048 for arm in names[1:])
    assert all(len(groups[arm, "1"]) == 1024 for arm in names)
    cut_original = sorted(row[0] for row in groups["fixed", "0"])[1946]
    broader_cutoffs = {arm: sorted(row[1] for row in groups[arm, "0"])[1946] for arm in names[1:]}
    broad = max(broader_cutoffs.values())
    result = {
        "cut_original": cut_original,
        "cut_broader": broad,
        "broader_cutoffs_by_calibration_law": broader_cutoffs,
        "nominal_false_call_rate": 102 / 2049,
        "independent_coverage_dp": independent,
        "coverage_error": abs(independent - probability["independent panel rates"]),
        "replay_panels": audited * 9,
        "replay_log_likelihood_max_error": worst,
        "heldout": {arm: summary(groups[arm, "1"], cut_original, broad) for arm in names},
        "component": {name: summary(data, cut_original, broad) for name, data in components.items()},
    }
    result["qualification"] = (
        result["heldout"]["shared mixture"]["broader_call_count"] >= 512
        and all(result["heldout"][arm]["broader_call_count"] <= 64 for arm in names[1:])
    )
    Path(output).write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    main()
