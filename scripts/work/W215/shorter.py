"""Compare shorter within-row and between-row joins in matched geometry."""

from __future__ import annotations

import itertools
import json
import random
from collections import Counter, defaultdict
from fractions import Fraction
from time import perf_counter

from joins import NAMES, Scan, collapse, disjoint_pairs, geometry, prepare, write_receipt
from replay import describe_pairs, physical_replay
from run_screen import NULL_REPS, Shuffler, checked_scan, run_controls, summary

SHORT_WIDTHS = range(10, 25)
NULL_SEED = 2152424
CONTROL_SEED = 2151024


def cuts_by_kind(panels, source):
    real = tuple(panel.cuts for panel in panels)
    between = []
    for panel, record in zip(panels, source):
        triangles = record["trigrams"]
        shifts = tuple(
            offset for offset, (a, b) in enumerate(zip(panel.path, panel.path[1:]), 1)
            if triangles[a]["row_pair"] != triangles[b]["row_pair"]
        )
        assert not set(shifts) & set(panel.cuts)
        assert all(triangles[panel.path[offset - 1]]["type"] == "down"
                   and triangles[panel.path[offset]]["type"] == "up" for offset in shifts)
        between.append(shifts)
    return real, tuple(between)


def cut_opportunities(sites):
    by_panel = [Counter() for _ in NAMES]
    for window, cuts in sites.items():
        for offset in cuts:
            if 2 <= offset <= window.width - 2:
                by_panel[window.panel][window.width, offset] += 1
    counts = {}
    for a, b in itertools.combinations(range(len(NAMES)), 2):
        for (width, left), n in by_panel[a].items():
            for (other_width, right), m in by_panel[b].items():
                if width == other_width:
                    counts[a, b, width, left, right] = n * m
    return counts


def enumerate_opportunities(sites):
    by_width = defaultdict(list)
    for window, cuts in sorted(sites.items()):
        by_width[window.width].extend(
            (window, offset) for offset in cuts if 2 <= offset <= window.width - 2
        )
    counts = Counter()
    for width, windows in by_width.items():
        for (a, left), (b, right) in itertools.combinations(windows, 2):
            if a.panel != b.panel:
                counts[a.panel, b.panel, width, left, right] += 1
    return counts


def project(result, cuts):
    pairs = {
        pair: tuple(tuple((offset, n) for offset, n in values
                          if window.start + offset in cuts[window.panel])
                    for window, values in zip(pair, support))
        for pair, support in result.pairs.items()
    }
    return Scan(result.legal, result.repeated, pairs,
                collapse(pair for pair, (a, b) in pairs.items() if a and b))


def matched_counts(projected):
    counts = Counter()
    for (a, b), (a_support, b_support) in projected.pairs.items():
        for (left, _), (right, _) in itertools.product(a_support, b_support):
            counts[a.panel, b.panel, a.width, left, right] += 1
    return counts


def matched_score(counts, denominators, overlap):
    assert counts.keys() <= denominators.keys()
    assert all(value <= denominators[key] for key, value in counts.items())
    return sum((Fraction(value * overlap[key], denominators[key])
                for key, value in counts.items() if key in overlap), Fraction(0))


def score(packet, panels, all_sites, all_cuts, both_kinds, opportunities, overlap):
    result = checked_scan(packet, panels, all_sites, SHORT_WIDTHS, all_cuts)
    projections = [project(result, cuts) for cuts in both_kinds]
    counts = [matched_counts(arm) for arm in projections]
    scores = [matched_score(arm, total, overlap) for arm, total in zip(counts, opportunities)]
    return projections, counts, scores


def upper_tail(observed, null):
    return Fraction(1 + sum(value >= observed for value in null), 1 + len(null))


def holm(tails):
    smallest, largest = sorted(range(2), key=tails.__getitem__)
    adjusted = [None, None]
    adjusted[smallest] = min(1, tails[smallest] * 2)
    adjusted[largest] = max(adjusted[smallest], tails[largest])
    return adjusted


def fraction_json(value):
    return value.numerator, value.denominator


