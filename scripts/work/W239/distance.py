"""Exact scalar repair counts for W239, with a second min-cost flow verifier."""

import itertools
import json
import random
import time
from collections import Counter, deque
from dataclasses import replace

from replay import physical_replay, source_replay
from screen import (
    Panel, literal_words, load_csv, placement_menu, plant_pair,
    source_controls, variants, window, write_json,
)


ANCHOR_SEED = 239023
PLANT_SEED = 239021
TINY_SEED = 239024


def weights(letters, glyphs):
    occurrences = {}
    for letter, glyph in zip(letters, glyphs):
        occurrences.setdefault(letter, Counter())[glyph] += 1
    return tuple(occurrences.values())


def dense_agreement(rows):
    """Rectangular assignment with zero-weight columns for unused glyphs."""
    columns = sorted(set().union(*rows))
    n = len(rows)
    width = max(n, len(columns))
    maxima = tuple(max(row.values()) for row in rows)
    costs = [
        [maximum - row[glyph] for glyph in columns] + [maximum] * (width - len(columns))
        for row, maximum in zip(rows, maxima)
    ]
    row_price = [0] * (n + 1)
    column_price = [0] * (width + 1)
    owner = [0] * (width + 1)
    previous = [0] * (width + 1)
    infinity = float("inf")
    for row_index in range(1, n + 1):
        owner[0] = row_index
        slack = [infinity] * (width + 1)
        seen = [False] * (width + 1)
        column = 0
        while True:
            seen[column] = True
            row = owner[column]
            costs_at_row = costs[row - 1]
            best_slack = infinity
            for j in range(1, width + 1):
                if seen[j]:
                    continue
                reduced = costs_at_row[j - 1] - row_price[row] - column_price[j]
                if reduced < slack[j]:
                    slack[j] = reduced
                    previous[j] = column
                if slack[j] < best_slack:
                    best_slack = slack[j]
                    next_column = j
            for j in range(width + 1):
                if seen[j]:
                    row_price[owner[j]] += best_slack
                    column_price[j] -= best_slack
                else:
                    slack[j] -= best_slack
            column = next_column
            if owner[column] == 0:
                break
        while column:
            predecessor = previous[column]
            owner[column] = owner[predecessor]
            column = predecessor
    min_cost = -column_price[0]
    assert min_cost == sum(costs[row - 1][j - 1] for j, row in enumerate(owner[1:], start=1) if row)
    return sum(maxima) - min_cost


def sparse_agreement(rows):
    """Maximum agreement via negative-cost augmenting paths on observed edges."""
    labels = sorted(set().union(*rows))
    source = len(rows) + len(labels)
    sink = source + 1
    graph = [[] for _ in range(sink + 1)]
    glyph_nodes = {glyph: j for j, glyph in enumerate(labels, start=len(rows))}

    def connect(left, right, cost):
        graph[left].append([right, len(graph[right]), 1, cost])
        graph[right].append([left, len(graph[left]) - 1, 0, -cost])

    for left, row in enumerate(rows):
        connect(source, left, 0)
        for glyph, count in row.items():
            connect(left, glyph_nodes[glyph], -count)
    for node in glyph_nodes.values():
        connect(node, sink, 0)
    best = 0
    while True:
        distance = [float("inf")] * len(graph)
        parent = [None] * len(graph)
        in_queue = [False] * len(graph)
        distance[source] = 0
        active = deque([source])
        in_queue[source] = True
        while active:
            node = active.popleft()
            in_queue[node] = False
            for edge_index, (neighbor, _, remaining, cost) in enumerate(graph[node]):
                step = distance[node] + cost
                if remaining and step < distance[neighbor]:
                    distance[neighbor] = step
                    parent[neighbor] = (node, edge_index)
                    if not in_queue[neighbor]:
                        active.append(neighbor)
                        in_queue[neighbor] = True
        if distance[sink] >= 0:
            return best
        best -= distance[sink]
        node = sink
        while node != source:
            previous, edge = parent[node]
            _, reverse, _, _ = graph[previous][edge]
            graph[previous][edge][2] = 0
            graph[node][reverse][2] = 1
            node = previous


