"""Count-only lower bound on additional context for the W162 support rule."""

from collections import Counter
import gzip
import heapq
from itertools import combinations, product
import json
from time import perf_counter

import replay
from support import aligned_arrows, independent_pairs
import transport as w


LOCAL_LIMIT = 50_000
COST_LIMIT = 20
REPLAY_LIMIT = 300_000


def direct_floor(counts):
    a, b, x, y = counts
    return min(a, b, x, y) > 0 and min(a+b, x+y) >= 4


def finish_leg(a, b):
    require_a, require_b = max(0, 1-a), max(0, 1-b)
    remainder = max(0, 4-a-b-require_a-require_b)
    return [(require_a+k, require_b+remainder-k) for k in range(remainder+1)]


def make_model(dyad, pairs, postings):
    a, b = dyad
    glyphs = sorted({(name, glyph) for pair in pairs for x, y in pair for name, glyph in ((a, x), (b, y))})
    indices = {glyph: i for i, glyph in enumerate(glyphs)}
    original = [min(3, len(postings[name, 0].get(glyph, ()))) for name, glyph in glyphs]
    menus, edges = [], []
    for (x, y), (v, z) in sorted(pairs):
        variables = [indices[location] for location in ((a, x), (a, v), (b, y), (b, z))]
        counts = [original[i] for i in variables]
        bundles = [tuple((i, amount) for i, amount in zip(variables, first+second) if amount)
                   for first, second in product(finish_leg(*counts[:2]), finish_leg(*counts[2:]))]
        menus.append(bundles)
        edges.append(variables)
    return glyphs, original, edges, menus


def join(state, bundle, cost):
    delta = [(i, need-state[i]) for i, need in bundle if need > state[i]]
    revised = cost + sum(amount for _, amount in delta)
    if revised > COST_LIMIT:
        return None, revised
    merged = bytearray(state)
    for i, amount in delta:
        merged[i] += amount
    return bytes(merged), revised


def settled_costs(model):
    _, original, edges, menus = model
    zero = bytes(len(original))
    heap, visited, best = [(0, zero)], {zero}, {}
    checked = 0
    max_threshold = min(7, len(edges))
    while heap and checked < LOCAL_LIMIT and len(best) < max_threshold:
        cost, state = heapq.heappop(heap)
        checked += 1
        totals = [prior + extra for prior, extra in zip(original, state)]
        scored = [direct_floor([totals[i] for i in edge]) for edge in edges]
        for threshold in range(1, min(sum(scored), max_threshold)+1):
            best.setdefault(threshold, (cost, state))
        if len(best) == max_threshold:
            break
        for admitted, options in zip(scored, menus):
            if admitted:
                continue
            for bundle in options:
                new_state, new_cost = join(state, bundle, cost)
                if new_state is not None and new_state not in visited:
                    visited.add(new_state)
                    heapq.heappush(heap, (new_cost, new_state))
    next_cost = heap[0][0] if heap else COST_LIMIT+1
    return best, next_cost, checked


def low_cost_result(models):
    results = {dyad: settled_costs(model) for dyad, model in models.items()}
    floor, best = None, None
    for a, b in combinations(models, 2):
        if not set(a).isdisjoint(b):
            continue
        left, right = results[a], results[b]
        for q in range(1, 8):
            r = 8-q
            if q > len(models[a][2]) or r > len(models[b][2]):
                continue
            low_left = left[0][q][0] if q in left[0] else left[1]
            low_right = right[0][r][0] if r in right[0] else right[1]
            cost = low_left + low_right
            floor = cost if floor is None else min(floor, cost)
            if q in left[0] and r in right[0] and (best is None or cost < best["cost"]):
                best = {"cost": cost, "dyads": (a, b), "thresholds": (q, r),
                        "states": (left[0][q][1], right[0][r][1])}
    return results, floor, best


def enumerate_edge_bundles(c):
    def legal(increments):
        values = [a+b for a, b in zip(c, increments)]
        return (all(values) and values[0]+values[1] >= 4 and values[2]+values[3] >= 4)
    answers = set()
    for increments in product(range(4), repeat=4):
        if not legal(increments):
            continue
        if any(legal(tuple(x - (i == j) for j, x in enumerate(increments)))
               for i, strong in enumerate(increments) if strong):
            continue
        answers.add(increments)
    return answers


def independent_models(real, geometry, models):
    pair_rows, _ = independent_pairs(real, geometry, "dyad_repeat")
    free = replay.masks(real, geometry, 1027)
    counts = {name: Counter(real[name][i] for i in free[name, 0]) for name in real}
    separate = {}
    checks = 0
    for (a, b), pairs in pair_rows.items():
        variables, original, edges, menus = models[a, b]
        menu = []
        for ((x, y), (v, z)), edge, optimized in zip(sorted(pairs), edges, menus):
            locations = ((a, x), (a, v), (b, y), (b, z))
            c = [counts[name][glyph] for name, glyph in locations]
            assert locations == tuple(variables[i] for i in edge)
            assert [min(3, k) for k in c] == [original[i] for i in edge]
            bundles = enumerate_edge_bundles(c)
            assert {tuple(dict(option).get(i, 0) for i in edge) for option in optimized} == bundles
            named = [tuple((spot, n) for spot, n in zip(locations, bundle) if n)
                     for bundle in sorted(bundles)]
            menu.append(named)
            checks += 1
        assert len(pairs) == len(edges) == len(menus)
        separate[a, b] = menu
    return separate, counts, pair_rows, checks