def main():
    started = perf_counter()
    panels, raw, _, hashes = prepare()
    coordinates = physical_replay(raw, panels)
    real, between = cuts_by_kind(panels, raw)
    all_cuts = tuple(tuple(sorted(set(a) | set(b))) for a, b in zip(real, between))
    both_kinds = [tuple(map(frozenset, cuts)) for cuts in (real, between)]
    both_sites = [geometry(panels, cuts, SHORT_WIDTHS) for cuts in (real, between)]
    real_sites, between_sites = both_sites
    all_sites = geometry(panels, all_cuts, SHORT_WIDTHS)
    opportunities = [cut_opportunities(sites) for sites in both_sites]
    for counts, sites in zip(opportunities, both_sites):
        assert counts == enumerate_opportunities(sites)
    real_opp, between_opp = opportunities
    overlap = {key: min(real_opp[key], between_opp[key]) for key in real_opp.keys() & between_opp.keys()}
    assert overlap
    shuffler = Shuffler(panels)
    control = run_controls(panels, real_sites, shuffler, SHORT_WIDTHS, CONTROL_SEED)
    pos = sum(case["target_positive"] for case in control)
    neg = sum(case["negative_events"] > 0 for case in control)
    rng = random.Random(NULL_SEED)
    null = []
    for _ in range(NULL_REPS):
        shuffled, attempts = shuffler.sample(rng)
        arms, counts, scores = score(
            shuffled, panels, all_sites, all_cuts, both_kinds, opportunities, overlap
        )
        null.append((len(arms[0].events), len(arms[1].events), scores[0] - scores[1], attempts,
                     sum(counts[0].values()), sum(counts[1].values())))

    packet = tuple(panel.framed for panel in panels)
    arms, counts, scores = score(packet, panels, all_sites, all_cuts, both_kinds,
                                 opportunities, overlap)
    for arm, sites, cuts in zip(arms, both_sites, (real, between)):
        assert arm == checked_scan(packet, panels, sites, SHORT_WIDTHS, cuts)
    replay = [describe_pairs(arm, panels, coordinates, cuts)
              for arm, cuts in zip(arms, (real, between))]
    difference = scores[0] - scores[1]
    tails = [upper_tail(len(arms[0].events), [r[0] for r in null]),
             upper_tail(difference, [r[2] for r in null])]
    adjusted = holm(tails)
    if pos < 18 or neg > 2:
        verdict = "UNCLEAR"
    elif difference > 0 and max(adjusted) <= Fraction(1, 20):
        verdict = "SIGNAL" if disjoint_pairs(arms[0].events) else "UNCLEAR"
    else:
        verdict = "NOTHING"
    observed = [summary(arm, sites, SHORT_WIDTHS) for arm, sites in zip(arms, both_sites)]
    report = {
        "widths": list(SHORT_WIDTHS),
        "input_sha256": hashes, "null_seed": NULL_SEED, "control_seed": CONTROL_SEED,
        "controls": {"planted_calls": pos, "one_sided_packet_calls": neg, "trials": control},
        "opportunities": {
            "counts": [sum(arm.values()) for arm in opportunities],
            "strata": [len(arm) for arm in opportunities],
            "common_strata": len(overlap), "equal_effort_per_arm": sum(overlap.values()),
            "matched_opportunities_in_common_strata": [
                sum(count for key, count in arm.items() if key in overlap) for arm in opportunities
            ],
        },
        "observed": {
            "within_row": observed[0], "between_rows": observed[1],
            "window_cut_hits": [sum(arm.values()) for arm in counts],
            "hits_in_common_strata": [sum(n for key, n in arm.items() if key in overlap) for arm in counts],
            "matched_scores": list(map(fraction_json, scores)), "difference": fraction_json(difference),
            "nonzero_strata": [{"panel_pair": [NAMES[a], NAMES[b]], "width": width, "cuts": [c, d],
                               "joined_opportunity": real_opp.get((a, b, width, c, d), 0),
                               "between_rows_opportunity": between_opp.get((a, b, width, c, d), 0),
                               "hits": [arm.get((a, b, width, c, d), 0) for arm in counts]}
                              for a, b, width, c, d in sorted(counts[0].keys() | counts[1].keys())],
        },
        "null": {
            "event_histograms": [dict(Counter(row[i] for row in null)) for i in (0, 1)],
            "replicates": [[du, ud, fraction_json(delta), attempts, du_hits, ud_hits]
                           for du, ud, delta, attempts, du_hits, ud_hits in null],
            "inclusive_tails": list(map(fraction_json, tails)),
            "holm_tails": list(map(fraction_json, adjusted)),
        },
        "verdict": verdict,
    }
    write_receipt("shorter.json", report)
    write_receipt("replayed_short_pairs.json", {"within_row": replay[0], "between_rows": replay[1]})
    print(json.dumps({key: report[key] for key in ("opportunities", "observed", "verdict")},
                     sort_keys=True))
    print(json.dumps({"controls": [pos, neg], "events_under_null": report["null"]["event_histograms"],
                      "inclusive_tails": list(map(float, tails)),
                      "holm_tails": list(map(float, adjusted)), "seconds": perf_counter() - started}))


if __name__ == "__main__":
    main()
