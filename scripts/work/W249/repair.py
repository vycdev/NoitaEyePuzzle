"""Count minimum observation releases for one-chart fits of supplied clauses."""

from __future__ import annotations

import json
import random
from collections import Counter, defaultdict, deque
from itertools import combinations
from time import perf_counter

from scripts.work.W249.replay import conflicting_pairs, physical_corpus
from scripts.work.W249.screen import (OUT, display_slot, csv_corpus, practice_cases, scan,
                                      source_templates, templates)


def retained_assignment(weights):
    """Maximum-weight rectangular assignment with zero-weight dummies."""
    letters = sorted({c for c, _ in weights})
    glyphs = sorted({v for _, v in weights})
    columns = max(len(letters), len(glyphs))
    if not columns:
        return 0
    maximum = max(weights.values())
    costs = [[maximum - weights.get((c, v), 0) for v in glyphs] + [maximum] * (columns - len(glyphs))
             for c in letters]
    left_potential = [0] * (len(letters) + 1)
    right_potential = [0] * (columns + 1)
    matched = [0] * (columns + 1)
    links = [0] * (columns + 1)
    for row in range(1, len(letters) + 1):
        matched[0] = row
        current = 0
        visited = [False] * (columns + 1)
        distance = [float("inf")] * (columns + 1)
        while True:
            visited[current] = True
            worker = matched[current]
            delta = float("inf")
            next_col = 0
            for col in range(1, columns + 1):
                if visited[col]:
                    continue
                edge = costs[worker - 1][col - 1] - left_potential[worker] - right_potential[col]
                if edge < distance[col]:
                    distance[col] = edge
                    links[col] = current
                if distance[col] < delta:
                    delta = distance[col]
                    next_col = col
            for col in range(columns + 1):
                if visited[col]:
                    left_potential[matched[col]] += delta
                    right_potential[col] -= delta
                else:
                    distance[col] -= delta
            current = next_col
            if not matched[current]:
                break
        while current:
            previous = links[current]
            matched[current] = matched[previous]
            current = previous
    return sum(maximum - costs[row - 1][col - 1] for col, row in enumerate(matched[1:], 1) if row)


def retained_flow(weights):
    """Independent min-cost unit-capacity flow over observed associations."""
    letters = sorted({c for c, _ in weights})
    glyphs = sorted({v for _, v in weights})
    left = {c: i + 1 for i, c in enumerate(letters)}
    right = {v: len(letters) + i + 1 for i, v in enumerate(glyphs)}
    sink = len(letters) + len(glyphs) + 1
    graph = [[] for _ in range(sink + 1)]

    def edge(a, b, cost):
        graph[a].append([b, len(graph[b]), 1, cost])
        graph[b].append([a, len(graph[a]) - 1, 0, -cost])

    for node in left.values():
        edge(0, node, 0)
    for node in right.values():
        edge(node, sink, 0)
    for (c, v), count in weights.items():
        edge(left[c], right[v], -count)

    total = best = 0
    while True:
        distance = [float("inf")] * len(graph)
        previous = [None] * len(graph)
        distance[0] = 0
        pending = deque([0])
        queued = {0}
        while pending:
            node = pending.popleft()
            queued.remove(node)
            for index, (other, _, capacity, cost) in enumerate(graph[node]):
                proposal = distance[node] + cost
                if not capacity or proposal >= distance[other]:
                    continue
                distance[other] = proposal
                previous[other] = (node, index)
                if other not in queued:
                    pending.append(other)
                    queued.add(other)
        if previous[sink] is None:
            return -best
        v = sink
        while v:
            node, index = previous[v]
            forward = graph[node][index]
            forward[2] = 0
            graph[v][forward[1]][2] = 1
            v = node
        total += distance[sink]
        best = min(best, total)


def release_cost(observations):
    physical = Counter((c, v) for _, c, v in observations)
    groups = defaultdict(set)
    for slot, letter, glyph in observations:
        groups[slot].add((letter, glyph))
    assert all(len({c for c, _ in entries}) == 1 for entries in groups.values())
    source_slots = Counter(next(iter(pairs)) for pairs in groups.values() if len(pairs) == 1)
    costs = []
    for total, data in ((len(observations), physical), (len(groups), source_slots)):
        retained = retained_assignment(data)
        assert retained == retained_flow(data)
        costs.append(total - retained)
    return tuple(costs)


def brute_release(observations):
    """Enumerate all retained subsets in either unit for tiny toy packets."""
    physical = [[(c, v)] for _, c, v in observations]
    source_slots = [[(c, v) for slot, c, v in observations if slot == label]
                    for label in sorted({s for s, _, _ in observations})]
    results = []
    for cells in (physical, source_slots):
        for cost in range(len(cells) + 1):
            if any(not conflicting_pairs(tuple(pair for block in kept for pair in block))
                   for kept in combinations(cells, len(cells) - cost)):
                results.append(cost)
                break
    return tuple(results)


