"""Describe the unconditional repeat filter and the 12-cell retention constraint."""

import base64
import json
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations
from time import perf_counter

import relaxed
import replay
from exact_packet import convolve, longest_histogram, moving_obstruction
from exact_support import count_suffix, denominator
from screen import OUT, PANELS, LENGTHS, signature, write_json


def unrestricted(eyes, menus, plans):
    previous_receipt = json.loads((OUT / "eyes.json").read_text(encoding="utf-8"))
    panel_reports, probabilities, expected = {}, [], Fraction(0)
    for name, body, menu, spans in zip(PANELS, eyes, menus, plans):
        start = spans[-1][0]
        block = body[start:]
        previous = body[start - 1]
        count = denominator(block, previous)
        moved = {i for a, b in spans for i in range(a, b)}
        widths = {}
        for width in menu:
            if any(cell in moved for cell in range(width)):
                assert moving_obstruction(body[:width], moved, block)["obstructed"]
                widths[width] = 0
            else:
                widths[width] = count_suffix(block, previous, body[:width])
            expected += Fraction(widths[width], count)
        atoms, parents = longest_histogram(body, widths, count)
        mass = {width: Fraction(permutations, count) for width, permutations in atoms.items()}
        probabilities.append(mass)
        panel_reports[name] = dict(any_width_probability=float(1 - mass.get(0, 0)),
                                  marginal_counts=widths, legal_count=count, parents=parents)
    distribution = convolve(probabilities)

    def count_matches(pack):
        return sum(signature(body[:w]) == signature(body[-w:]) for body, menu in zip(pack, menus) for w in menu)

    observed = count_matches(eyes)
    assert observed == 0
    draws = [relaxed.decode_surrogate(eyes, plans, base64.b64decode(row["moves"], validate=True))
             for row in previous_receipt["nulls"]]
    sample = Counter(count_matches(draw) for draw in draws)
    return dict(observed_raw_borders=observed, expected_number=float(expected), zero_probability=float(distribution[0, 0]),
                null_bank_raw_border_histogram=sorted(sample.items()), panels=panel_reports)


def aligned_links(eyes, plans):
    rows = Counter()
    panels = {name: Counter() for name in PANELS}
    for legs in relaxed.menu_for(LENGTHS, plans):
        for name, body, windows in zip(PANELS, eyes, legs):
            for _, h, t in windows:
                left, right = body[h], body[t]
                by_pair = Counter(zip(left, right))
                repeated = [edge for edge, count in by_pair.items() if count >= 2]
                graph = defaultdict(set)
                equal_pairs = replay.equality_set(left) & replay.equality_set(right)
                for a, b in equal_pairs:
                    graph[a].add(b)
                    graph[b].add(a)
                second_route = Counter({(left[i], right[i]): 1 + len(group) for i, group in graph.items()})
                assert {edge: by_pair[edge] for edge in repeated} == second_route
                largest = 0
                rich = False
                for k in range(1, len(repeated) + 1):
                    for edges in combinations(repeated, k):
                        if len({a for a, _ in edges}) == k == len({b for _, b in edges}):
                            largest = k
                            rich |= k >= 2 and sum(by_pair[edge] - 1 for edge in edges) >= 3
                rows["eligible_settings"] += 1
                rows["repeat_rich_before_retention"] += rich
                panels[name][largest] += 1
    return dict(**rows, by_panel={name: sorted(counts.items()) for name, counts in panels.items()})


def main():
    start = perf_counter()
    eyes, _ = replay.physical()
    _, _, menus, plans = replay.atlas_geometry()
    result = dict(unrestricted=unrestricted(eyes, menus, plans), aligned_links=aligned_links(eyes, plans),
                  seconds=perf_counter() - start)
    write_json(OUT / "diagnostics.json", result)
    print({**{k: v for k, v in result["unrestricted"].items() if k != "panels"},
           **result["aligned_links"], "seconds": result["seconds"]})


if __name__ == "__main__":
    main()
