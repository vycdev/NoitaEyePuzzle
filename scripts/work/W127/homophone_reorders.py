"""Exhaust count-preserving sources in W127's paired homophonic menu."""

import json
import random
import signal
import time
from collections import Counter, defaultdict
from itertools import combinations, permutations, product

from homophones import HOMOPHONE_OUTPUT, generate
from prescript import (
    CSV_PATH, JSON_PATH, MENU, NAMES, OUTPUT, SALUTATION, TRANSITION, csv_bodies, utc_now,
)
from reorders import count_head_orders, head_orders, no_double
from replay import physical_bodies


REORDER_OUTPUT = OUTPUT.with_name("homophone_reorders.json")
HEAD_WIDTH = len(SALUTATION)
WIDTH = HEAD_WIDTH + len(TRANSITION)
HEAD_COUNTS = Counter(SALUTATION)
TAIL_COUNTS = Counter(TRANSITION)
LETTERS = tuple(sorted(set(SALUTATION + TRANSITION)))


class EnumerationCap(Exception):
    pass


def raise_cap(_signum, _frame):
    raise EnumerationCap("12-minute process budget")


def source_class_key(fields):
    """Return raw predictive support and the induced union-find partition."""
    head_a, tail_a, head_b, tail_b = fields
    head_glyphs = set(head_a + head_b)
    anchors = tuple(sum(g in head_glyphs for g in tail) for tail in (tail_a, tail_b))
    if min(anchors) < 2:
        return anchors, ()
    parent = list(range(WIDTH))

    def root(index):
        while parent[index] != index:
            index = parent[index]
        return index

    seen = {}
    for cell, glyph in enumerate(head_a + tail_a + head_b + tail_b):
        index = cell % WIDTH
        if glyph in seen:
            low, high = sorted((root(seen[glyph]), root(index)))
            parent[high] = low
        else:
            seen[glyph] = index
    positions = defaultdict(list)
    for index in range(WIDTH):
        positions[root(index)].append(index)
    return anchors, tuple(tuple(group) for group in positions.values())


def classes_by_connectivity(fields):
    """Replay physical relations by explicit pair implications and closure."""
    head_a, tail_a, head_b, tail_b = fields
    cells = head_a + tail_a + head_b + tail_b
    heads = head_a + head_b
    counts = tuple(sum(any(g == h for h in heads) for g in tail) for tail in (tail_a, tail_b))
    if min(counts) < 2:
        return counts, ()
    relation = {position: {position} for position in range(WIDTH)}
    for i, j in combinations(range(len(cells)), 2):
        if cells[i] == cells[j]:
            union = relation[i % WIDTH] | relation[j % WIDTH]
            for position in union:
                relation[position] = union
    groups = sorted({tuple(sorted(group)) for group in relation.values()})
    return counts, tuple(groups)


def enumerate_sources(groups):
    head_left = HEAD_COUNTS.copy()
    tail_left = TAIL_COUNTS.copy()
    assignable = []
    for group in groups:
        head = sum(i < HEAD_WIDTH for i in group)
        tail = len(group) - head
        options = [c for c in LETTERS if HEAD_COUNTS[c] >= head and TAIL_COUNTS[c] >= tail]
        if not options:
            return set()
        assignable.append((group, head, tail, options))
    assignable.sort(key=lambda row: (len(row[3]), -len(row[0]), row[0]))
    source = [""] * WIDTH
    found = set()

    def visit(depth):
        if depth == len(assignable):
            found.add((tuple(source[:HEAD_WIDTH]), tuple(source[HEAD_WIDTH:])))
            return
        group, head, tail, options = assignable[depth]
        for letter in options:
            if head_left[letter] < head or tail_left[letter] < tail:
                continue
            head_left[letter] -= head
            tail_left[letter] -= tail
            for i in group:
                source[i] = letter
            visit(depth + 1)
            head_left[letter] += head
            tail_left[letter] += tail

    visit(0)
    return found


def replay_sources(groupings):
    """Exhaust head orders and then fill legal unbound transition positions."""
    found = {groups: set() for groups in groupings}
    constraints = []
    for groups in groupings:
        head_equations, tail_equations = [], []
        impossible_tail = False
        for group in groups:
            head = tuple(i for i in group if i < HEAD_WIDTH)
            tail = tuple(i - HEAD_WIDTH for i in group if i >= HEAD_WIDTH)
            if len(tail) > 1:
                impossible_tail = True
                break
            if head:
                head_equations.extend((a, head[0]) for a in head[1:])
                if tail:
                    tail_equations.append((tail[0], head[0]))
        if not impossible_tail:
            constraints.append((groups, head_equations, tail_equations))
    for head in head_orders():
        for groups, head_equations, tail_equations in constraints:
            if any(head[i] != head[j] for i, j in head_equations):
                continue
            assigned = {tail_i: head[head_i] for tail_i, head_i in tail_equations}
            values = set(assigned.values())
            if len(values) != len(assigned) or not values <= set(TRANSITION):
                continue
            remaining_chars = [c for c in TRANSITION if c not in values]
            for order in permutations(remaining_chars):
                remaining = iter(order)
                tail = tuple(assigned[i] if i in assigned else next(remaining)
                             for i in range(len(TRANSITION)))
                found[groups].add((head, tail))
    return found


