#!/usr/bin/env python3
"""Certify exact edit distances between W281's known spans and one chart."""

import argparse
from collections import Counter, defaultdict, deque
from dataclasses import dataclass
from functools import lru_cache
from itertools import product
import json
import random
from time import perf_counter

import inputs
import replay
from screen import SOURCE, SPACES, encoding, utc


OUT = inputs.ROOT / "results/work/W281/repairs_flow.json"
EDITS = ("fixed", "surplus", "missing")


def assignment(cost):
    """Return a rectangular minimum assignment and its integral dual bound."""
    n, m = len(cost), len(cost[0])
    assert 0 < n <= m
    u, v = [0] * (n + 1), [0] * (m + 1)
    owner, previous = [0] * (m + 1), [0] * (m + 1)
    infinity = 1 + sum(max(row) for row in cost)
    for row in range(1, n + 1):
        owner[0] = row
        distance = [infinity] * (m + 1)
        used = [False] * (m + 1)
        column = 0
        while True:
            used[column] = True
            active = owner[column]
            row_cost = cost[active - 1]
            delta, next_column = infinity, 0
            for other in range(1, m + 1):
                if used[other]:
                    continue
                reduced = row_cost[other - 1] - u[active] - v[other]
                if reduced < distance[other]:
                    distance[other] = reduced
                    previous[other] = column
                if distance[other] < delta:
                    delta, next_column = distance[other], other
            assert next_column
            for other in range(m + 1):
                if used[other]:
                    u[owner[other]] += delta
                    v[other] -= delta
                elif distance[other] != infinity:
                    distance[other] -= delta
            column = next_column
            if not owner[column]:
                break
        while column:
            earlier = previous[column]
            owner[column] = owner[earlier]
            column = earlier
    chosen = [(row - 1, col - 1) for col, row in enumerate(owner[1:], 1) if row]
    score = sum(cost[i][j] for i, j in chosen)
    assert len({i for i, _ in chosen}) == n and len({j for _, j in chosen}) == n
    assert all(value <= 0 for value in v[1:])
    assert all(u[i + 1] + v[j + 1] <= value for i, row in enumerate(cost) for j, value in enumerate(row))
    assert score == sum(u[1:]) + sum(v[1:])
    return score


def retained(weights, capacity):
    tags = sorted({tag for tag, _ in weights})
    glyphs = sorted({glyph for _, glyph in weights})
    ceiling = max(weights.values())
    slots = [tag for tag in tags for _ in range(capacity)]
    padding = max(0, len(slots) - len(glyphs))
    rows = {tag: [ceiling - weights[tag, glyph] for glyph in glyphs] + [ceiling] * padding
            for tag in tags}
    cost = assignment([rows[tag] for tag in slots])
    return len(slots) * ceiling - cost


def score_component(contested, free, capacity, frontier):
    indices = {tag: i for i, tag in enumerate(free)}
    if frontier:
        # A tag whose last contested label has passed only contributes its
        # best remaining exclusive labels. Its occupancy can leave the state.
        last = {}
        for i, choices in enumerate(contested):
            for tag, _ in choices:
                last[indices[tag]] = i
        endings = [tuple(j for j, final in last.items() if final == i)
                   for i in range(len(contested))]
        private = tuple(j for j in range(len(free)) if j not in last)
    else:
        endings = [()] * len(contested)
        private = tuple(range(len(free)))
    exclusives = [tuple(sum(weights[:k]) for k in range(capacity + 1))
                  for weights in free.values()]
    choices_by_index = [[(indices[tag], weight) for tag, weight in choices]
                        for choices in contested]

    @lru_cache(None)
    def finish(i, used):
        if i == len(contested):
            return sum(exclusives[j][capacity - used[j]] for j in private)
        options = [(-1, 0)] + [(j, weight) for j, weight in choices_by_index[i] if used[j] < capacity]
        best = 0
        for j, weight in options:
            later = list(used)
            if j != -1:
                later[j] += 1
            for expired in endings[i]:
                weight += exclusives[expired][capacity - later[expired]]
                later[expired] = 0
            best = max(best, weight + finish(i + 1, tuple(later)))
        return best

    best = finish(0, (0,) * len(free))
    finish.cache_clear()
    return best


