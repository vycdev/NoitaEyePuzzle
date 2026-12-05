"""Audit the frozen W405 generator, likelihood, cutoff and carrier geometry."""

import argparse
import csv
import json
from collections import Counter, defaultdict
from fractions import Fraction
from functools import lru_cache
from hashlib import sha256
from itertools import chain, product
from math import comb, exp, fsum, log, log1p, prod, sqrt
from pathlib import Path
import struct
import sys

from geometry import LENGTHS, NAMES, PROTECTED, WORK, digits, physical_cells


sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "W369"))
from source_replay import MT64, mix  # Independent implementation from W369's audit.


RESULTS = WORK.parents[1] / "results/work/W405"
LABELS = tuple(range(83))
ALL = frozenset(LABELS)
CHARTS = ("first", "middle", "last")
LAWS = ("fixed", "independent", "shared")
RATES = (.01, .10, .055)
LIKELIHOODS = ("slow", "fast", "fixed", "independent")
SUFFIX_LENGTHS = tuple(n - PROTECTED for n in LENGTHS)
PACKET_SIZE = sum(LENGTHS)


def chart_of(permutation, digit_index):
    return tuple(int(digits(x)[digit_index] in (2, 3, 4)) for x in permutation)


def split_packet(raw, lengths=LENGTHS):
    assert len(raw) == sum(lengths)
    cursor = 0
    rows = []
    for size in lengths:
        rows.append(raw[cursor:cursor + size])
        cursor += size
    return tuple(rows)


def validate_packet(panels, heads):
    assert all(row[:PROTECTED] == head for row, head in zip(panels, heads))
    assert all(row[1] == 66 and all(a != b for a, b in zip(row[1:], row[2:])) for row in panels)
    assert frozenset(chain.from_iterable(row[1:] for row in panels)) == ALL


def physical_round_trip(panels, layout):
    count = 0
    for panel, name in zip(panels, NAMES):
        geometry = layout[name]
        rows = [[-1] * n for n in geometry["spans"]]
        for value, coords in zip(panel, geometry["coords"]):
            for (r, c), digit in zip(coords, digits(value)):
                assert rows[r][c] == -1
                rows[r][c] = digit
        triples = [d for _, d in physical_cells(rows)]
        assert len(triples) == len(panel)
        assert all(min(t) >= 0 and int("".join(map(str, t)), 5) == value for t, value in zip(triples, panel))
        assert all(min(row) >= 0 for row in rows)
        count += len(panel)
    return count


def weight(state, group):
    return (3, 1)[state != group]


def midpoint(a, b):
    return max(a, b) + log1p(exp(-abs(a - b))) - log(2)


@lru_cache(maxsize=600)
def literal_emissions(classes):
    # Sum explicit per-label weights after excluding each possible predecessor.
    values = tuple(tuple(weight(s, g) for g in classes) for s in (0, 1))
    totals = [sum(w) for w in values]
    result = []
    for s, w in enumerate(values):
        table = []
        for before in range(len(classes)):
            total = sum(v for i, v in enumerate(w) if i != before)
            assert total == totals[s] - w[before]
            table.append(tuple(val / total if i != before else 0 for i, val in enumerate(w)))
        result.append(tuple(table))
    return result


def backward_scores(panels, classes):
    emission0, emission1 = literal_emissions(classes)
    panel_scores = []
    for panel in panels:
        emissions = [(emission0[prior][now], emission1[prior][now])
                     for prior, now in zip(panel[PROTECTED - 1:], panel[PROTECTED:])]
        logps = []
        for switch in RATES:
            stay = 1 - switch
            a = b = 1.0
            for e0, e1 in reversed(emissions):
                a, b = e0 * (stay * a + switch * b), e1 * (stay * b + switch * a)
            logps.append(log((a + b) / 2))
        panel_scores.append((*logps, midpoint(logps[0], logps[1])))
    return tuple(fsum(column) for column in zip(*panel_scores))


