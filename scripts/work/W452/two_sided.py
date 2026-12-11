"""Contrast both header-value groups against across-group agreements."""

from collections import Counter
from fractions import Fraction
from itertools import combinations
import json
from math import comb
from random import Random
from time import perf_counter

from masked_null import PanelNull, draw, impose
import screen
from verified_split import from_header


WINDOW = range(24, 96)
SCHEDULE = (26, 29, 31, 87, 91, 94)
SEEDS = {"inventory": 452040, "rotation": 452041, "held_inventory": 452042, "swaps": 452043}
CLASSES = ("minority", "majority", "across")
ARMS = {"field_only": (), "minority_only": (True,), "majority_only": (False,), "both_sides": (True, False)}


def class_counts(rows, masks, minority):
    hits = dict.fromkeys(CLASSES, 0)
    total = dict.fromkeys(CLASSES, 0)
    clocks = []
    for t in WINDOW:
        left, right = Counter(), Counter()
        for panel, row in enumerate(rows):
            if t < len(row) and t not in masks[panel]:
                (left if panel in minority else right)[row[t]] += 1
        a, b = sum(left.values()), sum(right.values())
        if min(a, b) < 2:
            continue
        clocks.append(t)
        total["minority"] += comb(a, 2)
        total["majority"] += comb(b, 2)
        total["across"] += a * b
        hits["minority"] += sum(comb(n, 2) for n in left.values())
        hits["majority"] += sum(comb(n, 2) for n in right.values())
        hits["across"] += sum(n * right[value] for value, n in left.items())
    return clocks, hits, total


def replay(rows, spans, minority, recorded):
    hits = dict.fromkeys(CLASSES, 0)
    total = dict.fromkeys(CLASSES, 0)
    used = []
    for t in WINDOW:
        ready = {i for i, row in enumerate(rows) if t < len(row) and not any(a <= t < b for a, b in spans[i])}
        left, right = ready & set(minority), ready - set(minority)
        if len(left) < 2 or len(right) < 2:
            continue
        used.append(t)
        for i, j in combinations(sorted(ready), 2):
            bucket = "minority" if i in left and j in left else "majority" if i in right and j in right else "across"
            total[bucket] += 1
            hits[bucket] += rows[i][t] == rows[j][t]
    assert recorded == (used, hits, total)


def scores(counts):
    _, hits, total = counts
    assert min(total.values()) >= 12
    rates = {group: Fraction(hits[group], total[group]) for group in CLASSES}
    within = Fraction(hits["minority"] + hits["majority"], total["minority"] + total["majority"])
    return {"two_sided": min(rates["minority"], rates["majority"]) - rates["across"],
            "pooled": within - rates["across"]}


def evaluate(references, observed):
    outcome = {}
    for metric, score in observed.items():
        tails = {family: (1 + sum(value >= score for value in draws[metric])) / (1 + len(draws[metric]))
                 for family, draws in references.items()}
        outcome[metric] = {"score": str(score), "tails": tails, "flag": score > 0 and max(tails.values()) <= .025}
    return outcome


def main():
    start = perf_counter()
    bodies, _ = screen.verified_bodies()
    spans, masks = screen.atlas_mask(bodies)
    minority = from_header(bodies)
    observed = class_counts(bodies, masks, minority)
    replay(bodies, spans, minority, observed)
    clocks, hits, total = observed
    if min(total.values()) < 12:
        screen.save("two_sided.json", {"complete": False, "clocks": clocks, "opportunities": total})
        return
    layouts = [PanelNull(body, mask) for body, mask in zip(bodies, masks)]
    references = {}
    for family in ("inventory", "rotation"):
        rng = Random(SEEDS[family])
        ref = {"two_sided": [], "pooled": []}
        try:
            for index in range(screen.NULLS):
                rows, _ = draw(layouts, rng, family)
                counts = class_counts(rows, masks, minority)
                if index < 16:
                    replay(rows, spans, minority, counts)
                for metric, value in scores(counts).items():
                    ref[metric].append(value)
        except TimeoutError:
            screen.save("two_sided.json", {"complete": False, "capped_arm": family, "finished_in_arm": len(ref["pooled"])})
            return
        references[family] = ref
    plants = {arm: [] for arm in ARMS}
    sample_rng = Random(SEEDS["held_inventory"])
    swap_rng = Random(SEEDS["swaps"])
    try:
        for index in range(screen.PACKETS):
            field, _ = draw(layouts, sample_rng, "inventory")
            for arm, sides in ARMS.items():
                packet, placements = impose(field, layouts, minority, SCHEDULE, swap_rng, sides) if sides else (field, [])
                counts = class_counts(packet, masks, minority)
                if index < 16:
                    replay(packet, spans, minority, counts)
                _, arm_hits, _ = counts
                plants[arm].append({"scores": evaluate(references, scores(counts)), "hits": arm_hits,
                                    "receivers_by_clock": placements})
    except TimeoutError:
        screen.save("two_sided.json", {"complete": False, "capped_arm": "held_inventory",
                                     "finished_in_arm": len(plants["field_only"])})
        return
    flags = {arm: {k: sum(row["scores"][k]["flag"] for row in draws)
                   for k in ("two_sided", "pooled")} for arm, draws in plants.items()}
    calibrated = flags["both_sides"]["two_sided"] >= 230 and all(
        flags[arm]["two_sided"] <= 32 for arm in ("field_only", "majority_only", "minority_only"))
    summary = {"complete": True, "window": (WINDOW.start, WINDOW.stop), "clocks": clocks,
               "seeds": SEEDS, "placement_clocks": SCHEDULE, "target_hits": hits, "target_n": total,
               "target": evaluate(references, scores(observed)), "flags": flags, "calibrated": calibrated,
               "reference_draws_each": screen.NULLS, "held_draws_each": screen.PACKETS,
               "independently_replayed_targets_and_draws": 1 + 16 * (len(references) + len(ARMS)),
               "elapsed_seconds": perf_counter() - start}
    screen.save("two_sided.json", {**summary, "references": {
        family: {metric: list(map(str, values)) for metric, values in bank.items()}
        for family, bank in references.items()}, "plant_trials": plants}, indent=None)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