def score_component_by_flow(supports, capacity):
    """Alternative component verifier using sparse residual augmenting paths."""
    tags = sorted(supports)
    glyphs = sorted({glyph for neighbors in supports.values() for glyph in neighbors})
    glyph_nodes = {g: 1 + len(tags) + i for i, g in enumerate(glyphs)}
    sink = 1 + len(tags) + len(glyphs)
    edges = [[] for _ in range(sink + 1)]

    def connect(a, b, slots, cost):
        edges[a].append([b, len(edges[b]), slots, cost])
        edges[b].append([a, len(edges[a]) - 1, 0, -cost])

    for i, tag in enumerate(tags, 1):
        connect(0, i, capacity, 0)
        for g, w in supports[tag].items():
            connect(i, glyph_nodes[g], 1, -w)
    for col in glyph_nodes.values():
        connect(col, sink, 1, 0)

    score = 0
    while True:
        distance = [float("inf")] * len(edges)
        prior = [None] * len(edges)
        distance[0] = 0
        todo, queued = deque([0]), {0}
        while todo:
            i = todo.popleft()
            queued.remove(i)
            for j, (v, _, remaining, cost) in enumerate(edges[i]):
                candidate = distance[i] + cost
                if remaining > 0 and candidate < distance[v]:
                    distance[v] = candidate
                    prior[v] = i, j
                    if v not in queued:
                        todo.append(v)
                        queued.add(v)
        if distance[sink] >= 0:
            return score
        score -= distance[sink]
        v = sink
        while v:
            i, j = prior[v]
            _, reverse_index, _, _ = edges[i][j]
            edges[i][j][2] -= 1
            edges[v][reverse_index][2] += 1
            v = i


def component_retained(weights, capacity, *, frontier=False, flow=False):
    """Independent optimization by allocating only glyphs contested across tags."""
    supports = defaultdict(dict)
    reverse = defaultdict(set)
    for (tag, glyph), weight in weights.items():
        supports[tag][glyph] = weight
        reverse[glyph].add(tag)
    pending = set(supports)
    total = 0
    while pending:
        component = {min(pending)}
        frontier = list(component)
        while frontier:
            for glyph in supports[frontier.pop()]:
                for tag in reverse[glyph] - component:
                    component.add(tag)
                    frontier.append(tag)
        pending -= component
        if flow:
            total += score_component_by_flow({tag: supports[tag] for tag in component}, capacity)
            continue
        shared = {g for tag in component for g in supports[tag] if len(reverse[g]) > 1}
        free = {tag: sorted((w for g, w in supports[tag].items() if g not in shared), reverse=True)
                for tag in sorted(component)}
        contested = [tuple(sorted((tag, supports[tag][g]) for tag in reverse[g]))
                     for g in sorted(shared)]
        total += score_component(contested, free, capacity, frontier)
    return total


def cap_one_bound(pairs):
    row, col = defaultdict(Counter), defaultdict(Counter)
    for tag, glyph in pairs:
        row[tag][glyph] += 1
        col[glyph][tag] += 1
    return min(sum(max(frequency.values()) for frequency in index.values()) for index in (row, col))


def verify_bound(weights, bound):
    by_tag = sorted(weights, key=lambda pair: (pair[0], -weights[pair]))
    by_glyph = sorted(weights, key=lambda pair: (pair[1], -weights[pair]))
    row = {tag: weights[tag, glyph] for tag, glyph in reversed(by_tag)}
    column = {glyph: weights[tag, glyph] for tag, glyph in reversed(by_glyph)}
    assert min(sum(row.values()), sum(column.values())) == bound


@dataclass(frozen=True)
class Alignment:
    panel: str
    spaces: bool
    start: int
    gap: int
    edit: str
    slip: int


