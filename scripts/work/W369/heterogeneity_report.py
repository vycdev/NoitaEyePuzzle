"""Replay continuous bounds with independent backward likelihoods."""

from collections import Counter
import json
from math import exp, log, log1p
from pathlib import Path
import sys

from coverage_replay import avoid
from equal_replay import EMISSION, packet
from primary_report import read_table, wilson


ARMS = ("shared mixture", "q=.01", "q=.025", "q=.055", "q=.075", "q=.10",
        "equal weight", "independent panel rates")
DOSES = (1, 2, 4, 8, 16)


def log_mean(a, b):
    return max(a, b) + log1p(exp(-abs(a - b))) - log(2)


def rank_log_probabilities(panel, rates):
    bounds = [(int(a >= 41), int(b >= 41)) for a, b in zip(panel[24:-1], panel[25:])]
    likelihoods = []
    for rate in rates:
        lower = upper = 1.0
        for before, after in reversed(bounds):
            move_down = EMISSION[0, before, after]
            move_up = EMISSION[1, before, after]
            lower, upper = (
                move_down * (lower + rate * (upper - lower)),
                move_up * (upper + rate * (lower - upper)),
            )
        likelihoods.append(log((lower + upper) / 2))
    return likelihoods


def log_odds(p):
    return log(p) - log1p(-p)


def independently_rebuild(bounds):
    intervals = [(float(row["left"]), float(row["right"])) for row in bounds]
    limits = []
    raw_increments = []
    endpoint_q = [intervals[0][0]] + [right for _, right in intervals]
    midpoints = [1 / (1 + exp(-(log_odds(a) + log_odds(b)) / 2)) for a, b in intervals]

    def product_of_avoidance(counts, rate):
        p = 1.0
        for x in avoid(counts, rate):
            p *= x
        return p

    def missing_parts(rate):
        return 29 * product_of_avoidance((1, 0), rate), 30 * product_of_avoidance((0, 1), rate)

    endpoints = [missing_parts(q) for q in endpoint_q]
    for i, (left, right) in enumerate(intervals):
        bump = 802 * right * (1 - right) * (log_odds(right) - log_odds(left)) ** 2 / 8
        bad = sum(max(a, b) for a, b in zip(endpoints[i], endpoints[i + 1])) * exp(bump)
        assert abs(float(bounds[i]["coverage_lower"]) - (1 - bad)) < 2e-13
        assert abs(float(bounds[i]["log_padding"]) - (bump - log1p(-bad) + 1e-8)) < 2e-13
        limits.append(bump - log1p(-bad) + 1e-8)
        raw_increments.append(bump)
    midpoint_penalty = [-log1p(-sum(missing_parts(q))) for q in midpoints]
    return endpoint_q, midpoints, limits, raw_increments, midpoint_penalty


def audit(rows, selected, intervals, normalizers):
    a, mids, penalty, raw, midpoint_penalty = independently_rebuild(intervals)
    log_z_mix, log_z_iid, log_z_independent = map(log, normalizers)
    full_rate_grid = a + mids
    score_error = 0.0
    worst_margin = float("inf")
    n = 0
    with open(selected, "rb") as stream:
        for arm in range(8):
            for bundle in range(2):
                cumulative = [0.0 for _ in full_rate_grid]
                mixture = iid = independent = 0.0
                for dose in range(1, 17):
                    observations = packet(stream)
                    panels = [rank_log_probabilities(panel, full_rate_grid) for panel in observations]
                    log_probabilities = list(map(sum, zip(*panels)))
                    mixture += log_mean(log_probabilities[0], log_probabilities[32]) - log_z_mix
                    iid += -811 * log(82) - log_z_iid
                    independent += sum(log_mean(p[0], p[32]) for p in panels) - log_z_independent
                    cumulative = [x + y for x, y in zip(cumulative, log_probabilities)]
                    if dose not in DOSES:
                        continue
                    bounds = [max(cumulative[i], cumulative[i + 1]) + dose * penalty[i] for i in range(32)]
                    for i, bound in enumerate(bounds):
                        midpoint_value = cumulative[33 + i] + dose * midpoint_penalty[i]
                        worst_margin = min(worst_margin, bound - midpoint_value)
                    score = mixture - max(max(bounds), iid, independent)
                    key = (arm, bundle, dose)
                    score_error = max(score_error, abs(score - rows[key]["log_e"]))
                    n += 1
        assert not stream.read(1)
    assert score_error <= 2e-9 and worst_margin >= -1e-9
    return {
        "selected_bundles": n // len(DOSES),
        "replayed_bound_scores": n,
        "off_grid_checks": n * 32,
        "log_e_max_difference": score_error,
        "minimum_midpoint_envelope_margin": worst_margin,
        "per_packet_log_upper_padding_range": [min(penalty), max(penalty)],
        "per_packet_curve_correction_range": [min(raw), max(raw)],
    }


def main():
    path, selected, bounds_path, normalizers_path, output = sys.argv[1:]
    rows = {}
    cutoff = log(20.0)
    for row in read_table(path):
        arm, bundle, dose = (int(row[k]) for k in ("arm", "bundle", "dose"))
        assert (arm, bundle, dose) not in rows
        rows[arm, bundle, dose] = {
            "log_e": float(row["log_e"]),
            "background": int(row["background"]),
            "slow": int(row["slow"]),
            "proposals": int(row["proposals"]),
            "penalty": float(row["continuous_penalty"]),
        }
    assert len(rows) == 8 * 1024 * 5
    normalizers = tuple(map(float, Path(normalizers_path).read_text().split()))
    intervals = read_table(bounds_path)
    replayed = audit(rows, selected, intervals, normalizers)
    result = {}
    for dose in DOSES:
        result[dose] = {}
        for arm, name in enumerate(ARMS):
            values = [rows[arm, bundle, dose] for bundle in range(1024)]
            scores = [row["log_e"] for row in values]
            calls = sum(s >= cutoff for s in scores)
            result[dose][name] = {
                "calls": calls,
                "interval": wilson(calls, len(values)),
                "min_log_e": min(scores),
                "max_log_e": max(scores),
                "denominator_wins": dict(Counter(row["background"] for row in values)),
            }
            if name == "shared mixture":
                result[dose][name]["undiverse_bundles"] = sum(row["slow"] in (0, dose) for row in values)
                result[dose][name]["undiverse_calls"] = sum(
                    row["slow"] in (0, dose) and row["log_e"] >= cutoff for row in values
                )
    target = next((dose for dose in DOSES if result[dose][ARMS[0]]["calls"] >= 768
                   and all(result[dose][arm]["calls"] <= 64 for arm in ARMS[1:])), None)
    max_single = max(row["log_e"] for key, row in rows.items() if key[-1] == 1)
    assert max_single <= 1e-10
    payload = {
        "dose_results": result,
        "lowest_qualifying_dose": target,
        "maximum_single_packet_log_e": max_single,
        "generation_attempts": sum(row["proposals"] for key, row in rows.items() if key[-1] == 16),
        "off_grid_replay": replayed,
    }
    Path(output).write_text(json.dumps(payload, indent=2) + "\n")


if __name__ == "__main__":
    main()
