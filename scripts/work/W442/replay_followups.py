"""Rebuild both follow-up geometries and replay all references and cohorts."""

import argparse
import hashlib
import json
import math
import time
from collections import Counter, defaultdict
from dataclasses import replace
from fractions import Fraction
from itertools import product

from replay import (BASE, PANELS, RESULTS, Sampler, independent_panels, parse_csv,
                    rules, selection, tally, write)


def prepare(panels, receipt):
    raw = parse_csv()
    diag_by_panel, halves, proofs = [], [], []
    for p, saved in zip(panels, receipt["geometry"]):
        assert p.name == saved["panel"]
        native_rows = defaultdict(list)
        for i, (row, _, _) in enumerate(raw[p.name]):
            native_rows[row].append(i)
        by_site = {i: ix for ix in p.buckets for i in ix}
        first_half = {i for row in native_rows.values() for i in row[:len(row) // 2]}
        groups = [part for ix in p.buckets
                  for part in ([j for j in ix if j in first_half], [j for j in ix if j not in first_half]) if part]
        assert groups == saved["half_buckets"]
        halves.append(replace(p, buckets=groups))
        by_graph = []
        impossible = 0
        for row, indices in sorted(native_rows.items()):
            if row + 1 not in native_rows:
                break
            below = native_rows[row + 1]
            for k, i in enumerate(indices):
                for l in (k - 1, k + 1):
                    if i in p.mask or not 0 <= l < len(below):
                        continue
                    j = below[l]
                    if j in p.mask:
                        continue
                    assert p.orientation[i] != p.orientation[j]
                    # The upper up-triangle and lower down-triangle use their
                    # apex slots. In the opposite orientation they use the
                    # same base slot, determined by the direction of the diagonal.
                    role = 2 if k % 2 == 0 else (0 if l > k else 1)
                    allowed = [(p.tape[x], p.tape[y])
                               for x, y in product(by_site[i], by_site[j]) if p.tape[x] != p.tape[y]]
                    if not allowed:
                        impossible += 1
                        continue
                    base = BASE[role]
                    match = sum(x // base % 5 == y // base % 5 for x, y in allowed)
                    by_graph.append([i, j, role, role, str(Fraction(match, len(allowed))), l > k])
        assert impossible == saved["structurally_equal_diagonals"]
        assert by_graph == saved["diagonal_contacts"]
        diag_by_panel.append(by_graph)
        proofs.append({"panel": p.name, "diagonal_contacts": len(by_graph),
                       "diagonal_raw_lags": dict(sorted(Counter(j - i for i, j, *_ in by_graph).items())),
                       "raw_equal_labels": sum(p.tape[i] == p.tape[j] for i, j, *_ in by_graph)})
    return halves, diag_by_panel, proofs


def setup_scores(panels, graphs, receipt):
    expected = [[[Fraction(0) for _ in range(3)] for _ in range(2)] for _ in range(2)]
    n = [[0, 0] for _ in range(2)]
    unit = math.lcm(*(Fraction(record[-2]).denominator for graph in graphs for record in graph))
    assert unit == receipt["diagonal_unit"]
    prepared = []
    for i, (p, graph) in enumerate(zip(panels, graphs)):
        g = int(i >= 6)
        grouped = [[], []]
        for a, b, orient, roles, _, exp in p.contacts:
            h = int(orient == "down")
            n[g][h] += 1
            for role, probability in enumerate(exp):
                expected[g][h][role] += Fraction(probability)
            assert all(x == y for x, y in roles)
            grouped[h].append((a, b, [BASE[axis] for axis, _ in roles]))
        diag = [(a, b, BASE[d], int(Fraction(bias) * unit)) for a, b, d, _, bias, _ in graph]
        prepared.append((grouped, diag))
    assert n == receipt["orientation_exposures"]
    assert expected == [[[Fraction(p) for p in row] for row in g] for g in receipt["orientation_expectations"]]
    return prepared, expected, n, unit


def count(prepared, labels):
    groups, diag = prepared
    h = []
    for contacts in groups:
        vals = [(labels[a], labels[b], places) for a, b, places in contacts]
        for r in range(3):
            h.append(sum(x // places[r] % 5 == y // places[r] % 5 for x, y, places in vals))
    hits, exposure, offset = 0, 0, 0
    for a, b, place, bias in diag:
        lhs, rhs = labels[a], labels[b]
        if lhs != rhs:
            exposure += 1
            offset += bias
            hits += lhs // place % 5 == rhs // place % 5
    return h + [hits, exposure, offset]


def group_counts(xs):
    return [[sum(col) for col in zip(*split)] for split in (xs[:6], xs[6:])]


def contrast(rows, exp, sizes, unit):
    h = []
    d = []
    for group, row in enumerate(rows):
        h.append([(row[0] - row[2] - exp[group][0][0] + exp[group][0][2]) / sizes[group][0],
                  (row[3] - row[5] - exp[group][1][0] + exp[group][1][2]) / sizes[group][1]])
        d.append((Fraction(row[6]) - Fraction(row[8], unit)) / row[7])
    return h, d


def primary(rows, expected, exposures):
    return selection([[r[k] + r[k + 3] for k in range(3)] for r in rows], expected, exposures)


def rank_tail(reference, actual):
    total = sum(reference.values())
    exceed = sum(n for score, n in reference.items() if score >= actual)
    return Fraction(exceed + 1, total + 1)


def null_replay(sampling_panels, prepared, exp, sizes, unit, expected, exposures, ref, draws):
    sampler = Sampler(sampling_panels, ref["seed"])
    hof, diag, pri = Counter(), Counter(), Counter()
    digest = hashlib.sha256()
    for i in range(draws):
        counts = group_counts([count(candidate, sampler.get(n, p, audit=(i % 97 == 0)))
                               for n, (candidate, p) in enumerate(zip(prepared, sampling_panels))])
        h, d = contrast(counts, exp, sizes, unit)
        hof[min(h[1])] += 1
        diag[d[1]] += 1
        pri[primary(counts, expected, exposures)[2]] += 1
        digest.update(("#".join(map(str, counts[0] + counts[1])) + "\n").encode())
    assert sampler.attempts == ref["proposed_accepted_by_panel"]
    assert digest.hexdigest() == ref["score_count_sha256"]
    return hof, diag, pri


def check_case(observed, exp, sizes, unit, nulls, recorded):
    assert observed == recorded["counts"]
    h, d = contrast(observed, exp, sizes, unit)
    assert [[float(x) for x in row] for row in h] == recorded["orientation_excess"]
    assert list(map(float, d)) == recorded["diagonal_excess"]
    m = list(map(min, h))
    assert list(map(float, m)) == recorded["horizontal_excess"]
    px = [rank_tail(arm[0], m[1]) for arm in nulls]
    py = [rank_tail(arm[1], d[1]) for arm in nulls]
    assert list(map(float, px)) == recorded["horizontal_p"]
    assert list(map(float, py)) == recorded["diagonal_p"]
    assert (min(m) > 0 and max(px) <= Fraction(1, 40)) == recorded["horizontal_call"]
    assert (min(d) > 0 and max(py) <= Fraction(1, 40)) == recorded["diagonal_call"]


def check_cohort(panels, halves, prepared, exp, sizes, unit, nulls, receipt):
    arms = ("horizontal", "diagonal", "serial", "blind")
    for record in receipt["calibration"]:
        sampler = Sampler(halves, record["seed"])
        digit = record["serial_digit"]
        scores = {key: [] for key in arms}
        for n, (p, setup) in enumerate(zip(halves, prepared)):
            options = []
            serial = []
            for _ in range(33):
                tape = sampler.get(n, p, audit=True)
                options.append(count(setup, tape))
                # Count the canonical digit directly, avoiding the rank-to-slot shortcut.
                serial.append(sum(tape[a] // BASE[digit] % 5 == tape[b] // BASE[digit] % 5
                                  for a, b, *_ in panels[n].contacts))
            objective = [[c[0] + c[3] for c in options], [c[6] for c in options], serial]
            for name, vec in zip(arms, objective + [[0] * 32 + [1]]):
                stop = 33 if name == "blind" else 32
                winner = max(range(stop), key=lambda i: (vec[i], -i))
                assert record["panels"][n]["winners"][name] == winner
                scores[name].append(options[winner])
            assert record["panels"][n]["attempts"] == sampler.attempts[n][0]
        for name, panel_scores in scores.items():
            check_case(group_counts(panel_scores), exp, sizes, unit, nulls, record["cases"][name])


def check_dose(panels, expected, exposures, values, receipt):
    for group in receipt["cohorts"]:
        target = group["target"] - 1
        summary = defaultdict(Counter)
        for case in group["cases"]:
            sampler = Sampler(panels, case["seed"])
            chosen = []
            for n, p in enumerate(panels):
                chosen.append([tally(p, sampler.get(n, p, audit=True)) for _ in range(32)])
            assert [r[0] for r in sampler.attempts] == case["panels_proposals"]
            for row in case["dose"]:
                k = row["k"]
                winners = [max(range(k), key=lambda i: (v[i][target], -i)) for v in chosen]
                counts = group_counts([v[i] for v, i in zip(chosen, winners)])
                assert row["choice"] == winners and row["observed_counts"] == counts
                selected, x, y = selection(counts, expected, exposures)
                p = rank_tail(values, y)
                assert row["selected_rank"] == selected + 1 and row["inclusive_tail"] == float(p)
                call = x > 0 and y > 0 and p <= Fraction(1, 20)
                assert row["call"] == call
                assert row["excess_rates_target"] == [float((h[target] - e[target]) / n[target])
                                                      for h, e, n in zip(counts, expected, exposures)]
                summary[k]["target_selected"] += selected == target
                summary[k]["target_calls"] += call and selected == target
                summary[k]["all_calls"] += call
        assert group["summary"] == [{"k": k, **counts} for k, counts in summary.items()]


def run(utc):
    started = time.perf_counter()
    eye = json.loads((RESULTS / "eye.json").read_bytes())
    original = json.loads((RESULTS / "followups.json").read_bytes())
    doses = json.loads((RESULTS / "dose.json").read_bytes())
    panels, _ = independent_panels(eye)
    expected, exposures = rules(panels)
    halves, graphs, proofs = prepare(panels, original)
    pre, exp, sizes, unit = setup_scores(panels, graphs, original)
    banks = []
    for sample, ref in zip((panels, halves), original["references"]):
        banks.append(null_replay(sample, pre, exp, sizes, unit, expected, exposures,
                                 ref, original["draws_per_arm"]))
        print(f"replayed null {ref['seed']}", flush=True)
    observed = group_counts([count(s, p.tape) for s, p in zip(pre, panels)])
    check_case(observed, exp, sizes, unit, banks, original["eye"])
    check_cohort(panels, halves, pre, exp, sizes, unit, banks, original)
    check_dose(panels, expected, exposures, banks[0][2], doses)
    write("replay_followups", {"utc": utc, "geometry": proofs,
                              "replayed_nulls": 2 * original["draws_per_arm"],
                              "replayed_matched_cohorts": len(original["calibration"]),
                              "replayed_dose_decisions": sum(len(g["cases"]) * len(g["summary"])
                                                             for g in doses["cohorts"])}, started)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--utc", required=True)
    run(parser.parse_args().utc)