def carrier_lengths(n, edit):
    if edit == "surplus":
        return n + 1, range(n + 1)
    if edit == "missing":
        return n - 1, range(n)
    return n, (-1,)


def aligned_length(n, edit):
    return n - int(edit == "missing")


def positions(alignment, cut, size, total):
    """Build the carrier from tagged text slots and unassigned glyph slots."""
    slots = list(range(size))
    if alignment.edit == "missing":
        slots.pop(alignment.slip)
        marker = cut - int(alignment.slip < cut)
    else:
        marker = cut
    if alignment.gap:
        slots.insert(marker, None)
    if alignment.edit == "surplus":
        extra = alignment.slip + int(alignment.gap and alignment.slip >= cut)
        slots.insert(extra, None)
    assert len(slots) == total
    return [(token, alignment.start + pos) for pos, token in enumerate(slots) if token is not None]


def coordinate_replay(alignment, cut, size, span):
    # Direct index arithmetic tested against the slot insert/delete method.
    retained = []
    for i in range(size):
        if alignment.edit == "missing" and i == alignment.slip:
            continue
        displacement = alignment.gap if i >= cut else 0
        if alignment.edit == "missing" and i > alignment.slip:
            displacement -= 1
        if alignment.edit == "surplus" and i >= alignment.slip:
            displacement += 1
        retained.append((i, alignment.start + i + displacement))
    omitted = sorted(set(range(alignment.start, alignment.start + span)) - {pos for _, pos in retained})
    if alignment.gap and not (
        alignment.edit == "surplus" and alignment.slip == cut
    ):
        marker = alignment.start + cut
        marker += int(alignment.edit == "surplus" and alignment.slip < cut)
        marker -= int(alignment.edit == "missing" and alignment.slip < cut)
        assert marker in omitted
    assert len(omitted) == alignment.gap + (alignment.edit == "surplus")
    return retained, omitted


def exhaustive():
    trials = 0
    for size in range(1, 6):
        for tags in product("AB", repeat=size):
            for glyphs in product((0, 1), repeat=size):
                weights = Counter(zip(tags, glyphs))
                for cap in (1, 3):
                    # Exhaust every assignment of the observed glyphs to both
                    # tags or to an unused status.
                    brute = max(sum(weights[tag, glyph] for glyph, tag in enumerate(chart) if tag)
                                for chart in product(("", "A", "B"), repeat=2)
                                if chart.count("A") <= cap and chart.count("B") <= cap)
                    assert retained(weights, cap) == component_retained(weights, cap) == brute
                    assert component_retained(weights, cap, frontier=True) == brute
                    assert component_retained(weights, cap, flow=True) == brute
                    trials += 1
    return trials


def exercise(forms):
    rng = random.Random(281904)
    checked = 0
    for spaces, gap, edit in product(SPACES, (0, 1), EDITS):
        tags, cut, _ = forms[spaces]
        width, slips = carrier_lengths(len(tags), edit)
        glyphs = dict(zip(dict.fromkeys(tags), rng.sample(range(83), len(set(tags)))))
        unused = next(g for g in range(83) if g not in glyphs.values())
        for slip in slips:
            alignment = Alignment("E1", spaces, 24, gap, edit, slip)
            coordinates = positions(alignment, cut, len(tags), width + gap)
            assert coordinates == coordinate_replay(alignment, cut, len(tags), width + gap)[0]
            assert len(coordinates) == aligned_length(len(tags), edit)
            clean = Counter((tags[i], glyphs[tags[i]]) for i, _ in coordinates)
            assert retained(clean, 1) == len(coordinates)
            # One extra name for a frequent tag has a known optimum of one
            # change at capacity one, and zero at capacity three.
            tag = next(tag for (tag, g), count in clean.items() if count > 1)
            broken = clean.copy()
            broken[tag, glyphs[tag]] -= 1
            broken[tag, unused] += 1
            assert retained(broken, 1) == component_retained(broken, 1) == len(coordinates) - 1
            assert retained(broken, 3) == component_retained(broken, 3) == len(coordinates)
            checked += 1
    return checked


