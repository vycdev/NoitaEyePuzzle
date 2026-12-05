"""Grade W405 follow-up 1 with independent ratios, cutoffs and replay."""

import csv
import heapq
import json
from collections import Counter, defaultdict
from itertools import chain
from math import exp, fsum, log
from pathlib import Path

from geometry import NAMES, PROTECTED, WORK
from replay import (CHARTS, LABELS, LIKELIHOODS, PACKET_SIZE, RESULTS, SUFFIX_LENGTHS, backward_scores,
                    chart_of, inclusion_exclusion, midpoint, split_packet, validate_packet, wilson)


ARMS = ("fixed", "independent", "shared", "equal")
METRICS = ("primary", "guarded_max", "averaged_chart", "supplied_chart", "supplied_independent_only")
CALIBRATION = ({0, 1}, {0, 1, 3}, {0, 1, 3}, {0, 1, 3}, {1})


def equal_forward(heads):
    seen = len(set(chain.from_iterable(row[1:] for row in heads)))
    mass = [0.] * 84
    mass[seen] = 1.
    for _ in range(sum(SUFFIX_LENGTHS)):
        nxt = [0.] * 84
        for k in range(seen, 84):
            nxt[k] += mass[k] * (k - 1) / 82
            if k < 83:
                nxt[k + 1] += mass[k] * (83 - k) / 82
        mass = nxt
    return mass[83]


def log_average(values):
    origin = max(values)
    return origin + log(fsum(exp(value - origin) for value in values) / len(values))


def log_metrics(raw, coverage, equal, supplied):
    shared, fixed, independent = [], [], []
    for logs, cover in zip(raw, coverage):
        shared.append(midpoint(logs[0], logs[1]) - log((cover[0] + cover[1]) / 2))
        fixed.append(logs[2] - log(cover[2]))
        independent.append(logs[3] - log(cover[3]))
    primary = [a - max(b, c) for a, b, c in zip(shared, fixed, independent)]
    guarded = [a - max(b, c, equal) for a, b, c in zip(shared, fixed, independent)]
    average = log_average(shared) - max(log_average(fixed), log_average(independent), equal)
    scores = (max(primary), max(guarded), average, guarded[supplied], shared[supplied] - independent[supplied])
    return scores, primary.index(max(primary))


def probability_metrics(raw, coverage, equal, supplied):
    # Work in relative probability so chart averages and divisor placement can
    # be compared with the separate log-space implementation above.
    scale = max(equal, *(cell for group in raw for cell in group))
    laws = []
    uniform = exp(equal - scale)
    for logs, cover in zip(raw, coverage):
        a, b, fixed, independent = [exp(p - scale) for p in logs]
        laws.append(((a + b) / (cover[0] + cover[1]), fixed / cover[2], independent / cover[3]))
    primary_ratio = max(a / max(b, c) for a, b, c in laws)
    guarded_ratio = max(a / max(b, c, uniform) for a, b, c in laws)
    shared_sum, fixed_sum, independent_sum = map(fsum, zip(*laws))
    average_ratio = shared_sum / max(fixed_sum, independent_sum, 3 * uniform)
    a, b, c = laws[supplied]
    return tuple(map(log, (primary_ratio, guarded_ratio, average_ratio, a / max(b, c, uniform), a / c)))


def coverage_data(heads):
    rows = (WORK / "diagnostic_coverage.tsv").read_text().splitlines()[1:]
    coverage = [tuple(map(float, text.split()[1:])) for text in rows[:3]]
    alternate = [inclusion_exclusion(chart_of(LABELS, c), heads) for c in range(3)]
    error = max(abs(a - b) for r, s in zip(coverage, alternate) for a, b in zip(r, s))
    equal = float(rows[-1].split()[1])
    assert error <= 1e-10 and abs(equal - equal_forward(heads)) <= 1e-10
    log_probability = -sum(SUFFIX_LENGTHS) * log(82) - log(equal)
    return coverage, log_probability, max(error, abs(equal - equal_forward(heads)))


def columns(row):
    return [tuple(float(row[f"{c}_{law}"]) for law in LIKELIHOODS) for c in range(3)]


def read_rows(path, coverage, equal):
    results = defaultdict(list)
    error = 0.
    with path.open(newline="") as handle:
        for ordinal, row in enumerate(csv.DictReader(handle, delimiter="\t")):
            phase, chart, law, i = (int(row[k]) for k in ("phase", "true_chart", "law", "index"))
            attempts = int(row["attempts"])
            assignment = row["assignment_plus_one"]
            assert len(assignment) == len(NAMES) and 1 <= attempts <= 1024
            if law in (0, 2, 3):
                assert len(set(assignment)) == 1
            assert set(assignment) <= (set("3"), set("12"), set("12"), set("0"))[law]
            source = columns(row)
            scores, winner = log_metrics(source, coverage, equal, chart)
            checked = probability_metrics(source, coverage, equal, chart)
            error = max(error, *(abs(a - b) for a, b in zip(scores, checked)))
            cell = results[(phase, chart, law)]
            assert len(cell) == i
            cell.append((ordinal, scores, checked, winner, int(assignment[0]) - 1, attempts))
    assert error <= 1e-9
    assert len(results) == 21
    for (phase, _, _), cell in results.items():
        assert len(cell) == (8192 if phase == 2 else 4096)
    return results, error


