"""Audit independent interior-successor coverage and the late transfer geometry."""

from collections import defaultdict
from itertools import combinations
import json
from math import comb
from random import Random
from time import perf_counter

from masked_null import FIXED_HEAD, PanelNull, draw, swap_is_legal
from replay import clock_counts
import screen
from verified_split import within


SEEDS = {"inventory": 452030, "rotation": 452031, "inventory_plants": 452032, "swaps": 452033}
PLANTS = 128
WIDTHS = (8, 12, 16, 24)


def occurrences(bodies, masks):
    all_events = []
    targets = [[] for _ in bodies]
    for i, body in enumerate(bodies):
        for t in range(1, len(body) - 1):
            if body[t] != screen.HEAD:
                continue
            reasons = []
            if t < FIXED_HEAD:
                reasons.append("opening")
            if t in masks[i] or t + 1 in masks[i]:
                reasons.append("atlas_core")
            event = {"panel": screen.PANELS[i], "source_clock": t, "successor_clock": t + 1,
                     "successor": body[t + 1], "exclusions": reasons}
            all_events.append(event)
            if not reasons:
                targets[i].append(t + 1)
    return all_events, targets


def observed_pairs(rows, targets):
    successors = [{row[t] for t in locations} for row, locations in zip(rows, targets)]
    return {(i, j) for i, j in screen.PAIRS if successors[i] & successors[j]}


def replay(rows, targets, pairs):
    by_label = defaultdict(set)
    for panel, locations in enumerate(targets):
        for t in locations:
            assert rows[panel][t - 1] == screen.HEAD
            by_label[rows[panel][t]].add(panel)
    expected = set().union(*(set(combinations(sorted(group), 2)) for group in by_label.values()))
    assert expected == pairs


def plant(packet, layouts, targets, rng):
    rows = [row.copy() for row in packet]
    candidates = defaultdict(lambda: defaultdict(list))
    for i, (row, layout, locations) in enumerate(zip(rows, layouts, targets)):
        donors = sorted(set(layout.free) - set(locations))
        for site in locations:
            candidates[row[site]][i].append((site, site))
            for donor in donors:
                if row[donor] != row[site] and swap_is_legal(row, site, donor):
                    candidates[row[donor]][i].append((site, donor))
    maximum_count = max((len(group) for group in candidates.values()), default=0)
    if maximum_count < 3:
        return rows, maximum_count
    labels = sorted(label for label, group in candidates.items() if len(group) == maximum_count)
    chosen = rng.choice(labels)
    for i, sites in candidates[chosen].items():
        site, donor = rng.choice(sites)
        row = rows[i]
        row[site], row[donor] = row[donor], row[site]
        assert row[site] == chosen
    for row, layout in zip(rows, layouts):
        layout.check(row)
    return rows, maximum_count


def p_values(references, observed):
    return {family: (1 + sum(score >= observed for score in scores)) / (1 + len(scores))
            for family, scores in references.items()}