def scan(edit, forms, bodies, frontier, flow):
    minimum = None
    cap3_min = None
    winners, cap3_winners = [], []
    counters = Counter()
    distributions = defaultdict(Counter)
    for panel, body in bodies.items():
        for spaces, (tags, cut, _) in forms.items():
            width, slips = carrier_lengths(len(tags), edit)
            aligned = aligned_length(len(tags), edit)
            for gap in (0, 1):
                span = width + gap
                for start in range(inputs.MASK, len(body) - span + 1):
                    for slip in slips:
                        alignment = Alignment(panel, spaces, start, gap, edit, slip)
                        layout = positions(alignment, cut, len(tags), span)
                        check, omitted = coordinate_replay(alignment, cut, len(tags), span)
                        assert len(layout) == aligned and layout == check
                        pairs = [(tags[token], body[pos]) for token, pos in layout]
                        weights = Counter(pairs)
                        counters["alignments"] += 1
                        if edit != "fixed":
                            bound = cap_one_bound(pairs)
                            verify_bound(weights, bound)
                            if minimum is not None and aligned - bound > minimum:
                                counters["pruned_by_bound"] += 1
                                continue
                        distance = aligned - retained(weights, 1)
                        assert aligned - component_retained(weights, 1, frontier=frontier, flow=flow) == distance
                        counters["optimized_in_both_solvers"] += 1
                        settings = dict(vars(alignment), omitted_body_cells=omitted)
                        if minimum is None or distance < minimum:
                            minimum, winners = distance, []
                        if distance == minimum:
                            winners.append(settings)
                        if edit == "fixed":
                            distributions["capacity_one"][distance] += 1
                            aliases = aligned - retained(weights, 3)
                            assert aligned - component_retained(weights, 3, frontier=frontier, flow=flow) == aliases
                            distributions["capacity_three"][aliases] += 1
                            if cap3_min is None or aliases < cap3_min:
                                cap3_min, cap3_winners = aliases, []
                            if aliases == cap3_min:
                                cap3_winners.append(settings)
    return {
        "counts": counters, "capacity_one_minimum": minimum, "capacity_one_winners": winners,
        "capacity_three_minimum": cap3_min, "capacity_three_winners": cap3_winners,
        "fixed_distributions": distributions,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--preflight", action="store_true", help="run only target-free sanity checks")
    engines = parser.add_mutually_exclusive_group()
    engines.add_argument("--frontier", action="store_true", help="release occupancy after a label component's last use")
    engines.add_argument("--flow", action="store_true", help="audit each component by sparse residual flow")
    args = parser.parse_args()
    flow = args.flow or not args.frontier
    started = utc()
    clock = perf_counter()
    forms = {s: encoding(SOURCE, s, "tagged") for s in SPACES}
    tiny = exhaustive()
    plants = exercise(forms)
    if args.preflight:
        print(f"W281 repair preflight passed {tiny} tiny checks and {plants} planted cases", utc())
        return
    receipts, messages, atlas, physical = inputs.load()
    _, checked, _ = replay.coordinates(messages, atlas)
    assert physical == checked
    bodies = {p: tuple(cell["value"] for cell in cells) for p, cells in checked.items()}
    results = {}
    for edit in EDITS:
        results[edit] = scan(edit, forms, bodies, args.frontier, flow)
        print(edit, results[edit]["counts"], utc(), flush=True)
    report = {
        "started_utc": started, "ended_utc": utc(), "wall_seconds": perf_counter() - clock,
        "inputs": receipts, "tiny_checks": tiny, "plants": plants, "plant_seed": 281904,
        "results": results, "released_finished_tag_occupancies": args.frontier, "flow_component_audit": flow,
    }
    output = OUT.with_name("repairs_frontier.json") if args.frontier else OUT
    output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for edit, row in results.items():
        print(edit, row["counts"], row["capacity_one_minimum"], row["capacity_three_minimum"])
    print("Elapsed seconds", report["wall_seconds"])


if __name__ == "__main__":
    main()