def prefix_observations(prefix, glyphs):
    assert len(prefix) == len(glyphs)
    return tuple((("prefix", i), c, v) for i, (c, v) in enumerate(zip(prefix, glyphs)))


def clause_observations(slot, template, bodies):
    start = slot.fork - len(template.prefix)
    result = []
    for arm, panel in enumerate((slot.a_panel, slot.b_panel)):
        body = bodies[panel]
        result.extend(prefix_observations(template.prefix, body[start:slot.fork]))
        suffix = template.arms[arm]
        glyphs = body[slot.fork:slot.fork + len(suffix)]
        assert len(glyphs) == len(suffix)
        result.extend(((arm, i), c, v) for i, (c, v) in enumerate(zip(suffix, glyphs)))
    return tuple(result)


def distinct_panels(a, b):
    return len({a.a_panel, a.b_panel, b.a_panel, b.b_panel}) == 4


def cost_menu(bodies, variants, slots, joints):
    by_name = {v.spacing: v for v in variants}
    assert all(sum(c in v.prefix for c in suffix) >= 4 for v in variants for suffix in v.arms)
    data = {slot: clause_observations(slot, by_name[slot.spacing], bodies) for slot in slots}
    pair_costs = [release_cost(data[slot]) for slot in slots]
    joint_costs = [release_cost(data[a] + data[b]) for a, b in joints]
    return pair_costs, joint_costs


def check_practice(variants):
    rng = random.Random(202612042249)
    for _ in range(256):
        alphabet = [rng.choice("ABCD") for _ in range(6)]
        picks = [rng.randrange(len(alphabet)) for _ in range(rng.randrange(1, 10))]
        observations = [(s, alphabet[s], rng.randrange(5)) for s in picks]
        assert release_cost(observations) == brute_release(observations)

    control_costs = defaultdict(list)
    by_name = {v.spacing: v for v in variants}
    for group in practice_cases(variants):
        _, truth, _ = group[0]
        _, _, witness = scan(truth, variants)
        assert len(witness) == 2
        for tag, bodies, _ in group:
            observation = tuple(cell for slot in witness for cell in clause_observations(slot, by_name[slot.spacing], bodies))
            cost = release_cost(observation)
            if tag in ("split", "one_fault"):
                assert cost == ((0, 0) if tag == "split" else (1, 1))
            else:
                assert min(cost) >= 1
            control_costs[tag].append(cost)
    return control_costs


def main():
    start_time = perf_counter()
    variants, _ = source_templates()
    practice = check_practice(variants)
    records = csv_corpus()
    physical = physical_corpus(records)
    bodies = tuple(tuple(int(row["value"]) for row in panel[1:]) for panel in records)
    independent = tuple(tuple(cell["value"] for cell in panel[1:]) for panel in physical)
    _, checked, _ = scan(bodies, variants)
    slots = sorted(checked)
    joints = [(a, b) for a, b in combinations(slots, 2) if a.spacing == b.spacing and distinct_panels(a, b)]
    by_name = {v.spacing: v for v in variants}

    prefix_results = []
    seen = set()
    for slot in slots:
        prefix = by_name[slot.spacing].prefix
        slice_start = slot.fork - len(prefix)
        section = bodies[slot.a_panel][slice_start:slot.fork]
        assert section == independent[slot.a_panel][slice_start:slot.fork]
        group = (slot.spacing, slot.fork, section)
        if group not in seen:
            seen.add(group)
            prefix_results.append({"spacing": slot.spacing, "fork": slot.fork,
                                   "cost": release_cost(prefix_observations(prefix, section))[0]})

    pair_costs, joint_costs = cost_menu(bodies, variants, slots, joints)
    assert (pair_costs, joint_costs) == cost_menu(independent, variants, slots, joints)
    primary = json.loads(OUT.read_text(encoding="utf-8"))
    null_mins = []
    for row in primary["joint_null"]["draws"]:
        shuffled = templates(tuple(variants[0].prefix + suffix for suffix in row["suffixes"]))
        _, costs = cost_menu(independent, shuffled, slots, joints)
        null_mins.append(tuple(map(min, zip(*costs))))
    mins = tuple(map(min, zip(*joint_costs)))
    tails = [1 + sum(value <= observed for value in column) for observed, column in zip(mins, zip(*null_mins))]

    receipt = {"unit_order": ["physical_cells", "template_slots"], "toy_checks": 256, "practice": practice,
               "prefixes": prefix_results,
               "pairs": [{**display_slot(slot), "cost": cost} for slot, cost in zip(slots, pair_costs)],
               "joints": [{"assignments": [display_slot(a), display_slot(b)], "cost": cost}
                          for (a, b), cost in zip(joints, joint_costs)],
               "joint_best": mins, "joint_null_costs": null_mins, "inclusive_tail": [tails, 400],
               "runtime_seconds": perf_counter() - start_time}
    OUT.with_name("repair.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"prefixes": prefix_results, "pairs": len(slots), "joints": len(joints), "joint_best": mins,
                      "tails": tails, "seconds": receipt["runtime_seconds"]}))


if __name__ == "__main__":
    main()