def repair(letters, glyphs, solver):
    assert len(letters) == len(glyphs)
    return len(letters) - solver(weights(letters, glyphs))


def tiny_audit():
    rng = random.Random(TINY_SEED)
    for _ in range(240):
        length = rng.randint(1, 13)
        letters = tuple(rng.choices(range(rng.randint(1, 5)), k=length))
        glyphs = tuple(rng.choices(range(rng.randint(1, 5)), k=length))
        symbols = sorted(set(letters))
        labels = sorted(set(glyphs))
        unused = list(range(5, 5 + max(0, len(symbols) - len(labels))))
        best = min(
            sum(dict(zip(symbols, choices))[letter] != glyph for letter, glyph in zip(letters, glyphs))
            for choices in itertools.permutations(labels + unused, len(symbols))
        )
        assert repair(letters, glyphs, dense_agreement) == best
        assert repair(letters, glyphs, sparse_agreement) == best
    return 240


def distance_menu(panels, quotes, solver, full=False):
    templates = tuple(quote.letters for quote in quotes)
    menu = placement_menu(panels, quotes)
    solo = tuple({site: repair(letters, glyphs, solver) for site, glyphs in group.items()}
                 for letters, group in zip(templates, menu))
    options = sorted(
        (left_gap + right_gap, left_site, right_site)
        for left_site, left_gap in solo[0].items() for right_site, right_gap in solo[1].items()
        if left_site[0] != right_site[0]
    )
    joints = {}
    letters = "".join(templates)
    best = len(letters) + 1
    for lower, left_site, right_site in options:
        if not full and lower > best:
            break
        glyphs = menu[0][left_site] + menu[1][right_site]
        d = repair(letters, glyphs, solver)
        assert lower <= d
        joints[left_site, right_site] = d
        best = min(best, d)
    assert options and joints
    return solo, joints, best, len(options)


def independently_score(panels, quotes):
    """Find the same menu minimum with independent visit and cutoff order."""
    lengths = [len(quote.letters) for quote in quotes]
    left, right = [{}, {}]
    for body, panel in enumerate(panels):
        for offset in panel.starts:
            for arm, spans in enumerate((left, right)):
                end = offset + lengths[arm]
                if end <= len(panel.values):
                    view = panel.values[offset:end]
                    spans[(body, offset)] = (view, repair(quotes[arm].letters, view, sparse_agreement))
    upper = sum(lengths)
    evaluated = 0
    ordered_right = sorted(right.items(), key=lambda item: item[1][1])
    pooled = quotes[0].letters + quotes[1].letters
    for left_site, (first, bound_a) in sorted(left.items(), key=lambda item: item[1][1]):
        for right_site, (second, bound_b) in ordered_right:
            if bound_a + bound_b > upper:
                break
            if left_site[0] != right_site[0]:
                upper = min(upper, repair(pooled, first + second, sparse_agreement))
                evaluated += 1
    return upper, evaluated


def virtual_menu(panels, quotes, rng):
    lengths = tuple(len(quote.letters) for quote in quotes)
    out = []
    for panel in panels:
        length = len(panel.values)
        starts = [0]
        for start, next_start in zip(panel.starts[1:], (*panel.starts[2:], length)):
            eligibility = tuple(start + n <= length for n in lengths)
            band = [j for j in range(start, next_start) if tuple(j + n <= length for n in lengths) == eligibility]
            starts.append(rng.choice(band))
        out.append(Panel(panel.values, tuple(starts)))
    return tuple(out)


def corrupt(arm, where, quote, letter, unavailable, rng):
    panel_id, start = where
    changed = list(arm)
    panel = arm[panel_id]
    offsets = [i for i, current in enumerate(quote.letters) if current == letter and i not in quote.root]
    assert len(offsets) >= 2
    location = start + rng.choice(offsets)
    excluded = unavailable | set(panel.values[max(0, location - 1):location + 2])
    new = rng.choice([glyph for glyph in range(83) if glyph not in excluded])
    values = list(panel.values)
    values[location] = new
    changed[panel_id] = replace(panel, values=tuple(values))
    unavailable.add(new)
    return tuple(changed)