def calibrate(results):
    thresholds = []
    alternate = []
    owners = set()
    strata = {}
    for col, allowed in enumerate(CALIBRATION):
        bounds = defaultdict(list)
        checked_bounds = defaultdict(list)
        for (phase, chart, law), cell in results.items():
            if phase != 2 or law not in allowed:
                continue
            order = sorted((rec[1][col], rec[0]) for rec in cell)
            limit, owner = order[8110]
            checked = heapq.nlargest(82, (rec[2][col] for rec in cell))[-1]
            assert abs(checked - limit) <= 1e-9
            owners.add(owner)
            grouping = chart if col >= 3 else 0
            bounds[grouping].append(limit)
            checked_bounds[grouping].append(checked)
            strata[METRICS[col], CHARTS[chart], ARMS[law]] = limit
        thresholds.append({group: max(cutoffs) for group, cutoffs in bounds.items()})
        alternate.append({group: max(cutoffs) for group, cutoffs in checked_bounds.items()})
    return thresholds, alternate, owners, strata


def grade(results, thresholds, alternate):
    out = {}
    for (phase, chart, law), cell in results.items():
        if phase != 3:
            continue
        label = f"{CHARTS[chart]}_{ARMS[law]}"
        out[label] = {"n": len(cell), "rejections": sum(rec[-1] - 1 for rec in cell),
                      "primary_winners": dict(Counter(CHARTS[rec[3]] for rec in cell))}
        for col, name in enumerate(METRICS):
            grouping = chart if col >= 3 else 0
            cutoff = thresholds[col][grouping]
            call = [rec[1][col] > cutoff for rec in cell]
            assert call == [rec[2][col] > alternate[col][grouping] for rec in cell]
            count = sum(call)
            row = {"calls": count, "wilson95": wilson(count, len(cell))}
            if law == 2:
                row["component"] = {q: {"n": sum(rec[4] == c for rec in cell),
                                        "calls": sum(rec[4] == c and hit for rec, hit in zip(cell, call))}
                                    for c, q in enumerate((".01", ".10"))}
            if col == 0:
                row["winner_among_calls"] = dict(Counter(CHARTS[rec[3]] for rec, hit in zip(cell, call) if hit))
            out[label][name] = row
    qualified = {}
    for j, metric in enumerate(METRICS):
        qualified[metric] = all(out[f"{chart}_shared"][metric]["calls"] >= 2240 for chart in CHARTS) and all(
            out[f"{chart}_{law}"][metric]["calls"] <= 81
            for chart in CHARTS for law in (ARMS[k] for k in CALIBRATION[j]))
    material_improvement = {
        k: qualified[k] and all(out[f"{c}_shared"][k]["calls"] - out[f"{c}_shared"]["primary"]["calls"] >= 820 for c in CHARTS)
        for k in METRICS[1:3]
    }
    return out, qualified, material_improvement


def replay_selected(path, results, threshold_owners, coverage, equal, heads):
    ordinal_set = threshold_owners | {rec[0] for cell in results.values() for rec in cell[:12]}
    max_error = 0.
    count = 0
    binary_path = WORK / "diagnostic_packets.bin"
    assert binary_path.stat().st_size == PACKET_SIZE * sum(map(len, results.values()))
    with path.open(newline="") as rows, binary_path.open("rb") as binary:
        for ordinal, row in enumerate(csv.DictReader(rows, delimiter="\t")):
            if ordinal not in ordinal_set:
                continue
            count += 1
            binary.seek(PACKET_SIZE * ordinal)
            panels = split_packet(binary.read(PACKET_SIZE))
            validate_packet(panels, heads)
            raw = columns(row)
            backward = [backward_scores(panels, chart_of(LABELS, c)) for c in range(3)]
            a = log_metrics(raw, coverage, equal, int(row["true_chart"]))[0]
            b = log_metrics(backward, coverage, equal, int(row["true_chart"]))[0]
            max_error = max(max_error, *(abs(x - y) for r, s in zip(raw, backward) for x, y in zip(r, s)),
                            *(abs(x - y) for x, y in zip(a, b)))
    assert count == len(ordinal_set) and max_error <= 1e-9
    return {"audited_packets": count, "cutoff_owners": len(threshold_owners), "max_backward_error": max_error}


def main():
    path = WORK / "diagnostic.tsv"
    heads = split_packet((WORK / "head.bin").read_bytes(), (PROTECTED,) * len(NAMES))
    coverage, equal, norm_error = coverage_data(heads)
    results, score_error = read_rows(path, coverage, equal)
    thresholds, alternate, owners, strata = calibrate(results)
    scores, qualified, material = grade(results, thresholds, alternate)
    audit = replay_selected(path, results, owners, coverage, equal, heads)
    audit.update({"coverage_error": norm_error, "alternate_score_error": score_error})
    report = {"cutoffs": dict(zip(METRICS, thresholds)), "stratum_cutoffs": {"_".join(k): v for k, v in strata.items()},
              "fresh": scores, "qualified": qualified, "material_improvement": material, "audit": audit,
              "equal_weight_log_likelihood": equal, "sampled_packets": sum(map(len, results.values()))}
    (RESULTS / "diagnostic.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"qualified": qualified, "material_improvement": material,
                      "calls": {key: [rec[m]["calls"] for m in METRICS] for key, rec in scores.items()},
                      "audit": audit}, indent=2))


if __name__ == "__main__":
    main()
