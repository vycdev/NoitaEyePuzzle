"""Replay every exact reset-plan score by a reverse interval scan."""

import json
import resource
import struct
from collections import Counter
from hashlib import sha256
from itertools import product
from time import process_time

from scripts.work.W158.axis_replay import all_axis_reps, charts_by_signature
from scripts.work.W158.replay import (
    DIGITS, RESULTS, RULES, compatibility, grouped, independent_eyes,
    json_read, partition, replay_pairs, require,
)


def indexed_events(bodies, signature_charts):
    representative = tuple(group[0] for group in signature_charts)
    points = [tuple(representative[axis][d] for axis, d in enumerate(digits)) for digits in DIGITS]
    _, pools = partition(points)
    by_body = []
    for body in bodies:
        events = []
        for stream in grouped(body, pools):
            for (i, a), (j, b) in zip(stream, stream[1:]):
                x, y, z = (5 * u + v for u, v in zip(DIGITS[a], DIGITS[b]))
                events.append((i, j, a == b, x, y, z))
        by_body.append(sorted(events, reverse=True))
    return by_body


def independent_scores(events, lengths, axes, distances):
    x_dist, y_dist, z_dist = [distances[chart] for chart in axes]
    counts = [0, 0]
    for stream, n in zip(events, lengths):
        all_cut = opposite_cut = n
        for i, j, repeat, x, y, z in stream:
            if j >= max(all_cut, opposite_cut):
                continue
            squared = x_dist[x] + y_dist[y] + z_dist[z]
            if j < all_cut and squared < 4:
                all_cut = i + 1
                counts[0] += 1
            if j < opposite_cut and not repeat and squared < 4:
                opposite_cut = i + 1
                counts[1] += 1
    return counts


def verify_certificate(axes, bodies, rule, submitted):
    points = [tuple(axes[axis][d] for axis, d in enumerate(digits)) for digits in DIGITS]
    pools, table = compatibility(points)
    require(len(bodies) == len(submitted), "Incorrect reset certificate panel count")
    for body, record in zip(bodies, submitted):
        cuts = record["cuts"]
        bounds = [0, *cuts, len(body)]
        require(all(a < b for a, b in zip(bounds, bounds[1:])), "Bad reset cut")
        for a, b in zip(bounds, bounds[1:]):
            require(not replay_pairs(body[a:b], pools, table)[1][rule], "Reset segment fails")
        failed = {(i, j, squared) for i, j, _, _, squared in replay_pairs(body, pools, table)[1][rule]}
        intervals = record["forcing_intervals"]
        require([j for _, j, _ in intervals] == cuts, "Forcing endpoint differs")
        last_end = 0
        for i, j, squared in intervals:
            require((i, j, squared) in failed, "A forcing interval is not a real violation")
            require(last_end <= i < j, "The forcing intervals overlap")
            last_end = j


def main():
    resource.setrlimit(resource.RLIMIT_CPU, (900, 901))
    start = process_time()
    receipt = json_read("resets.json")
    bodies = independent_eyes()
    lengths = list(map(len, bodies))
    reps = all_axis_reps()
    groups = charts_by_signature(reps)
    distances = {chart: tuple((a - b) ** 2 for a in chart for b in chart) for chart in reps}
    totals = [[Counter() for _ in RULES] for _ in range(2)]
    best = [[None for _ in RULES] for _ in range(2)]
    require(len(receipt["layout_score_digests"]) == 1000, "Incorrect reset layout menu")
    for submitted, selection in zip(receipt["layout_score_digests"], product(range(10), repeat=3)):
        require(submitted[0] == list(selection), "Wrong reset layout order")
        signature_charts = tuple(groups[i] for i in selection)
        events = indexed_events(bodies, signature_charts)
        scores = [[], []]
        for axes in product(*signature_charts):
            counts = independent_scores(events, lengths, axes, distances)
            for rule, count in enumerate(counts):
                scores[rule].append(count)
                tags = [(1, 8)]
                if axes[0] == axes[1] == axes[2]:
                    tags.append((0, 2))
                for menu, multiplier in tags:
                    totals[menu][rule][count] += multiplier
                    pair = (count, axes)
                    best[menu][rule] = pair if best[menu][rule] is None else min(best[menu][rule], pair)
        require([sha256(struct.pack("<216H", *values)).hexdigest() for values in scores]
                == submitted[1], f"Independent full score digest differs for {selection}")
        if selection[1:] == (9, 9):
            print(f"Verified resets for {100 * (selection[0] + 1)} parity layouts", flush=True)

    summaries = {}
    for menu, name in enumerate(("common", "independent_axes")):
        summaries[name] = []
        for rule, rule_name in enumerate(RULES):
            record = receipt["menus"][name][rule_name]
            count, axes = best[menu][rule]
            require(record["minimum_resets"] == count, "Reset minimum differs")
            require(record["charts_at_minimum"] == totals[menu][rule][count], "Tie count differs")
            require(tuple(map(tuple, record["first_representative"])) == axes, "Wrong first reset chart")
            require(record["histogram"] == {str(k): v for k, v in totals[menu][rule].items()},
                    "Reset histogram differs")
            certificates = record["certificate_by_panel"]
            verify_certificate(axes, bodies, rule, certificates)
            require(sum(len(panel["cuts"]) for panel in certificates) == count,
                    "Explicit reset count differs")
            summaries[name].append(count)

    result = {
        "independently_scored_chart_rule_pairs": 432000,
        "replayed_minimum_certificates": 4,
        "minimum_by_menu": summaries,
        "cpu_seconds": process_time() - start,
    }
    (RESULTS / "resets_replay.json").write_text(json.dumps(result) + "\n")
    print(json.dumps(result))


if __name__ == "__main__":
    main()