def dry_run(panels, quotes):
    rng = random.Random(PLANT_SEED)
    result = []
    lengths = tuple(len(quote.letters) for quote in quotes)
    for case in range(24):
        (shared, split), (left, right, third_type, third) = plant_pair(panels, quotes, rng, case % 2)
        counts = ((0, 0), (1, 0), (0, 1), (1, 1))[case // 6]
        unavailable = set(window(shared, third, lengths[third_type]))
        for where, length in zip((left, right), lengths):
            unavailable.update(window(shared, where, length))
        for index, (where, letter) in enumerate(zip((left, right), "NI")):
            if counts[index]:
                shared = corrupt(shared, where, quotes[index], letter, unavailable, rng)
                if third_type == index:
                    shared = corrupt(shared, third, quotes[index], letter, unavailable, rng)
        solo, joints, best, _ = distance_menu(shared, quotes, dense_agreement, full=True)
        assert tuple(solo[i][where] for i, where in enumerate((left, right))) == counts
        assert joints[left, right] == sum(counts) == best
        assert independently_score(shared, quotes)[0] == best
        split_solo, split_joints, split_best, _ = distance_menu(split, quotes, dense_agreement, full=True)
        assert split_solo[0][left] == split_solo[1][right] == 0
        assert split_joints[left, right] > 0 and split_best > 0
        assert independently_score(split, quotes)[0] == split_best
        result.append({"expected": counts, "shared": best, "split": split_best})
    return result


def hist(values):
    return dict(sorted(Counter(values).items()))


def score_menus(panels, quotes, draws, rng):
    source_null = []
    anchor_null = []
    for words in draws:
        shuffled, = variants(words, ("across_words",)).values()
        displaced = virtual_menu(panels, quotes, rng)
        for cohort, shape, phrases in ((source_null, panels, shuffled), (anchor_null, displaced, quotes)):
            solo, joints, lower, total = distance_menu(shape, phrases, dense_agreement)
            separately, checked = independently_score(shape, phrases)
            assert lower == separately
            cohort.append({
                "min_solo": [min(gaps.values()) for gaps in solo],
                "joint_min": lower, "dense_checked": len(joints), "sparse_checked": checked,
                "total_pairs": total,
            })
    return source_null, anchor_null


def main():
    start = time.perf_counter()
    tiny = tiny_audit()
    words, lines = literal_words()
    normalized = variants(words, ("across_words",))
    source_replay(normalized, lines)
    quotes, = normalized.values()
    panels, csv_rows = load_csv()
    physical_replay(panels, csv_rows)
    dry = dry_run(panels, quotes)
    eye = distance_menu(panels, quotes, dense_agreement, full=True)
    assert eye == distance_menu(panels, quotes, sparse_agreement, full=True)
    solo, joints, best, pairs = eye
    assert len(joints) == pairs
    draws, proposals = source_controls(words)
    source, anchors = score_menus(panels, quotes, draws, random.Random(ANCHOR_SEED))
    tails = [1 + sum(row["joint_min"] <= best for row in null) for null in (source, anchors)]
    report = {
        "min_solo": [min(gaps.values()) for gaps in solo],
        "solo_histograms": [hist(gaps.values()) for gaps in solo],
        "min_joint": best,
        "joint_histogram": hist(joints.values()),
        "solo_placements": [[(site, gap) for site, gap in data.items()] for data in solo],
        "joint_placements": [(sites, distance) for sites, distance in joints.items()],
        "null_tails": [(tail, 400) for tail in tails],
        "tiny_checks": tiny,
        "plant_cases": dry,
        "source_proposals": proposals,
        "source_null": source,
        "virtual_anchor_null": anchors,
        "elapsed_seconds": time.perf_counter() - start,
    }
    write_json("distance.json", report)
    summary = {k: report[k] for k in (
        "min_solo", "solo_histograms", "min_joint", "joint_histogram", "null_tails", "tiny_checks", "elapsed_seconds"
    )}
    print(json.dumps(summary))


if __name__ == "__main__":
    main()