def contrast(raw, coverage):
    shared = midpoint(raw[0], raw[1]) - log((coverage[0] + coverage[1]) / 2)
    return shared - (raw[2] - log(coverage[2])), shared - (raw[3] - log(coverage[3]))


@lru_cache(maxsize=None)
def survival(sizes, omit, start, rate):
    """Four-state killed chain for avoiding a particular unseen subset."""
    transitions = []
    states = tuple(product(range(2), repeat=2))
    for dest_group, dest_state in states:
        row = []
        for prev_group, prev_state in states:
            allowed = sizes[dest_group] - omit[dest_group] - (dest_group == prev_group)
            den = sum(n * weight(dest_state, c) for c, n in enumerate(sizes)) - weight(dest_state, prev_group)
            move = rate if prev_state != dest_state else 1 - rate
            row.append(allowed * weight(dest_state, dest_group) * move / den)
        transitions.append(tuple(row))
    current = [0., 0., 0., 0.]
    current[2 * start] = current[2 * start + 1] = .5
    by_width = [1.]
    for _ in range(max(SUFFIX_LENGTHS)):
        a, b, c, d = current
        current = [a * w + b * x + c * y + d * z for w, x, y, z in transitions]
        by_width.append(sum(current))
    return tuple(by_width[n] for n in SUFFIX_LENGTHS)


def inclusion_exclusion(classes, heads):
    sizes = classes.count(0), classes.count(1)
    seen = set(chain.from_iterable(row[1:] for row in heads))
    missing = Counter(classes[g] for g in ALL - seen)
    anchors = [classes[row[-1]] for row in heads]
    terms = [[], [], [], []]
    for x, y in product(range(missing[0] + 1), range(missing[1] + 1)):
        parity = -1 if (x + y) % 2 else 1
        coeff = parity * comb(missing[0], x) * comb(missing[1], y)
        per_rate = []
        for q in RATES:
            hits = [survival(sizes, (x, y), anchor, q) for anchor in range(2)]
            per_rate.append([hits[anchor][j] for j, anchor in enumerate(anchors)])
        for k, s in enumerate(per_rate):
            terms[k].append(coeff * prod(s))
        terms[3].append(coeff * prod((a + b) / 2 for a, b in zip(*per_rate[:2])))
    return tuple(fsum(row) for row in terms)


def exact_toys():
    paths_checked = 0
    for classes in ((0, 0, 1), (0, 1, 1, 1), (0, 0, 1, 1, 1)):
        size = len(classes)
        states, ranks = (0, 1), range(size)
        for anchor, q, width in product(ranks, map(Fraction, (".01", ".10", ".055")), (1, 2, 3, 4)):
            def probability(glyph, before, state):
                w = tuple(weight(state, group) for group in classes)
                explicit_total = sum(w[g] for g in ranks if g != before)
                assert explicit_total == size + 2 * classes.count(state) - w[before]
                return Fraction(w[glyph], explicit_total) if glyph != before else Fraction()

            total = Fraction()
            for path in product(ranks, repeat=width):
                if any(a == b for a, b in zip((anchor, *path), path)):
                    continue
                prev = (anchor, *path[:-1])
                backward = [Fraction(1), Fraction(1)]
                for g, p in reversed(tuple(zip(path, prev))):
                    backward = [probability(g, p, s) * ((1 - q) * backward[s] + q * backward[1 - s]) for s in states]
                explicit = Fraction()
                for topics in product(states, repeat=width):
                    emission = prod(probability(g, p, s) for g, p, s in zip(path, prev, topics))
                    transition = prod((q if a != b else 1 - q) for a, b in zip(topics, topics[1:]))
                    explicit += transition * emission / 2
                assert sum(backward) / 2 == explicit
                total += explicit
                paths_checked += 1
            assert total == 1
    return paths_checked


def rng_for(master, arm, phase, index):
    return MT64(mix(int.from_bytes(struct.pack(">IBBH", master, arm, phase, index), "big")))


