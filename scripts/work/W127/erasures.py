"""Minimum erased salutation equations for W127's fixed locations."""

import json
import time
from collections import Counter
from functools import lru_cache
from itertools import combinations, product

from prescript import (
    CSV_PATH, JSON_PATH, MENU, NAMES, OUTPUT, SALUTATION, STARTS, TRANSITION,
    csv_bodies, make_plants, utc_now,
)
from replay import equality_shape, physical_bodies


ERASURE_OUTPUT = OUTPUT.with_name("erasures.json")
HEAD_WIDTH = len(SALUTATION)
LETTERS = tuple(sorted(set(SALUTATION)))
PREDICTED = set(SALUTATION) & set(TRANSITION)
RETAINED_SETS = tuple(
    (HEAD_WIDTH - n, retained)
    for n in range(HEAD_WIDTH, -1, -1)
    for retained in combinations(range(HEAD_WIDTH), n)
)


def minimum_budget(heads, tail=None):
    """Optimize exact injective matching, with a locked transition if supplied."""
    locked = {}
    if tail is not None:
        if len(set(tail)) != len(TRANSITION):
            return None
        locked = dict(zip(TRANSITION, tail))
        for head in heads:
            anchors = {c for c, g in zip(SALUTATION, head) if c in PREDICTED and locked[c] == g}
            if len(anchors) < 2:
                return None
    unknown = [c for c in LETTERS if c not in locked]
    reserved = set(locked.values())
    options = [
        [None] + sorted({g for head in heads for c, g in zip(SALUTATION, head)
                         if c == letter and g not in reserved})
        for letter in unknown
    ]
    optimum = HEAD_WIDTH
    for choice in product(*options):
        used = [g for g in choice if g is not None]
        if len(used) != len(set(used)):
            continue
        # A None is extendable to its own unused label outside all tested fields.
        chart = locked | dict(zip(unknown, choice))
        cost = max(sum(chart[c] != g for c, g in zip(SALUTATION, head)) for head in heads)
        optimum = min(optimum, cost)
    return optimum


def replay_head_only(head):
    for budget, retained in RETAINED_SETS:
        letters = tuple(SALUTATION[i] for i in retained)
        glyphs = tuple(head[i] for i in retained)
        if equality_shape(letters, glyphs):
            return budget
    raise AssertionError("an empty subset must be feasible")


@lru_cache(maxsize=2048)
def replay_partial_maps(head, tail):
    if not equality_shape(TRANSITION, tail):
        return ()
    best_costs = {}
    for budget, retained in RETAINED_SETS:
        letters = tuple(SALUTATION[i] for i in retained)
        if len(set(letters) & PREDICTED) < 2:
            continue
        glyphs = tuple(head[i] for i in retained)
        if equality_shape(letters + TRANSITION, glyphs + tail):
            key = tuple(sorted(set((c, g) for c, g in zip(letters, glyphs) if c not in PREDICTED)))
            best_costs.setdefault(key, budget)
    return tuple(sorted((budget, key) for key, budget in best_costs.items()))


def replay_budget(heads, tail):
    distinct_heads = tuple(dict.fromkeys(heads))
    maps = [replay_partial_maps(head, tail) for head in distinct_heads]
    if any(not choices for choices in maps):
        return None
    if len(maps) == 1:
        return maps[0][0][0]
    assert len(maps) == 2
    for budget in range(max(choices[0][0] for choices in maps), HEAD_WIDTH + 1):
        left, right = ([key for cost, key in choices if cost <= budget] for choices in maps)
        for a, b in product(left, right):
            union = set(a + b)
            if len(union) == len({c for c, _ in union}) == len({g for _, g in union}):
                return budget
    return None


def fields(bodies, site):
    index, s, t = site
    return bodies[index][s:s + HEAD_WIDTH], bodies[index][t:t + len(TRANSITION)]


def physical_fields(physical, site):
    index, s, t = site
    return (tuple(physical[index][s + i] for i in range(HEAD_WIDTH)),
            tuple(physical[index][t + i] for i in range(len(TRANSITION))))


