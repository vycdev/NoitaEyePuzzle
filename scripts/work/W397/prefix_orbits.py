"""Finite offset orbits and independent product-pair graph for common openings."""

from collections import Counter, defaultdict

from common import OUT, model, replay


def orbit(radius, a, initial):
    permitted = {i % model.RADIX: i for i in range(-radius, radius + 1)}
    states = []
    position = initial % model.RADIX
    while position in permitted and position not in states:
        states.append(position)
        position = (-a * position) % model.RADIX
    if position not in permitted:
        return len(states), [permitted[value] for value in states]
    start = states.index(position)
    cycle = states[start:]
    witness = states[:start] + [cycle[i % len(cycle)] for i in range(24 - start)]
    return None, [permitted[value] for value in witness]


def graph_depth(palette, a):
    states = [(left, right) for left in range(palette) for right in range(palette) if left != right]
    # The edge test uses two independent adjacent source sums.
    outgoing = defaultdict(set)
    by_value = defaultdict(list)
    for left, right in states:
        by_value[(left - right) % model.RADIX].append((left, right))
    for x, y in states:
        for (u, v) in states:
            if (u + a * x) % model.RADIX == (v + a * y) % model.RADIX:
                outgoing[x, y].add((u, v))
    active = set(states)
    checked = {}
    depth = 1
    while active:
        longer = {pair for pair in active if outgoing[pair].intersection(active)}
        for left, right in active - longer:
            residue = (left - right) % model.RADIX
            assert checked.get(residue, depth) == depth
            checked[residue] = depth
        if longer == active:
            for left, right in longer:
                checked[(left - right) % model.RADIX] = None
            break
        active = longer
        depth += 1
    assert set(checked) == set(by_value)
    return checked


def main():
    menu = []
    charts = replay.charts_for(model.RADIX)
    for language, size in model.PALETTES.items():
        for a in model.A_VALUES:
            graph = graph_depth(size, a)
            tally, examples = Counter(), []
            for initial in range(1, size):
                bound, diffs = orbit(size - 1, a, initial)
                assert graph[initial] == graph[-initial % model.RADIX] == bound
                left, right = [max(0, d) for d in diffs], [max(0, -d) for d in diffs]
                for base in ((0, a, 1), (81, a, 2)):
                    assert replay.emit(left, (*base, left[0]), charts=charts) == replay.emit(
                        right, (*base, right[0]), charts=charts)
                tally["cyclic" if bound is None else str(bound)] += 1
                examples.append([initial, bound])
            menu.append({"language": language, "a": a, "positive_initial_differences": size - 1,
                         "length_counts": tally, "cases": examples})
    model.write(OUT / "opening_orbits.json", {"utc": model.utc(), "rows": menu})


if __name__ == "__main__":
    main()
