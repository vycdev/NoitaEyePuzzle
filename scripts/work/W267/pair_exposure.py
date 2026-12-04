"""Exact W267 opportunity bound with arbitrary physical pair enrolment."""

import json
import time
from collections import Counter, defaultdict
from itertools import groupby, product

from exposure import size
from origins import origins_menu
from replay import ATLAS, NAMES, OUT, PERIODS, eye_records, physical_bodies, sha, utc


def both_center_pairs(atlas, pupils):
    found = {}
    for _, a, b in atlas:
        if pupils[a[0]][a[1]][-1] == pupils[b[0]][b[1]][-1] == 0:
            found.setdefault(tuple(sorted((a, b))), (a, b))
    return list(found.values())


def profile(edges, frames, origins, p):
    groups = defaultdict(list)
    equal = []
    for i, (a, b) in enumerate(edges):
        x = frames[a[0]][a[1]]
        source_phase = (a[1] + origins[a[0]]) % p
        target_phase = (b[1] + origins[b[0]]) % p
        groups[source_phase, target_phase, x].append(i)
        if source_phase == target_phase:
            equal.append(i)
    repeats = len(edges) - len(groups)
    return repeats, tuple(equal), tuple(sorted(tuple(indices) for indices in groups.values() if len(indices) >= 2))


def audit_profile(edges, frames, origins, p):
    ordered = []
    diagonals = []
    for i, ((u, t), (v, s)) in enumerate(edges):
        key = (t + origins[u]) % p, (s + origins[v]) % p, frames[u][t]
        ordered.append((key, i))
        if (s - t + origins[v] - origins[u]) % p == 0:
            diagonals.append(i)
    buckets = [tuple(i for _, i in grouped) for _, grouped in groupby(sorted(ordered), key=lambda row: row[0])]
    return len(edges) - len(buckets), tuple(diagonals), tuple(sorted(group for group in buckets if len(group) > 1))


def exact_masks(edges, groups, equal, deadline):
    pool = (1 << len(edges)) - 1
    diagonal_mask = sum(1 << i for i in equal)
    blocked = [sum(1 << i for i, edge in enumerate(edges) if set(own).intersection(edge)) for own in edges]
    menus = []
    for group in groups:
        group_mask = sum(1 << i for i in group)
        choices = [(None, 0, 0)]
        for i in group:
            if group_mask & ~blocked[i]:
                choices.append((i, group_mask, blocked[i]))
        menus.append(choices)
    best = (-1, -1)
    winner = None
    evaluated = 0
    for chosen in product(*menus):
        trained = covered = 0
        for _, learned, masked in chosen:
            trained |= learned
            covered |= masked
        available = pool & ~covered
        eq, mapped = size(diagonal_mask & available), size(trained & available)
        score = min(eq, mapped), eq + mapped
        if score > best:
            best = score
            winner = tuple(i for i, _, _ in chosen if i is not None)
        evaluated += 1
        if evaluated % 1024 == 0 and time.monotonic() > deadline:
            raise TimeoutError("pair-split mask search exceeded 180 seconds")
    return best, winner, evaluated


def literal(edges, frames, origins, p, chosen):
    phase = lambda cell: (cell[1] + origins[cell[0]]) % p
    key = lambda a, b: (phase(a), phase(b), frames[a[0]][a[1]])
    occupied = {cell for i in chosen for cell in edges[i]}
    learned = {key(*edges[i]) for i in chosen}
    heldout = [i for i, (a, b) in enumerate(edges) if a not in occupied and b not in occupied]
    equal = [i for i in heldout if phase(edges[i][0]) == phase(edges[i][1])]
    mapped = [i for i in heldout if key(*edges[i]) in learned]
    return equal, mapped


def exact_literal(edges, frames, origins, p, groups, deadline):
    menus = [tuple(group) + (None,) for group in groups]
    best = (-1, -1)
    checked = 0
    for selected in product(*menus):
        training = tuple(i for i in selected if i is not None)
        equal, mapped = literal(edges, frames, origins, p, training)
        best = max(best, (min(len(equal), len(mapped)), len(equal) + len(mapped)))
        checked += 1
        if checked % 1024 == 0 and time.monotonic() > deadline:
            raise TimeoutError("literal pair-split replay exceeded 180 seconds")
    return best, checked


def compute(edges, frames, bodies, p):
    assessed = {}
    tally = Counter()
    witness = None
    best = (-1, -1)
    primary_seconds = audit_seconds = 0
    for origin in origins_menu(bodies, p):
        tick = time.monotonic()
        repeats, equal, groups = profile(edges, frames, origin, p)
        primary_seconds += time.monotonic() - tick
        tick = time.monotonic()
        assert audit_profile(edges, frames, origin, p) == (repeats, equal, groups)
        audit_seconds += time.monotonic() - tick
        tally["origins"] += 1
        if min(repeats, len(equal)) < 8:
            continue
        tally["origins_passing_pooled_bound"] += 1
        shape = equal, groups
        if shape not in assessed:
            tick = time.monotonic()
            score, chosen, count = exact_masks(edges, groups, equal, tick + (180 - primary_seconds))
            primary_seconds += time.monotonic() - tick
            tick = time.monotonic()
            other, audited = exact_literal(edges, frames, origin, p, groups, tick + (180 - audit_seconds))
            audit_seconds += time.monotonic() - tick
            assert score == other
            assessed[shape] = score, chosen
            tally["mask_training_sets"] += count
            tally["literal_training_sets"] += audited
        score, chosen = assessed[shape]
        if score > best:
            results = literal(edges, frames, origin, p, chosen)
            eq, mapped = map(len, results)
            assert score == (min(eq, mapped), eq + mapped)
            witness = {"origin": {NAMES[panel]: shift for panel, shift in origin.items()},
                       "training": [edges[i] for i in chosen], "holdout_equal": [edges[i] for i in results[0]],
                       "holdout_mapped": [edges[i] for i in results[1]]}
            best = score
        tally["origins_admitting_both_floors"] += score[0] >= 8
        if max(primary_seconds, audit_seconds) > 180:
            raise TimeoutError("edge-level split budget exceeded")
    return {"counts": dict(tally), "promising_profiles": len(assessed), "best_among_promising_profiles": best,
            "best_witness_among_promising_profiles": witness, "primary_seconds": primary_seconds,
            "audit_seconds": audit_seconds}


def main():
    started, tick = utc(), time.monotonic()
    atlas = eye_records()
    frames, pupils = physical_bodies()
    bodies = sorted({panel for _, a, b in atlas for panel, _ in (a, b)})
    edges = both_center_pairs(atlas, pupils)
    result = {p: compute(edges, frames, bodies, p) for p in PERIODS}
    output = {"started": started, "atlas_sha256": sha(ATLAS), "unique_both_center_edges": len(edges),
              "periods": result, "finished": utc(), "seconds": time.monotonic() - tick}
    (OUT / "pair_exposure.json").write_text(json.dumps(output, indent=2) + "\n")
    print(json.dumps({p: {k: row[k] for k in ("counts", "promising_profiles", "best_among_promising_profiles")}
                      for p, row in result.items()}))


if __name__ == "__main__":
    main()
