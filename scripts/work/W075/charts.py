"""Exact three-chart feasibility by equality closure and component coloring."""

from collections import Counter
from itertools import product
from time import process_time


def components(size, representatives):
    groups = {}
    for vertex, root in enumerate(representatives):
        groups.setdefault(root, []).append(divmod(vertex, size))
    return list(groups.values())


def color_three(size, representatives):
    groups = components(size, representatives)
    if sum(len(group) >= 2 for group in groups) > size:
        return None

    charts = [[-1] * size for _ in range(3)]
    anchored = [group for group in groups if group[0][0] == 0]
    for group in anchored:
        color = group[0][1]
        for chart, label in group:
            charts[chart][label] = color

    used = set(charts[1] + charts[2])
    colors = iter(color for color in range(size) if color not in used)
    for group in groups:
        if group[0][0] != 0 and len(group) == 2:
            color = next(colors)
            for chart, label in group:
                charts[chart][label] = color

    for chart in charts:
        unused = iter(sorted(set(range(size)) - set(chart)))
        for label, color in enumerate(chart):
            if color == -1:
                chart[label] = next(unused)
    return charts


def add_equalities(size, representatives, arrows, pair):
    """Copy the partition for a branch, or reject a same-chart collision."""
    chart_from, chart_to = pair
    updated = list(representatives)
    masks = [0] * len(updated)
    for vertex, root in enumerate(updated):
        masks[root] |= 1 << (vertex // size)
    for source, target in arrows:
        root_from = updated[size * chart_from + source]
        root_to = updated[size * chart_to + target]
        if root_from == root_to:
            continue
        if masks[root_from] & masks[root_to]:
            return None
        masks[root_from] |= masks[root_to]
        updated = [root_from if root == root_to else root for root in updated]
    return updated


def solve_three(size, maps, cpu_limit):
    start = process_time()
    counts = Counter()
    nonidentity = [any(x != y for x, y in arrows) for arrows in maps]
    first = next((index for index, flag in enumerate(nonidentity) if flag), None)
    all_pairs = tuple(product(range(3), repeat=2))
    choices = [tuple(pair for pair in all_pairs if not flag or pair[0] != pair[1])
               for flag in nonidentity]
    if first is not None:
        choices[first] = ((0, 1),)
    opening = list(range(3 * size))

    def search(representatives, pending, selected):
        counts["nodes"] += 1
        if process_time() - start >= cpu_limit:
            raise TimeoutError
        if not pending:
            counts["coloring_leaves"] += 1
            charts = color_three(size, representatives)
            if charts is None:
                counts["uncolorable_leaves"] += 1
                return None
            return {"charts": charts, "pairs": [selected[i] for i in range(len(maps))]}

        best_index, best_candidates = None, None
        for index in pending:
            candidates = []
            for pair in choices[index]:
                counts["pair_probes"] += 1
                updated = add_equalities(size, representatives, maps[index], pair)
                if updated is not None:
                    candidates.append((pair, updated))
            if not candidates:
                counts["dead_nodes"] += 1
                return None
            if best_candidates is None or len(candidates) < len(best_candidates):
                best_index, best_candidates = index, candidates

        rest = tuple(index for index in pending if index != best_index)
        for pair, updated in best_candidates:
            answer = search(updated, rest, {**selected, best_index: pair})
            if answer is not None:
                return answer
        return None

    try:
        witness = search(opening, tuple(range(len(maps))), {})
        status = "SAT" if witness is not None else "UNSAT"
    except TimeoutError:
        status, witness = "UNKNOWN", None
    return {"status": status, "witness": witness, "counts": dict(counts),
            "first_nonidentity_map": first, "cpu_s": process_time() - start}