def recurrence(bodies, masks):
    events, targets = occurrences(bodies, masks)
    pairs = observed_pairs(bodies, targets)
    replay(bodies, targets, pairs)
    with_successors = sum(bool(positions) for positions in targets)
    exposed_pairs = comb(with_successors, 2)
    summary = {"all_events": events, "target_clocks": dict(zip(screen.PANELS, targets)),
               "represented_panels": with_successors, "exposed_panel_pairs": exposed_pairs,
               "observed_matching_pairs": [screen.to_panels(pair) for pair in sorted(pairs)],
               "eligible": with_successors >= 4 and exposed_pairs >= 12, "seeds": SEEDS}
    if not summary["eligible"]:
        return {**summary, "status": "UNKNOWN_INSUFFICIENT_OPPORTUNITIES"}
    locks = [mask | {t for t, value in enumerate(body) if value == screen.HEAD}
             for mask, body in zip(masks, bodies)]
    layouts = [PanelNull(body, mask) for body, mask in zip(bodies, locks)]
    references = {}
    for family in ("inventory", "rotation"):
        rng = Random(SEEDS[family])
        scores = []
        try:
            for index in range(screen.NULLS):
                packet, _ = draw(layouts, rng, family)
                found = observed_pairs(packet, targets)
                if index < 16:
                    replay(packet, targets, found)
                scores.append(len(found))
        except TimeoutError:
            return {**summary, "status": "UNKNOWN_CAPPED", "capped_arm": family, "finished_in_arm": len(scores)}
        references[family] = scores
    donor_rng = Random(SEEDS["swaps"])
    packet_rng = Random(SEEDS["inventory_plants"])
    plants = []
    try:
        for index in range(PLANTS):
            packet, _ = draw(layouts, packet_rng, "inventory")
            pushed, n = plant(packet, layouts, targets, donor_rng)
            found = observed_pairs(pushed, targets)
            if index < 16:
                replay(pushed, targets, found)
            p = p_values(references, len(found))
            plants.append({"reachable_panels": n, "observed_pairs": len(found), "p_values": p,
                           "flag": max(p.values()) <= .025})
    except TimeoutError:
        return {**summary, "status": "UNKNOWN_CAPPED", "capped_arm": "inventory_plants",
                "finished_in_arm": len(plants)}
    actual = p_values(references, len(pairs))
    return {**summary, "status": "COMPLETE", "p_values": actual, "flag": max(actual.values()) <= .025,
            "null_scores": references, "plants": plants, "plants_placed": sum(p["reachable_panels"] >= 3 for p in plants),
            "plants_flagged": sum(p["flag"] for p in plants),
            "placed_and_flagged": sum(p["flag"] and p["reachable_panels"] >= 3 for p in plants)}


def geometry(bodies, masks, spans):
    dummy = tuple((index,) * len(body) for index, body in enumerate(bodies))
    min_length = min(map(len, dummy))
    results = []
    for width in WIDTHS:
        windows = []
        for start in range(48, min_length - width + 1):
            window = range(start, start + width)
            totals = screen.pair_counts(dummy, masks, window)
            scores = screen.score_assignments(totals)
            coverage = {partition: min(counts.across_n, counts.within_n - max(n for pair, (_, n) in
                                                                              zip(screen.PAIRS, totals) if within(pair, partition)))
                        for partition, counts in scores.items()}
            alive = [set(t for t in window if not any(lo <= t < hi for lo, hi in interval)) for interval in spans]
            for partition in screen.ASSIGNMENTS:
                _, wn, _, an = clock_counts(dummy, spans, window, set(partition))
                worst_pair = max(len(alive[i] & alive[j]) for i, j in screen.PAIRS if within((i, j), partition))
                assert coverage[partition] == min(an, wn - worst_pair)
            windows.append({"start": start, "eligible_assignments": sum(n >= 12 for n in coverage.values()),
                            "smallest_denominator": min(coverage.values())})
        results.append({"width": width, "tested_windows": len(windows),
                        "all_assignments_eligible": sum(w["eligible_assignments"] == 84 for w in windows),
                        "max_assignments_eligible": max(w["eligible_assignments"] for w in windows), "windows": windows})
    return {"range": (48, min_length), "partition_menu": len(screen.ASSIGNMENTS), "widths": results,
            "independently_replayed_assignments": len(screen.ASSIGNMENTS) * sum(r["tested_windows"] for r in results)}


def main():
    start = perf_counter()
    bodies, _ = screen.verified_bodies()
    spans, masks = screen.atlas_mask(bodies)
    result = recurrence(bodies, masks)
    coverage = geometry(bodies, masks, spans)
    screen.save("recurrence.json", result)
    screen.save("late_geometry.json", coverage)
    print(json.dumps({"recurrence_status": result["status"], "events": result["all_events"],
                      "eligible_panel_pairs": result["exposed_panel_pairs"],
                      "p_values": result.get("p_values"),
                      "geometry": [{k: v for k, v in cell.items() if k != "windows"}
                                   for cell in coverage["widths"]], "seconds": perf_counter() - start}, indent=2))


if __name__ == "__main__":
    main()