@lru_cache(maxsize=16)
def ticket_tables(classes):
    # Independent ticket replay uses literally repeated entries in a rank list.
    return tuple(tuple(tuple(g for group in (0, 1) for g in LABELS if g != p and classes[g] == group
                             for _ in range(weight(s, group)))
                       for p in LABELS) for s in (0, 1))


def resimulate(arm, phase, index, heads):
    rng = rng_for(405120501, arm, phase, index)
    chart_index = index % 3 if arm == 2 else rng.choose(3)
    classes = chart_of(LABELS, chart_index)
    tickets = ticket_tables(classes)
    for attempt in range(1, 1025):
        common = rng.choose(2) if arm == 2 else 2
        assignments, panels = [], []
        for head, length in zip(heads, LENGTHS):
            rate_index = rng.choose(2) if arm == 1 else common
            assignments.append(rate_index)
            rate = (2, 20, 11)[rate_index]
            state = rng.choose(2)
            row = bytearray(head)
            for i in range(len(head), length):
                if i > len(head) and rng.choose(200) < rate:
                    state = 1 - state
                expected = tickets[state][row[-1]]
                row.append(expected[rng.choose(len(expected))])
            panels.append(bytes(row))
        if set(chain.from_iterable(row[1:] for row in panels)) == ALL:
            return tuple(panels), chart_index, "".join(map(str, assignments)), attempt
    raise AssertionError("Independent replay reached the cap")


def random_chart(index):
    rng = rng_for(405120502, 2, 1, index)
    positions = [82 if g == 66 else g for g in range(82)]
    available = positions.copy()
    output = [0] * 83
    output[66] = 66
    for i in range(81, 0, -1):
        slot = rng.choose(i + 1)
        output[positions[i]] = available[slot]
        available[slot] = available[-1]
        available.pop()
    output[positions[0]] = available[0]
    return tuple(output)


