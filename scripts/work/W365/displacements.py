"""Necessary orbit constraints for the two fixed, unequal displacement maps."""

import json
import random
from collections import Counter, defaultdict
from itertools import permutations
from time import perf_counter

from replay import equality_matrix, physical_input
from screen import OUT, PANELS, dump, read_eyes

HISTORICAL = (
    ("E1", 32, 60, 26),
    ("W1", 31, 61, 26),
    ("W1", 32, 62, 33),
)


def connected_offsets(arrows):
    graph = defaultdict(list)
    for x, y, lag in arrows:
        graph[x].append((y, lag))
        graph[y].append((x, -lag))
    remaining = set(graph)
    output = []
    while remaining:
        seed = min(remaining)
        offset = {seed: 0}
        queue = [seed]
        for x in queue:
            for y, lag in graph[x]:
                if y not in offset:
                    offset[y] = offset[x] + lag
                    queue.append(y)
        remaining.difference_update(offset)
        scoped = [(x, y, lag) for x, y, lag in arrows if x in offset]
        output.append((offset, scoped))
    return output


def direct_propagation(labels, arrows, length):
    origin = min(labels)
    residual = {origin: 0}
    while len(residual) < len(labels):
        before = len(residual)
        for x, y, lag in arrows:
            if x in residual and y not in residual:
                residual[y] = (residual[x] + lag) % length
            elif y in residual and x not in residual:
                residual[x] = (residual[y] - lag) % length
        assert before < len(residual)
    if len(set(residual.values())) != len(labels):
        return False
    return all((residual[y] - residual[x]) % length == lag % length for x, y, lag in arrows)


def check(arrows, alphabet_size):
    results = []
    for offsets, scoped in connected_offsets(arrows):
        residuals = [offsets[x] + lag - offsets[y] for x, y, lag in scoped]
        admissible = [
            length for length in range(1, alphabet_size + 1)
            if all(diff % length == 0 for diff in residuals)
            and len({value % length for value in offsets.values()}) == len(offsets)
        ]
        independently = [
            length for length in range(1, alphabet_size + 1)
            if direct_propagation(offsets, scoped, length)
        ]
        assert admissible == independently
        mismatching = next(
            ([x, y, lag, offsets[y] - offsets[x]] for x, y, lag in scoped
             if (offsets[y] - offsets[x] - lag) % alphabet_size),
            None,
        )
        equality = next(
            ([x, y, offsets[x], offsets[y]]
             for x in offsets for y in offsets if x < y and (offsets[x] - offsets[y]) % alphabet_size == 0),
            None,
        )
        results.append({
            "labels": sorted(offsets), "arrows": len(scoped),
            "nonzero_cycle_residuals": sorted({d for d in residuals if d}),
            "admissible_lengths": admissible, "contradictory_clock_edge": mismatching,
            "contradictory_clock_collision": equality,
        })
    return results


def advance(p, x, lag):
    for _ in range(lag):
        x = p[x]
    return x


def orbit_length(p, first):
    x = p[first]
    length = 1
    while x != first:
        x = p[x]
        length += 1
    return length


def tiny_exhaustive():
    result = Counter()
    for i in range(96):
        rng = random.Random(36621000 + i)
        n = 4 + i % 3
        alphabet = tuple(range(n))
        chosen = rng.sample(alphabet, n)
        arrows = set()
        for _ in range(1 + i % (2 * n)):
            x = rng.randrange(n)
            lag = rng.randint(1, n + 3)
            y = advance(chosen, x, lag)
            if i % 2 and rng.randrange(3) == 0:
                y = rng.randrange(n)
            arrows.add((x, y, lag))
        sorted_arrows = sorted(arrows)
        observed = check(sorted_arrows, n)
        for group in observed:
            root = group["labels"][0]
            scoped = [(x, y, lag) for x, y, lag in sorted_arrows if x in group["labels"]]
            exact = {
                orbit_length(p, root) for p in permutations(alphabet)
                if all(advance(p, x, lag) == y for x, y, lag in scoped)
            }
            assert group["admissible_lengths"] == sorted(exact)
            result["components"] += 1
            result["inconsistent_components"] += not exact
        result["graphs"] += 1
    return dict(result)


def spans(bodies, declarations):
    body = dict(zip(PANELS, bodies))
    output = []
    for panel, start, later, width in declarations:
        a, b = body[panel][start:start+width], body[panel][later:later+width]
        assert len(a) == len(b) == width
        assert equality_matrix(a) == equality_matrix(b)
        output.append([(x, y, later-start) for x, y in zip(a, b)])
    return output


def zero_displacement_witness(bodies, declarations, first, last):
    tape = dict(zip(PANELS, bodies))
    graph = defaultdict(list)
    for panel, start, later, width in declarations:
        body = tape[panel]
        for j in range(width):
            p, q = start + j, later + j
            x, y = body[p], body[q]
            graph[x].append((y, q - p, panel, p, q))
            graph[y].append((x, p - q, panel, q, p))

    def paths(label, net, visited, route):
        if label == last:
            if net == 0:
                yield route
            return
        for target, step, panel, source_index, target_index in graph[label]:
            if target not in visited:
                arrow = [label, target, step, panel, source_index, target_index]
                yield from paths(target, net + step, visited | {target}, route + [arrow])

    return min(paths(first, 0, {first}, []), key=len)


def main():
    before = perf_counter()
    fixed = json.loads((OUT / "near_misses.json").read_text())["groups"]
    selected = [
        (group["panel"], group["occupied"][0][0], group["occupied"][1][0],
         group["occupied"][0][1] - group["occupied"][0][0])
        for group in fixed
    ]
    eyes = read_eyes()
    independent, _ = physical_input()
    short = spans(eyes, selected)
    full = spans(eyes, HISTORICAL)
    assert short == spans(independent, selected) and full == spans(independent, HISTORICAL)
    settings = {
        "short_both": short, "historical_26_26": full[:2],
        "historical_26_33": [full[0], full[2]],
    }
    outcomes = {}
    for name, partitions in settings.items():
        edges = sorted(set(sum(partitions, [])))
        groups = check(edges, 83)
        outcomes[name] = {
            "arrows": len(edges), "components": groups,
            "no_length": sum(not x["admissible_lengths"] for x in groups),
            "no_83": sum(83 not in x["admissible_lengths"] for x in groups),
        }
    collision = next(
        group["contradictory_clock_collision"] for group in outcomes["short_both"]["components"]
        if group["contradictory_clock_collision"] is not None
        and group["contradictory_clock_collision"][2] == group["contradictory_clock_collision"][3]
    )
    first, last = collision[:2]
    route = zero_displacement_witness(independent, selected, first, last)
    assert sum(arrow[2] for arrow in route) == 0
    audited = tiny_exhaustive()
    note = {
        "settings": outcomes, "short_zero_displacement_route": route, "synthetic": audited,
        "seconds": perf_counter() - before,
    }
    dump("displacements.json", note)
    for case, values in outcomes.items():
        print(case, len(values["components"]), values["no_length"], values["no_83"])
    print(audited)


if __name__ == "__main__":
    main()
