"""Independently verify and grade the equal-exposure W405 comparison."""

import argparse
import csv
import heapq
import json
from collections import defaultdict
from itertools import chain
from math import fsum, log

from coverage_replay import chart_coverage, uniform_coverage
from diagnostic_report import ARMS, columns, log_metrics, probability_metrics
from geometry import NAMES, PROTECTED, WORK
from replay import (ALL, CHARTS, LABELS, RATES, RESULTS, SUFFIX_LENGTHS, chart_of,
                    literal_emissions, midpoint, rng_for, split_packet, ticket_tables, validate_packet, wilson)


LAYOUTS = ("long_2", "more_2", "long_4", "more_4")
METRICS = ("averaged_chart", "supplied_independent_only")
USED = (2, 4)
APPLICABLE = ({0, 1, 3}, {1})


def layout(heads, geometry):
    dose = 2 if geometry < 2 else 4
    if geometry % 2:
        return heads * dose, SUFFIX_LENGTHS * dose
    return heads, tuple(length * dose for length in SUFFIX_LENGTHS)


def backward_scaled(panels, classes):
    zero, one = literal_emissions(classes)
    components = []
    for panel in panels:
        probs = [(zero[p][g], one[p][g]) for p, g in zip(panel[PROTECTED - 1:], panel[PROTECTED:])]
        per_rate = []
        for switch in RATES:
            a = b = 1.
            stay = 1 - switch
            parts = []
            for i, (q0, q1) in enumerate(reversed(probs), 1):
                a, b = q0 * (stay * a + switch * b), q1 * (switch * a + stay * b)
                if i % 32 == 0:
                    mass = a + b
                    parts.append(log(mass))
                    a /= mass
                    b /= mass
            per_rate.append(fsum(parts) + log((a + b) / 2))
        components.append((*per_rate, midpoint(*per_rate[:2])))
    return tuple(fsum(x) for x in zip(*components))


def reconstruct(geometry, heads, widths, row):
    chart, law, phase, index = (int(row[k]) for k in ("true_chart", "law", "phase", "index"))
    rng = rng_for(405120521, 16 * geometry + 4 * chart + law, phase, index)
    tickets = ticket_tables(chart_of(LABELS, chart))
    for attempt in range(1, 1025):
        common = rng.choose(2) if law == 2 else 2
        result = []
        assignments = []
        for head, width in zip(heads, widths):
            assignment = -1 if law == 3 else rng.choose(2) if law == 1 else common
            assignments.append(assignment)
            panel = bytearray(head)
            if law == 3:
                for _ in range(width):
                    glyph = rng.choose(82)
                    panel.append(glyph + (glyph >= panel[-1]))
            else:
                state = rng.choose(2)
                for i in range(width):
                    if i and rng.choose(200) < (2, 20, 11)[assignment]:
                        state = 1 - state
                    choices = tickets[state][panel[-1]]
                    panel.append(choices[rng.choose(len(choices))])
            result.append(bytes(panel))
        if set(chain.from_iterable(panel[1:] for panel in result)) == ALL:
            assert attempt == int(row["attempts"])
            assert "".join(str(a + 1) for a in assignments) == row["assignment_plus_one"]
            return tuple(result)
    raise AssertionError("Independent exposure generation capped")


def check_sample(panels, heads, raw, coverage, equal, c):
    validate_packet(panels, heads)
    backward = [backward_scaled(panels, chart_of(LABELS, g)) for g in range(3)]
    primary_score = log_metrics(raw, coverage, equal, c)[0]
    alternate = log_metrics(backward, coverage, equal, c)[0]
    e = max(*(abs(x - y) for a, b in zip(raw, backward) for x, y in zip(a, b)),
            *(abs(a - b) for a, b in zip(primary_score, alternate)))
    assert e <= 1e-9, e
    return e


def collect(path, geometry, heads, widths, coverage, equal, examples):
    scores = defaultdict(list)
    audit_error = alternate_error = 0.
    checked = 0
    sample_lengths = tuple(PROTECTED + n for n in widths)
    with path.open(newline="") as handle:
        for ordinal, row in enumerate(csv.DictReader(handle, delimiter="\t")):
            phase, chart, law, i = (int(row[k]) for k in ("phase", "true_chart", "law", "index"))
            raw = columns(row)
            main = log_metrics(raw, coverage, equal, chart)[0]
            other = probability_metrics(raw, coverage, equal, chart)
            alternate_error = max(alternate_error, *(abs(main[k] - other[k]) for k in USED))
            cell = scores[phase, chart, law]
            assert len(cell) == i
            packed = tuple(main[k] for k in USED), tuple(other[k] for k in USED)
            attempts = int(row["attempts"])
            assignments = row["assignment_plus_one"]
            assert 1 <= attempts <= 1024 and len(assignments) == len(heads)
            assert set(assignments) <= ({"3"}, {"1", "2"}, {"1", "2"}, {"0"})[law]
            assert len(set(assignments)) == 1 or law == 1
            cell.append((ordinal, *packed, attempts, int(assignments[0]) - 1))
            if i < 8 or attempts > 1:
                actual = split_packet(examples.read(sum(sample_lengths)), sample_lengths)
                assert actual == reconstruct(geometry, heads, widths, row)
                audit_error = max(audit_error, check_sample(actual, heads, raw, coverage, equal, chart))
                checked += 1
    assert not examples.read(1) and alternate_error <= 1e-9 and len(scores) == 21
    for (phase, _, _), cell in scores.items():
        assert len(cell) == (2048 if phase == 4 else 1024)
    return scores, checked, audit_error, alternate_error