def stats(values):
    assert values
    order = sorted(values)
    n = len(order)
    return {"min": order[0], "median": (order[n // 2] + order[(n - 1) // 2]) / 2, "max": order[-1]}


def wilson(hits, n):
    z = 1.959963984540054
    p = hits / n
    root = z * sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    center = p + z * z / (2 * n)
    denom = 1 + z * z / n
    return [max(0., (center - root) / denom), min(1., (center + root) / denom)]


def table(path):
    with path.open(newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def get_signature(row):
    return int(row["arm"]), int(row["phase"]), int(row["index"])


def score_row(row, panels, permutation, coverage_audit):
    classes = chart_of(permutation, CHARTS.index(row["chart"]))
    coverage = tuple(float(row[f"coverage_{k}"]) for k in LIKELIHOODS)
    raw = backward_scores(panels, classes)
    err_raw = max(abs(a - float(row[f"raw_{k}"])) for a, k in zip(raw, LIKELIHOODS))
    a, b = contrast(raw, coverage)
    err_score = max(abs(a - float(row["adv_fixed"])), abs(b - float(row["adv_independent"])),
                    abs(min(a, b) - float(row["statistic"])))
    assert max(err_raw, err_score) <= 1e-9, (err_raw, err_score)
    err_coverage = 0.
    if coverage_audit is not None:
        if classes not in coverage_audit:
            coverage_audit[classes] = inclusion_exclusion(classes, tuple(p[:PROTECTED] for p in panels))
        independently = coverage_audit[classes]
        err_coverage = max(abs(a - b) for a, b in zip(independently, coverage))
        assert err_coverage <= 1e-10, err_coverage
    return min(a, b), (a, b), (err_raw, err_score, err_coverage)


def summarize(cohorts, cutoffs, recalculated_cutoff):
    threshold = max(cutoffs)
    assert abs(threshold - recalculated_cutoff) <= 1e-9
    grouped = defaultdict(list)
    maximum_rows = []
    for key, entry in sorted(cohorts.items()):
        arm, phase, index, menu = key
        specimen = entry[0][0]
        recorded = max(float(row["statistic"]) for row, *_ in entry)
        replayed = max(s for _, s, *_ in entry)
        is_above = recorded > threshold
        assert abs(recorded - replayed) <= 1e-9
        if recorded != threshold:
            assert is_above == (replayed > recalculated_cutoff)
        winning_chart = max(entry, key=lambda row: float(row[0]["statistic"]))[0]["chart"]
        cat = ("calibration", "fresh")[phase] + "_" + ("scrambled" if menu == "scrambled" else LAWS[arm])
        maximum_rows.append((cat, index, specimen["generated"], specimen["assignment"], specimen["attempts"],
                             winning_chart, recorded, int(is_above)))
        grouped[cat].append(maximum_rows[-1])

    report = {}
    for cat, records in grouped.items():
        total = len(records)
        calls = sum(r[-1] for r in records)
        chart = {CHARTS[g]: {"n": sum(int(r[2]) == g for r in records),
                            "calls": sum(int(r[2]) == g and r[-1] for r in records)} for g in range(3)}
        report[cat] = {"n": total, "calls": calls, "wilson95": wilson(calls, total),
                       "range": stats([r[-2] for r in records]), "generating_chart": chart,
                       "winning_chart": dict(Counter(r[-3] for r in records)),
                       "proposal_rejections": sum(int(r[4]) - 1 for r in records)}
        if cat in ("fresh_shared", "fresh_scrambled"):
            report[cat]["rate"] = {q: {"n": sum(r[3][0] == digit for r in records),
                                       "calls": sum(r[3][0] == digit and r[-1] for r in records)}
                                   for q, digit in ((".01", "0"), (".10", "1"))}
    positive = {r[1]: r for r in grouped["fresh_shared"]}
    accidental = {r[1]: r for r in grouped["fresh_scrambled"]}
    paired = Counter((positive[i][-1], accidental[i][-1]) for i in positive)
    chart_control = {"paired_calls": {f"{a}{b}": n for (a, b), n in sorted(paired.items())},
                     "named_minus_accidental": stats([positive[i][-2] - accidental[i][-2] for i in positive])}
    qualified = (report["fresh_shared"]["calls"] >= 70 and report["fresh_fixed"]["calls"] <= 8
                 and report["fresh_independent"]["calls"] <= 8)
    return report, maximum_rows, chart_control, qualified


def main_primary(heads):
    raw_rows = table(WORK / "primary.tsv")
    cohorts = defaultdict(list)
    coverage_audit = {}
    geometry = json.loads((WORK / "layout.json").read_text())
    perm_file = (WORK / "primary_permutations.bin").read_bytes()
    assert len(perm_file) == 128 * 83
    sig = None
    n = reconstructed = replayed = 0
    errors = [0., 0., 0.]
    sample_design = [(a, p, i) for p in (0, 1) for a in range(2 if p == 0 else 3)
                     for i in range(128 if p else 512)]
    with (WORK / "primary_packets.bin").open("rb") as binary:
        for row in raw_rows:
            key = get_signature(row)
            arm, phase, index = key
            if key != sig:
                assert key == sample_design[n]
                sig = key
                panels = split_packet(binary.read(PACKET_SIZE))
                validate_packet(panels, heads)
                expected = resimulate(*key, heads)
                assert expected == (panels, int(row["generated"]), row["assignment"], int(row["attempts"]))
                replayed += 1
                if index == 0 or int(row["attempts"]) > 1:
                    reconstructed += physical_round_trip(panels, geometry)
                n += 1
            menu = row["menu"]
            mapping = LABELS if menu == "named" else tuple(perm_file[index * 83:(index + 1) * 83])
            if menu == "scrambled":
                assert arm == 2 and phase == 1 and mapping == random_chart(index)
            verify_cov = menu == "named" or index < 8
            v, lr, err = score_row(row, panels, mapping, coverage_audit if verify_cov else None)
            errors = list(map(max, errors, err))
            cohorts[(*key, menu)].append((row, v, lr))
        assert not binary.read(1)
    assert n == len(sample_design) and len(raw_rows) == 3 * (n + 128)
    assert all(tuple(x[0]["chart"] for x in rows) == CHARTS for rows in cohorts.values())
    recorded_cutoffs = []
    checked_cutoffs = []
    for arm in (0, 1):
        cells = [cohorts[(arm, 0, i, "named")] for i in range(512)]
        recorded_cutoffs.append(sorted(max(float(x[0]["statistic"]) for x in rows) for rows in cells)[506])
        checked_cutoffs.append(sorted(max(x[1] for x in rows) for rows in cells)[506])
    report, maxima, chart_control, qualified = summarize(cohorts, recorded_cutoffs, max(checked_cutoffs))
    result = {"primary_calibrated": qualified, "cutoffs": dict(zip(LAWS, recorded_cutoffs)),
              "threshold": max(recorded_cutoffs), "counts": report, "chart_control": chart_control,
              "audit": {"rooms": len(NAMES), "seed_replayed_packets": replayed,
                        "score_rows": len(raw_rows), "geometry_round_trip_cells": reconstructed,
                        "coverage_profiles": len(coverage_audit), "exact_toy_paths": exact_toys(),
                        "max_backward_error": errors[0], "max_statistic_error": errors[1],
                        "max_coverage_error": errors[2], "checked_cutoffs": dict(zip(LAWS, checked_cutoffs))},
              "bulk_hashes": {name: sha256((WORK / name).read_bytes()).hexdigest()
                              for name in ("head.bin", "layout.json", "primary_packets.bin",
                                           "primary_permutations.bin", "primary.tsv")}}
    with (RESULTS / "maxima.tsv").open("w", newline="") as handle:
        writer = csv.writer(handle, delimiter="\t", lineterminator="\n")
        writer.writerow(("cohort", "index", "generated", "assignment", "attempts", "winning_chart", "score", "called"))
        writer.writerows(maxima)
    (RESULTS / "primary.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"calibrated": qualified, "threshold": max(recorded_cutoffs),
                      "calls": {k: v["calls"] for k, v in report.items()}, "errors": errors}, indent=2))


def main_eye(heads):
    base = json.loads((RESULTS / "primary.json").read_text())
    assert base["primary_calibrated"]
    rows = table(WORK / "eye.tsv")
    assert [row["chart"] for row in rows] == list(CHARTS)
    raw_eye = (WORK / "eye.bin").read_bytes()
    panels = split_packet(raw_eye)
    validate_packet(panels, heads)
    coverage_audit = {}
    replay = {row["chart"]: score_row(row, panels, LABELS, coverage_audit) for row in rows}
    scores = {row["chart"]: {"over_fixed": float(row["adv_fixed"]), "over_independent": float(row["adv_independent"]),
                             "statistic": float(row["statistic"])} for row in rows}
    best = max(scores, key=lambda chart: scores[chart]["statistic"])
    statistic = scores[best]["statistic"]
    assert best == max(replay, key=lambda chart: replay[chart][0])
    threshold = base["threshold"]
    assert (statistic > threshold) == (replay[best][0] > max(base["audit"]["checked_cutoffs"].values()))
    maxima = table(RESULTS / "maxima.tsv")
    ranks = {law: 1 + sum(float(rec["score"]) >= statistic for rec in maxima if rec["cohort"] == f"calibration_{law}")
             for law in LAWS[:2]}
    result = {"maximum": statistic, "chart": best, "threshold": threshold, "above": statistic > threshold,
              "scores": scores, "inclusive_upper_ranks_out_of_513": ranks, "conservative_tail": max(ranks.values()) / 513,
              "backward_replay": replay, "eye_bytes_sha256": sha256(raw_eye).hexdigest()}
    (RESULTS / "eye.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("primary", "eye"))
    options = parser.parse_args()
    heads = split_packet((WORK / "head.bin").read_bytes(), (PROTECTED,) * len(NAMES))
    if options.stage == "primary":
        main_primary(heads)
    else:
        main_eye(heads)


if __name__ == "__main__":
    main()
