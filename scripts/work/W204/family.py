"""Per-letter permutation compatibility, without choosing common coordinates."""

from collections import Counter
from functools import lru_cache
from itertools import combinations


GROUPS = ("C", "D", "index_two", "AGL", "A", "S")


@lru_cache(maxsize=None)
def affine_types(degree):
    identity = (1,) * degree
    translation = (degree,)

    def multiplier_types(order):
        return tuple(
            (1,) + (d,) * ((degree - 1) // d)
            for d in range(2, order + 1)
            if order % d == 0
        )

    return {
        "C": (identity, translation),
        "D": (identity, translation) + multiplier_types(2),
        "index_two": (identity, translation) + multiplier_types((degree - 1) // 2),
        "AGL": (identity, translation) + multiplier_types(degree - 1),
    }


def components(forward):
    """Return closed cycles and nontrivial open paths of a partial injection."""
    paths = []
    cycles = []
    seen = set()
    for start in sorted(forward.keys() - set(forward.values())):
        path = [start]
        while path[-1] in forward:
            path.append(forward[path[-1]])
        paths.append(path)
        seen.update(path)
    for start in sorted(forward):
        if start in seen:
            continue
        cycle = [start]
        while forward[cycle[-1]] != start:
            cycle.append(forward[cycle[-1]])
        cycles.append(cycle)
        seen.update(cycle)
    return cycles, paths


@lru_cache(maxsize=None)
def fits_cycle_type(cycle_lengths, path_sizes, cycle_type):
    unused = Counter(cycle_type)
    for size in cycle_lengths:
        if unused[size] == 0:
            return False
        unused[size] -= 1

    @lru_cache(maxsize=None)
    def pack(index, capacities):
        if index == len(path_sizes):
            return True
        size = path_sizes[index]
        for capacity in set(capacities):
            if capacity < size:
                continue
            rest = list(capacities)
            rest.remove(capacity)
            if capacity > size:
                rest.append(capacity - size)
            if pack(index + 1, tuple(sorted(rest))):
                return True
        return False

    return pack(0, tuple(sorted(size for size in unused.elements() if size >= 2)))


def injection_analysis(degree, forward):
    cycles, paths = components(forward)
    lengths = tuple(sorted(map(len, cycles)))
    path_sizes = tuple(sorted(map(len, paths), reverse=True))
    types = {
        group: [shape for shape in shapes if fits_cycle_type(lengths, path_sizes, shape)]
        for group, shapes in affine_types(degree).items()
    }
    free = degree - len(forward)
    forced_even = None
    if free < 2:
        completion = forward.copy()
        if free == 1:
            states = set(range(degree))
            (left,) = states - completion.keys()
            (right,) = states - set(completion.values())
            completion[left] = right
        full_cycles, _ = components(completion)
        forced_even = (degree - len(full_cycles)) % 2 == 0

    decisions = {group: bool(shapes) for group, shapes in types.items()}
    decisions.update(A=forced_even is not False, S=True)
    return {
        "cycles": cycles,
        "paths": paths,
        "free_images": free,
        "forced_completion_even": forced_even,
        "compatible_cycle_types": types,
        "groups": decisions,
    }


def analyze(degree, edges):
    for source, target in edges:
        if not (0 <= source < degree and 0 <= target < degree):
            raise ValueError(f"edge outside degree {degree}: {source, target}")
    conflicts = {"same_input": [], "same_output": []}
    for (i, (x, y)), (j, (u, v)) in combinations(enumerate(edges), 2):
        if x == u and y != v:
            conflicts["same_input"].append([i, j])
        if y == v and x != u:
            conflicts["same_output"].append([i, j])
    if any(conflicts.values()):
        return {"conflicts": conflicts, "groups": dict.fromkeys(GROUPS, False)}
    return {"conflicts": conflicts, **injection_analysis(degree, dict(edges))}