def calibrate(cohorts):
    nominal, alternate, owner, strata = {}, {}, set(), {}
    for (phase, chart, law), cell in cohorts.items():
        if phase != 4:
            continue
        for m, allowed in enumerate(APPLICABLE):
            if law not in allowed:
                continue
            cutoff, index = sorted((r[1][m], r[0]) for r in cell)[2027]
            alternate_cutoff = heapq.nlargest(21, (r[2][m] for r in cell))[-1]
            assert abs(cutoff - alternate_cutoff) <= 1e-9
            key = (m, chart if m else 0)
            nominal[key] = max(nominal.get(key, float("-inf")), cutoff)
            alternate[key] = max(alternate.get(key, float("-inf")), alternate_cutoff)
            owner.add(index)
            strata[METRICS[m], CHARTS[chart], ARMS[law]] = cutoff
    return nominal, alternate, owner, strata


def evaluate(cohorts, cutoff, alternate):
    results = {}
    for (phase, chart, law), cell in cohorts.items():
        if phase != 5:
            continue
        for k, m in enumerate(METRICS):
            unit = (k, chart if k else 0)
            bits = [x[1][k] > cutoff[unit] for x in cell]
            assert bits == [x[2][k] > alternate[unit] for x in cell]
            calls = sum(bits)
            data = {"n": len(cell), "calls": calls, "wilson95": wilson(calls, len(cell))}
            if law == 2:
                data["component"] = {q: {"n": sum(r[-1] == j for r in cell),
                                         "calls": sum(hit and r[-1] == j for r, hit in zip(cell, bits))}
                                     for j, q in enumerate((".01", ".10"))}
            results[m, CHARTS[chart], ARMS[law]] = data
    status = {}
    for m, nulls in zip(METRICS, APPLICABLE):
        specific = all(results[m, c, ARMS[i]]["calls"] <= 20 for c in CHARTS for i in nulls)
        power = all(results[m, c, "shared"]["calls"] >= 560 for c in CHARTS)
        status[m] = {"specific": specific, "powered": power, "qualified": specific and power}
    return results, status


def run(geometry, base_heads):
    heads, widths = layout(base_heads, geometry)
    prefix = f"exposure{geometry}"
    path = WORK / f"{prefix}.tsv"
    coverage_rows = (WORK / f"{prefix}_coverage.tsv").read_text().splitlines()
    coverage = [tuple(map(float, s.split()[1:])) for s in coverage_rows[:3]]
    equal_probability = float(coverage_rows[3].split()[1])
    equal = -sum(widths) * log(82) - log(equal_probability)
    norm_error = abs(equal_probability - uniform_coverage(heads, widths))
    for c, normal in enumerate(coverage):
        independent = chart_coverage(chart_of(LABELS, c), heads, widths)
        norm_error = max(norm_error, *(abs(a - b) for a, b in zip(normal, independent)))
    assert norm_error <= 1e-10, norm_error
    with (WORK / f"{prefix}_examples.bin").open("rb") as examples:
        cohorts, audited, error, agreement = collect(path, geometry, heads, widths, coverage, equal, examples)
    cutoff, alternate, owners, strata = calibrate(cohorts)
    checked_owners = 0
    with path.open(newline="") as handle:
        for ordinal, row in enumerate(csv.DictReader(handle, delimiter="\t")):
            if ordinal not in owners:
                continue
            actual = reconstruct(geometry, heads, widths, row)
            err = check_sample(actual, heads, columns(row), coverage, equal, int(row["true_chart"]))
            error = max(error, err)
            checked_owners += 1
    assert checked_owners == len(owners)
    reported, qualification = evaluate(cohorts, cutoff, alternate)
    return {"layout": LAYOUTS[geometry], "panels": len(heads), "suffix_cells": sum(widths),
            "generating_packets": sum(map(len, cohorts.values())),
            "calibration_cutoffs": {"_".join(k): v for k, v in strata.items()},
            "score_cutoff": {f"{METRICS[k]}_{CHARTS[c]}" if k else METRICS[k]: v for (k, c), v in cutoff.items()},
            "counts": {"_".join(k): v for k, v in reported.items()}, "status": qualification,
            "audit": {"example_replay": audited, "cutoff_owner_replay": checked_owners, "coverage_error": norm_error,
                      "backward_error": error, "alternate_score_error": agreement}}


def grade_dose(exposure):
    advantage = {}
    for metric in METRICS:
        differences = []
        for smaller, larger in zip(exposure[::2], exposure[1::2]):
            differences.append([larger["counts"][f"{metric}_{c}_shared"]["calls"]
                                - smaller["counts"][f"{metric}_{c}_shared"]["calls"] for c in CHARTS])
        values = tuple(chain.from_iterable(differences))
        specific = all(profile["status"][metric]["specific"] for profile in exposure)
        if specific and min(values) >= 103:
            winner = "more panels"
        elif specific and max(values) <= -103:
            winner = "longer suffixes"
        else:
            winner = None
        advantage[metric] = {"call_difference_more_minus_longer": differences, "sustained_winner": winner}
    return advantage


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("geometry", nargs="?", type=int, choices=range(4))
    args = cli.parse_args()
    if args.geometry is not None:
        layouts = [args.geometry]
    else:
        layouts = range(4)
    heads = split_packet((WORK / "head.bin").read_bytes(), (PROTECTED,) * len(NAMES))
    reports = []
    for geometry in layouts:
        result = run(geometry, heads)
        reports.append(result)
        print(json.dumps({"layout": LAYOUTS[geometry], "status": result["status"],
                          "audit": result["audit"]}), flush=True)
    if len(reports) == 4:
        advantage = grade_dose(reports)
        (RESULTS / "exposure.json").write_text(json.dumps({"exposure": reports, "advantage": advantage}, indent=2) + "\n")
        print(json.dumps(advantage, indent=2))


if __name__ == "__main__":
    main()