class ExhaustiveSplitCheck:
    def __init__(self):
        self.expanded = 0
        self.completed_queries = {}

    def possible(self, dyad, menu, need, cap):
        key = (dyad, need, cap)
        if key in self.completed_queries:
            return self.completed_queries[key]
        short = [options for options in menu if min(sum(value for _, value in b) for b in options) <= cap]
        if len(short) < need:
            self.completed_queries[key] = False
            return False
        visited = set()

        def find(start, remaining, chosen):
            if remaining == 0:
                return True
            if len(short) - start < remaining:
                return False
            fingerprint = (start, remaining, tuple(sorted(chosen.items())))
            if fingerprint in visited:
                return False
            if self.expanded >= REPLAY_LIMIT:
                raise TimeoutError("independent feasibility state cap")
            visited.add(fingerprint)
            self.expanded += 1
            for i in range(start, len(short) - remaining + 1):
                for bundle in short[i]:
                    merged = chosen.copy()
                    for location, extra in bundle:
                        merged[location] = max(merged.get(location, 0), extra)
                    if sum(merged.values()) <= cap and find(i+1, remaining-1, merged):
                        return True
            return False

        self.completed_queries[key] = find(0, need, {})
        return self.completed_queries[key]


def check_lower_bound(menus, witness_cost):
    audit = ExhaustiveSplitCheck()
    completed = 0
    try:
        for a, b in combinations(sorted(menus), 2):
            if not set(a).isdisjoint(b):
                continue
            for q in range(1, 8):
                r = 8-q
                if q > len(menus[a]) or r > len(menus[b]):
                    continue
                for left_budget in range(witness_cost):
                    right_budget = witness_cost-1-left_budget
                    if audit.possible(a, menus[a], q, left_budget):
                        assert not audit.possible(b, menus[b], r, right_budget)
                    completed += 1
    except TimeoutError:
        return {"exact": False, "split_budget_assignments": completed, "states": audit.expanded}
    return {"exact": True, "split_budget_assignments": completed, "states": audit.expanded}


def verify_witness(best, models, physical_counts, independent_pairs):
    answer, total = [], 0
    for dyad, threshold, state in zip(best["dyads"], best["thresholds"], best["states"]):
        a, b = dyad
        names = models[dyad][0]
        added = {location: n for location, n in zip(names, state) if n}
        witnesses = []
        for pair, row_ids in sorted(independent_pairs[dyad].items()):
            (x, y), (v, z) = pair
            locations = ((a, x), (a, v), (b, y), (b, z))
            counts = [physical_counts[name][glyph] for name, glyph in locations]
            augmented = [count + added.get(loc, 0) for loc, count in zip(locations, counts)]
            if direct_floor(augmented):
                witnesses.append({"arrows": pair, "baseline_counts": counts,
                                  "augmented_counts": augmented, "rows": sorted(row_ids)})
        assert len(witnesses) >= threshold
        total += sum(added.values())
        answer.append({"dyad": dyad, "added_occurrences": [[*site, n] for site, n in added.items()],
                       "covered_transports": witnesses})
    assert total == best["cost"]
    assert sum(len(part["covered_transports"]) for part in answer) >= 8
    return answer


def main():
    tick, start = perf_counter(), w.utc()
    atlas = w.atlas_rows(w.ATLAS.read_bytes())
    with gzip.open(w.BULK / "eyes_null_draws.jsonl.gz", "rt") as log:
        bodies = json.loads(next(log))["bodies"]
    network = aligned_arrows(atlas, bodies, "dyad_repeat")[0]
    postings = w.occurrence_index(bodies, w.free_segments(bodies, atlas, 1027))
    models = {dyad: make_model(dyad, pairs, postings) for dyad, pairs in sorted(network.items())}
    results, least, best = low_cost_result(models)
    real, _ = replay.physical_bodies()
    menus, counts, pair_rows, checked = independent_models(real, replay.atlas_markdown(), models)
    audit, witnesses = None, None
    if best is not None:
        witnesses = verify_witness(best, models, counts, pair_rows)
        audit = check_lower_bound(menus, best["cost"])
    w.write_json(w.OUT / "sightings.json", {
        "lower_cost": least, "witness_cost": best["cost"] if best else None, "witness": witnesses,
        "edge_bundle_checks": checked, "independent_proof": audit,
        "dyads": [{"dyad": dyad, "first_cost_at_threshold": {q: value[0] for q, value in solved.items()},
                   "next_possible_cost": frontier, "states": n}
                  for dyad, (solved, frontier, n) in results.items()],
        "start_utc": start, "end_utc": w.utc(), "seconds": round(perf_counter()-tick, 6),
    })


if __name__ == "__main__":
    main()
