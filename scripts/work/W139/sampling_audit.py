#!/usr/bin/env python3
"""Replay printed mask populations with literal-set forward counting."""

from itertools import combinations, product
from math import prod

from experiment import CAPACITY, RESULTS, SCRATCH, read_json, timed_phase, write_json
from reset_experiment import EDITION_LIMIT, extension, prefix_count, restricted_graph
from short_runs import max_run
from spacing import routes_for_mask
from bank_pair import label_universe, raw_bank_and_j
from offbank import obstruction


def literal_forward(glyphs, count, limit, prefix, no_adjacent, route):
    width = len(glyphs)
    terminal = width + 1
    universe = label_universe(glyphs, CAPACITY)
    # This route uses W117's literal run obstructions and available-card
    # sets directly, without the bitset DAG or packed suffix coefficients.
    edges = [dict() for _ in range(terminal + 1)]
    for left in range(terminal):
        for end in range(left + 1, min(terminal, left + limit + 1) + 1):
            if no_adjacent and left > 0 and end == left + 1 and end < terminal:
                continue
            if left == 0 and prefix and end != prefix[0] + 1:
                continue
            if prefix and left == prefix[0] + 1 and end != prefix[1] + 1:
                continue
            if obstruction(glyphs, left, end - 1, CAPACITY, "B") is None:
                a, j = raw_bank_and_j(glyphs, left, end, CAPACITY, "A", "B", universe)
                b, other_j = raw_bank_and_j(glyphs, left, end, CAPACITY, "B", "B", universe)
                assert j == other_j
                edges[left][end] = (a, b, j)

    arrivals = [{} for _ in range(terminal + 1)]
    for end in edges[0]:
        charge = int(end != terminal)
        if charge <= count:
            vector = [0] * (count + 1)
            vector[charge] = 1
            arrivals[end][0] = vector
    for middle in range(1, terminal):
        for previous, ways in arrivals[middle].items():
            a, b, _ = edges[previous][middle]
            nonzero = [(used, number) for used, number in enumerate(ways) if number]
            for end, (_, _, j_labels) in edges[middle].items():
                if ((route & 1 and a.isdisjoint(j_labels))
                        or (route & 2 and b.isdisjoint(j_labels))):
                    continue
                charge = int(end != terminal)
                if nonzero[0][0] + charge > count:
                    continue
                row = arrivals[end].setdefault(middle, [0] * (count + 1))
                for used, number in nonzero:
                    if used + charge <= count:
                        row[used + charge] += number
    return sum(row[count] for row in arrivals[terminal].values())


def tiny():
    partitions = prefixes = 0
    for width in range(2, 6):
        for glyphs in product(range(3), repeat=width):
            for limit, adjacent in product((1, 2), (False, True)):
                dag = restricted_graph(glyphs, limit, adjacent)
                menus = [dag.menu(route) for route in (1, 2, 3)]
                for count in range(2, width + 1):
                    grouped = {}
                    for mask in combinations(range(width), count):
                        partitions += 1
                        if max_run(mask, width) > limit or (
                            adjacent and any(y == x + 1 for x, y in zip(mask, mask[1:]))
                        ):
                            continue
                        route = routes_for_mask([glyphs], [mask], CAPACITY)
                        slots = grouped.setdefault(mask[:2], [[], [], []])
                        for membership in (1, 2, 3):
                            if route & membership == membership:
                                slots[membership - 1].append(mask)
                    for prefix in combinations(range(width), 2):
                        expected = grouped.get(prefix, [[], [], []])
                        for i, menu in enumerate(menus):
                            size, state = prefix_count(menu, count, prefix)
                            assert size == len(expected[i])
                            assert [extension(menu, state, prefix, rank) for rank in range(size)] == expected[i]
                            prefixes += 1
    return dict(tiny_partitions=partitions, tiny_prefix_route_checks=prefixes)


def main():
    audit = tiny()
    main_answers = read_json(SCRATCH / "answers.json")
    original = read_json(SCRATCH / "packets.json")
    known = [
        ("main", main_answers, False),
        ("reset", read_json(SCRATCH / "reset_answers.json"), False),
        ("stationary", read_json(SCRATCH / "stationary_answers.json"), True),
    ]
    rows = []
    for i, (packet, main_answer) in enumerate(zip(original, main_answers)):
        if packet["id"][2:4] != "01":
            continue
        for arm, answers, adjacent in known:
            expected = answers[i]["availability"]
            route_totals = []
            for route in (1, 2, 3):
                counts = []
                for glyphs, truth in zip(packet["bodies"], main_answer["mask"]):
                    if arm == "main":
                        prefix, limit = (), len(glyphs)
                    else:
                        prefix, limit = truth[:2], EDITION_LIMIT[packet["id"][:2]]
                    counts.append(literal_forward(glyphs, len(truth), limit, prefix, adjacent, route))
                route_totals.append(prod(counts))
            assert list(map(str, route_totals)) == expected[
                "route_populations" if arm == "main" else "route_sizes"
            ]
            rows.append(dict(packet=packet["id"], menu=arm, route_counts=list(map(str, route_totals))))
        print("Independently recounted", packet["id"], flush=True)
    write_json(RESULTS / "sampling_audit.json", dict(tiny=audit, packets=rows))
    print(audit, flush=True)


if __name__ == "__main__":
    with timed_phase("sampling_audit"):
        main()