def sensitivity(bodies, physical):
    heads = []
    local = []
    eligible = []
    for b, body in enumerate(bodies):
        for s in STARTS:
            optimum = minimum_budget((body[s:s + HEAD_WIDTH],))
            physical_head = tuple(physical[b][s + i] for i in range(HEAD_WIDTH))
            assert optimum == replay_head_only(physical_head)
            heads.append([b, s, optimum])
        for s, t in MENU:
            site = (b, s, t)
            head, tail = fields(bodies, site)
            independent_head, independent_tail = physical_fields(physical, site)
            optimum = minimum_budget((head,), tail)
            assert optimum == replay_budget((independent_head,), independent_tail)
            local.append([*site, optimum])
            if len(set(tail)) == len(TRANSITION):
                eligible.append((site, head, tail))
    joint = []
    for (site_a, head_a, tail_a), (site_b, head_b, tail_b) in combinations(eligible, 2):
        if site_a[0] == site_b[0] or tail_a != tail_b:
            continue
        ha, ta = physical_fields(physical, site_a)
        hb, tb = physical_fields(physical, site_b)
        assert ta == tb
        optimum = minimum_budget((head_a, head_b), tail_a)
        assert optimum == replay_budget((ha, hb), ta)
        joint.append([site_a, site_b, optimum])
    return {"head_only": heads, "local": local, "joint_with_exact_transitions": joint}


def run_controls():
    cases = []
    for case in range(100, 116):
        sites, sources, shared, _ = make_plants(case)
        fresh = sorted(set(range(83)) - set(shared.values()))
        encoded = [tuple(shared[c] for c in body) for body in sources]
        defect = 1 + case % 2
        corrupted_heads = []
        tails = []
        for b, (s, t) in enumerate(sites):
            head, tail = fields(encoded, (b, s, t))
            altered = list(head)
            for i, index in enumerate((1, 3)[:defect]):
                altered[index] = fresh[i]
            head = tuple(altered)
            corrupted_heads.append(head)
            tails.append(tail)
            assert minimum_budget((head,)) == replay_head_only(head) == defect
            assert minimum_budget((head,), tail) == replay_budget((head,), tail) == defect
            split = (tail[0], fresh[2], fresh[3], *tail[3:])
            intact, _ = fields(encoded, (b, s, t))
            assert replay_head_only(intact) == 0 and len(set(split)) == 6
            assert minimum_budget((intact,), split) is None
            assert replay_budget((intact,), split) is None
        variable_gap_pairs = 0
        for a, b in combinations(range(len(sites)), 2):
            assert tails[a] == tails[b]
            paired = (corrupted_heads[a], corrupted_heads[b])
            assert minimum_budget(paired, tails[a]) == replay_budget(paired, tails[a]) == defect
            variable_gap_pairs += sites[a][1] - sites[a][0] != sites[b][1] - sites[b][0]
        assert variable_gap_pairs > 0
        cases.append({
            "case": case,
            "defect": defect,
            "correct_heads": len(sites),
            "correct_pairs": len(sites) * (len(sites) - 1) // 2,
            "correct_variable_gap_pairs": variable_gap_pairs,
            "split_transitions_rejected": len(sites),
        })
    return cases


def main():
    started = utc_now()
    start_clock = time.monotonic()
    controls = run_controls()
    bodies = csv_bodies(CSV_PATH)
    physical = physical_bodies(JSON_PATH, NAMES)
    assert bodies == physical
    eye = sensitivity(bodies, physical)
    output = {
        "started_utc": started,
        "finished_utc": utc_now(),
        "seconds": time.monotonic() - start_clock,
        "controls": controls,
        "eye": eye,
    }
    ERASURE_OUTPUT.write_text(json.dumps(output, separators=(",", ":")) + "\n", encoding="utf-8")
    for key, rows in eye.items():
        print(key, dict(Counter(row[-1] for row in rows)))
    print("seconds", output["seconds"])


if __name__ == "__main__":
    main()
