"""Audit actual join crossings and the maximum support across distinct panels."""

from collections import Counter
from itertools import combinations, product
from time import perf_counter

import replay
import screen
from shape_controls import direct_power_check, no_doubles, power, summarize


def geometry_opportunities(catalogue, starts, radius, downstream):
    eligible = {}
    for pid, (legs, _) in catalogue.items():
        length = legs[0][2] - legs[0][1]
        options = []
        for i in range(length):
            per_leg = []
            for panel, start, _ in legs:
                pos = start + i
                floor = 0 if downstream else -radius
                per_leg.append([cut for cut in starts[panel] if floor <= pos - cut <= radius])
            options.extend((i, *pair) for pair in product(*per_leg))
        if options:
            eligible[pid] = options
    return eligible


def geometry_replay(catalogue, starts, radius, downstream):
    shifts = range(0 if downstream else -radius, radius + 1)
    result = {}
    for pid, (legs, _) in catalogue.items():
        steps = [{i - start: native for native in starts[panel]
                  for shift in shifts for i in (native + shift,) if start <= i < end}
                 for panel, start, end in legs]
        if steps[0].keys() & steps[1].keys():
            result[pid] = [(i, steps[0][i], steps[1][i])
                           for i in sorted(steps[0].keys() & steps[1].keys())]
    return result


def maximum_witness(eligible, catalogue, panel_disjoint):
    rows = []
    for pid in eligible:
        legs, repeats = catalogue[pid]
        length = legs[0][2] - legs[0][1]
        if panel_disjoint:
            legs = [(panel, 0, 1) for panel, _, _ in legs]
        rows.append(screen.Passage(pid, legs, length, repeats))
    maximum, _, _ = screen.maximum_sets(rows)
    witness = maximum[0] if rows else []
    if panel_disjoint:
        resources = {pid: {panel for panel, _, _ in catalogue[pid][0]} for pid in eligible}
    else:
        resources = {pid: replay.occupied(catalogue[pid][0]) for pid in eligible}
    for size in range(len(eligible), -1, -1):
        for selected in combinations(eligible, size):
            if all(not resources[a] & resources[b] for a, b in combinations(selected, 2)):
                assert witness == list(selected)
                return witness
    raise AssertionError("The empty set should be feasible")


def coverage(catalogue, starts):
    table = []
    for downstream in [False, True]:
        for radius in range(9):
            eligible = geometry_opportunities(catalogue, starts, radius, downstream)
            assert geometry_replay(catalogue, starts, radius, downstream) == eligible
            by_core = maximum_witness(eligible, catalogue, panel_disjoint=False)
            by_panel = maximum_witness(eligible, catalogue, panel_disjoint=True)
            table.append(dict(radius=radius, downstream=downstream, opportunities=eligible,
                              core_witness=by_core, panel_witness=by_panel))
    return table


def crossing_arcs(word, legs, options):
    previous = {}
    result = []
    options_by_return = {i: (a, b) for i, a, b in options}
    for j, label in enumerate(word):
        i = previous.get(label)
        if i is not None and j in options_by_return:
            seams = options_by_return[j]
            if all(lo + i < cut for (_, lo, _), cut in zip(legs, seams)):
                result.append((i, j, *seams))
        previous[label] = j
    return result


def alternate_crossings(word, shift, legs, starts):
    cuts = [{pos - lo: seam for seam in starts[panel]
             for pos in range(seam, seam + 3) if lo <= pos < hi}
            for panel, lo, hi in legs]
    result = []
    n = len(word)
    for j in range(1, n):
        for backward in range(1, j + 1):
            if word[(j - shift) % n] != word[(j - backward - shift) % n]:
                continue
            if backward == 1:
                return None
            i = j - backward
            if all(j in mapping and lo + i < mapping[j]
                   for (_, lo, _), mapping in zip(legs, cuts)):
                result.append((i, j, cuts[0][j], cuts[1][j]))
            break
    return result


def arc_menus(catalogue, starts, eye):
    opportunities = geometry_opportunities(catalogue, starts, 2, downstream=True)
    menus, arcs = {}, {}
    for pid, (legs, _) in catalogue.items():
        word = eye["passages"][pid]["partition"]
        phases = []
        for shift in range(len(word)):
            shifted = word[-shift:] + word[:-shift]
            native = (crossing_arcs(shifted, legs, opportunities.get(pid, []))
                      if no_doubles(shifted) else None)
            assert native == alternate_crossings(word, shift, legs, starts)
            phases.append(native)
        arcs[pid] = phases[0]
        menus[pid] = [len(items) if items is not None else None for items in phases]
    return arcs, menus


def run():
    began = perf_counter()
    geometry = screen.load("geometry.json")
    starts = {panel: row["starts"] for panel, row in geometry["geometry"].items()}
    catalogue = replay.printed_atlas()
    limits = coverage(catalogue, starts)

    eye = screen.load("eye.json")
    arcs, menus = arc_menus(catalogue, starts, eye)
    sets = []
    replayed = 0
    for group in geometry["max_sets"]:
        vectors = [[value for value in menus[pid] if value is not None] for pid in group]
        factors = [Counter(vector) for vector in vectors]
        result = summarize(factors, [len(arcs[pid]) for pid in group])
        literal, visited = replay.cartesian_histogram(vectors)
        assert literal == result["spectrum"]
        replayed += visited
        power_table = power(factors)
        assert direct_power_check(vectors, power_table) == visited
        calling_mass = sum(count for h, n, count in power_table["by_hits_and_cores"]
                           if n >= 3 and 100 * sum(literal[h:]) <= sum(literal))
        original_joint = sum(eye["passages"][pid]["counts"]["joint"] for pid in group)
        assert sum(result["observed"]) <= original_joint
        sets.append(dict(group=group, original_joint=original_joint, calling_mass=calling_mass,
                         **result))
    screen.dump("directed.json", dict(
        geometry=limits, observed_arcs=arcs, offsets=menus, sets=sets,
        cartesian_tuples=replayed,
    ), began)
    print("Directed primary:", sum(sets[0]["observed"]), "hits, p =", sets[0]["p"],
          "calling tuples:", sets[0]["calling_mass"])


if __name__ == "__main__":
    run()
