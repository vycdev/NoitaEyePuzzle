"""Finite support and head-only bounds for follow-up A."""

from collections import defaultdict
from itertools import combinations
from time import perf_counter

from replay import EYE_INTERVALS, check_geometry, crosses, find_overlapping, load_physical, route
from screen import LENGTHS, ORDER, TRAIN, atlas_masks, geometry, grade, key_at, read_eye_bodies, save, utc


def all_pairs(bodies, positions, width):
    occurrences = defaultdict(list)
    for i, (body, allowed) in enumerate(zip(bodies, positions)):
        for a, b in allowed:
            occurrences[key_at(body, a, b, width)].append((i, a, b))
    return dict(occurrences)


def independent_pairs(bodies, width, endpoints_only):
    occurrences = defaultdict(list)
    for i, panel in enumerate(bodies):
        text = "".join(map(chr, panel))
        heads = set(text[a:a + 2] for a in range(len(text) - 1))
        allowed = route(width, i, endpoints_only)
        for head in heads:
            for a in find_overlapping(text, head):
                for b in sorted(allowed.get(a, ())):
                    pair = (tuple(map(ord, head)), tuple(map(ord, text[b:b + width])))
                    occurrences[pair].append((i, a, b))
    return dict(occurrences)


def summarize(pairs, width):
    metrics = defaultdict(int)
    shared = []
    weak_witnesses = []
    strong_witnesses = []
    for key, hits in sorted(pairs.items()):
        train_panels = {i for i, _, _ in hits if i < TRAIN}
        test_panels = {i for i, _, _ in hits if i >= TRAIN}
        pooled = {b - a for i, a, b in hits if i >= TRAIN}
        split = [tuple((a, b) for i, a, b in hits if i == panel)
                 for panel in range(TRAIN, len(ORDER))]
        qualifies = grade(split, width)[0][0]
        metrics["unique"] += 1
        metrics["any_training"] += bool(train_panels)
        metrics["any_heldout"] += bool(test_panels)
        metrics["shared"] += bool(train_panels and test_panels)
        metrics["max_heldout_bodies"] = max(metrics["max_heldout_bodies"], len(test_panels))
        metrics["max_qualifying_heldout_bodies"] = max(
            metrics["max_qualifying_heldout_bodies"], qualifies)
        if train_panels:
            metrics["max_heldout_bodies_if_seen_early"] = max(
                metrics["max_heldout_bodies_if_seen_early"], len(test_panels))
            metrics["max_qualifying_heldout_bodies_if_seen_early"] = max(
                metrics["max_qualifying_heldout_bodies_if_seen_early"], qualifies)
        record = {"key": key, "hits": hits, "qualifying_heldout_bodies": qualifies}
        if train_panels and test_panels:
            shared.append(record)
        if len(test_panels) >= 3 and len(pooled) >= 2:
            weak_witnesses.append(record)
        if qualifies >= 3:
            strong_witnesses.append(record)
    return {"counts": metrics, "shared_keys": shared, "pooled_witnesses": weak_witnesses,
            "disjoint_witnesses": strong_witnesses}


def head_upper_bound(bodies, masks, opening_only=False):
    occurrences = defaultdict(list)
    for i in range(TRAIN, len(ORDER)):
        body = bodies[i]
        blocked = set(range(24)) if opening_only else masks[i]
        for a in range(len(body) - 1):
            if a not in blocked and a + 1 not in blocked:
                occurrences[body[a:a + 2]].append((i, a))
    double_panels = {}
    for key, hits in occurrences.items():
        by_panel = defaultdict(list)
        for i, a in hits:
            by_panel[i].append(a)
        panel_ids = [i for i, places in by_panel.items() if places[-1] - places[0] >= 2]
        if panel_ids:
            double_panels[key] = panel_ids

    # Direct physical substring check, with an explicit interval overlap test.
    reverse = defaultdict(list)
    for i in range(TRAIN, len(ORDER)):
        text = "".join(map(chr, bodies[i]))
        intervals = ((0, 24),) if opening_only else EYE_INTERVALS[i]
        for head in occurrences:
            literal = "".join(map(chr, head))
            starts = [a for a in find_overlapping(text, literal)
                      if not crosses(a, a + 2, intervals)]
            if any(a + 2 <= b for a, b in combinations(starts, 2)):
                reverse[head].append(i)
    assert double_panels == reverse
    counts = defaultdict(int)
    for panels in double_panels.values():
        counts[len(panels)] += 1
    counts[0] = len(occurrences) - len(double_panels)
    top = max(counts)
    return {"head_counts_by_double_panel_support": counts, "maximum": top,
            "maximizers": [{"head": head, "panels": [ORDER[i] for i in ids]}
                           for head, ids in sorted(double_panels.items()) if len(ids) == top]}


def main():
    started = utc()
    timer = perf_counter()
    bodies = read_eye_bodies()
    physical, _ = load_physical()
    assert physical == bodies
    assert tuple(map(len, bodies)) == LENGTHS
    masks = atlas_masks()
    arms = {}
    for name, endpoints_only in (("primary", False), ("endpoints_only", True)):
        windows = geometry(masks, endpoints_only)
        check_geometry(masks, windows, endpoints_only)
        arms[name] = {}
        for width, allowed in windows.items():
            pairs = all_pairs(bodies, allowed, width)
            assert pairs == independent_pairs(physical, width, endpoints_only)
            arms[name][width] = {"geometric_placements": list(map(len, allowed)),
                                 **summarize(pairs, width)}
    bounds = {"atlas": head_upper_bound(bodies, masks),
              "opening_only": head_upper_bound(bodies, masks, opening_only=True)}
    save("support.json", {"started_utc": started, "finished_utc": utc(),
                          "elapsed_seconds": perf_counter() - timer, "arms": arms,
                          "head_upper_bounds": bounds})


if __name__ == "__main__":
    main()