def extract(packet, a, b):
    fields = []
    for index, head, tail in (a, b):
        fields.extend((tuple(packet[index][head + i] for i in range(HEAD_WIDTH)),
                       tuple(packet[index][tail + i] for i in range(len(TRANSITION)))))
    return tuple(fields)


def run_control():
    _, layout, bodies, _, fresh = generate(200)
    site_a, site_b = (0, *layout[0]), (1, *layout[1])
    fields = extract(bodies, site_a, site_b)
    anchors, groups = source_class_key(fields)
    assert (anchors, groups) == classes_by_connectivity(fields)
    main = enumerate_sources(groups)
    assert main == replay_sources([groups])[groups]
    assert (SALUTATION, TRANSITION) in main
    head, tail, other_head, other_tail = fields
    foil_tail = (tail[0], fresh[0], tail[2], tail[3], fresh[1], tail[5])
    foil = (head, foil_tail, other_head, other_tail)
    foil_anchors, foil_groups = source_class_key(foil)
    assert (foil_anchors, foil_groups) == classes_by_connectivity(foil)
    assert not foil_groups and foil_anchors[0] == 1
    return {
        "shared_chart_source_pairs": len(main),
        "shared_chart_anchor_counts": anchors,
        "foil_anchor_counts": foil_anchors,
    }


def exact_eye_support(bodies, physical):
    candidates = defaultdict(list)
    raw_counts = Counter()
    for body_a, body_b in combinations(range(len(bodies)), 2):
        for (s_a, t_a), (s_b, t_b) in product(MENU, repeat=2):
            site_a = (body_a, s_a, t_a)
            site_b = (body_b, s_b, t_b)
            anchors, groups = source_class_key(extract(bodies, site_a, site_b))
            physical_result = classes_by_connectivity(extract(physical, site_a, site_b))
            assert (anchors, groups) == physical_result
            raw_counts[min(anchors)] += 1
            if groups:
                candidates[groups].append((site_a, site_b))
    exhaustive = {groups: enumerate_sources(groups) for groups in candidates}
    assert exhaustive == replay_sources(candidates)
    site_counts = []
    totals = Counter()
    variable = Counter()
    for groups, orders in exhaustive.items():
        for a, b in candidates[groups]:
            shifted = a[2] != b[2] and a[2] - a[1] != b[2] - b[1]
            site_counts.append([a, b, len(orders), shifted])
            totals.update(orders)
            if shifted:
                variable.update(orders)
    return raw_counts, site_counts, totals, variable


def histogram(totals, population, adjacencies_allowed):
    values = Counter(score for (head, _), score in totals.items()
                     if adjacencies_allowed or no_double(head))
    values[0] = population - sum(values.values())
    return dict(sorted(values.items()))


def run():
    started = utc_now()
    clock = time.monotonic()
    controls = run_control()
    bodies = csv_bodies(CSV_PATH)
    physical = physical_bodies(JSON_PATH, NAMES)
    assert bodies == physical
    raw_counts, sites, totals, variable = exact_eye_support(bodies, physical)
    earlier = json.loads(HOMOPHONE_OUTPUT.read_text(encoding="utf-8"))
    assert totals[(SALUTATION, TRANSITION)] == len(earlier["eye"]["paired_placements"])
    for replicate, score in enumerate(earlier["reorder_pair_counts"]):
        rng = random.Random(127040000 + replicate)
        head, tail = list(SALUTATION), list(TRANSITION)
        rng.shuffle(head)
        rng.shuffle(tail)
        assert score == totals[(tuple(head), tuple(tail))]
    population, no_adjacent_population = (count * 720 for count in count_head_orders())
    return {
        "started_utc": started,
        "finished_utc": utc_now(),
        "seconds": time.monotonic() - clock,
        "state": "COMPLETE",
        "controls": controls,
        "raw_minimum_head_membership_counts": dict(sorted(raw_counts.items())),
        "eligible_site_pair_counts": sites,
        "all_scores": histogram(totals, population, True),
        "no_adjacent_scores": histogram(totals, no_adjacent_population, False),
        "distinct_offset_and_gap_scores": histogram(variable, population, True),
        "distinct_offset_and_gap_no_adjacent_scores": histogram(variable, no_adjacent_population, False),
    }


def main():
    signal.signal(signal.SIGALRM, raise_cap)
    signal.alarm(12 * 60)
    try:
        output = run()
    except EnumerationCap as error:
        output = {"state": "UNKNOWN", "reason": str(error), "finished_utc": utc_now()}
    finally:
        signal.alarm(0)
    REORDER_OUTPUT.write_text(json.dumps(output, separators=(",", ":")) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in output.items()
                      if key != "eligible_site_pair_counts"}))


if __name__ == "__main__":
    main()
