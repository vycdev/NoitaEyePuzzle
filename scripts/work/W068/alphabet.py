"""Exact alphabet capacity bounds for a free center and forced boundaries."""

from collections import Counter
import json
import time

from closure import analyze
from replay import absolute_clusters
from screen import SCHEDULE, read_input, save, utc


def capacity_bounds(n, largest, k, free):
    capacity = k ** free
    if capacity < largest:
        return False
    if capacity >= n:
        return True
    outside = n - capacity
    distinguishing_colors = 2 if outside == 2 else outside + 1
    if k >= distinguishing_colors and n - largest <= capacity:
        return True
    return None


def partitions(size, max_colors):
    """All set partitions, with component IDs in first-occurrence order."""
    labels = [0] * size

    def fill(at, used):
        if at == size:
            yield labels, used
            return
        for label in range(min(used + 1, max_colors)):
            labels[at] = label
            yield from fill(at + 1, max(used, label + 1))

    yield from fill(1, 1)


def exact_binary_minimum(boundaries, component_count, lower_bound):
    best = len(boundaries)
    if best == lower_bound:
        return best
    # Color zero for the last class removes global color complement symmetry.
    for mask in range(1, 1 << (component_count - 1)):
        words = [sum(((mask >> component) & 1) << index for index, component in enumerate(word))
                 for word in boundaries]
        if len(set(words)) == len(words):
            return 1
        if len(set(words)) > 1:
            best = len(words) - 1
            if best == lower_bound:
                break
    return best


def finite_controls():
    report = {}
    for n in (2, 3):
        counts = Counter()
        for vector, components in partitions(4 * n, 4 * n):
            boundaries = [tuple(vector[index:index + 4]) for index in range(0, len(vector), 4)]
            biggest = max(Counter(boundaries).values())
            exact = exact_binary_minimum(boundaries, components, biggest)
            for free in (0, 1):
                bound = capacity_bounds(n, biggest, 2, free)
                if bound is not None:
                    assert bound == (exact <= 2 ** free)
                counts["undecided"] += bound is None
            counts["partitions"] += 1
        report[n] = dict(counts)

    cliffs = []
    for n, g in [(31, 30), (31, 31)] + [(83, g) for g in range(77, 84)]:
        signatures = [(0, 0, 0, 0)] * g
        signatures += [(1, 2, 3, 0)] * (n - g)
        candidates = ((30, 1),) if n == 31 else ((g - 1, 1), (g, 1), (9, 2), (3, 4))
        for k, free in candidates:
            coloring_minimum = min(
                max(Counter(tuple(color[x] for x in word) for word in signatures).values())
                for color, _ in partitions(4, min(4, k))
            )
            actual = coloring_minimum <= k ** free
            assert capacity_bounds(n, g, k, free) == actual
            cliffs.append([n, g, k, free, actual])
    return {"exhaustive_binary_boundaries": report, "full_inventory_cliffs": cliffs}


def boundary_signatures(membership, width):
    return [tuple(membership[start + offset] for offset in (0, 1, width - 2, width - 1))
            for start in range(0, len(membership), width)]


def canonical_pattern(words):
    name = {}
    return tuple(tuple(name.setdefault(component, len(name)) for component in word) for word in words)


def minimum(width, n, largest):
    for k in range(1, n + 1):
        status = capacity_bounds(n, largest, k, width - 4)
        assert status is not None, (width, n, largest, k)
        if status:
            return k
    raise AssertionError("the all-distinct alphabet should suffice")


def main():
    start = utc()
    clock = time.perf_counter()
    controls = finite_controls()
    print(json.dumps(controls, sort_keys=True), flush=True)
    control_seconds = time.perf_counter() - clock
    bodies, physical = read_input()
    labels = tuple(range(83))
    table = {width: Counter() for width in range(5, 12)}
    direct_g = Counter()
    certificates = []
    for mask in range(256):
        phases = tuple((mask >> index) & 1 for index in range(len(bodies)))
        boundary4 = analyze(bodies, labels, 4, SCHEDULE, phases).component_vector()
        signatures = boundary_signatures(boundary4, 4)
        g = max(Counter(signatures).values())
        minima = []
        for width in range(5, 12):
            k = minimum(width, len(labels), g)
            table[width][k] += 1
            minima.append(k)
        for width in (5, 6, 8):
            independent = absolute_clusters(physical, labels, width, SCHEDULE, phases)
            projected = boundary_signatures(independent, width)
            assert canonical_pattern(projected) == canonical_pattern(signatures), (width, phases)
            independently_biggest = max(Counter(projected).values())
            assert independently_biggest == g
            # Verify the only nontrivial gap across tested widths via integer powers.
            k = minima[width - 5]
            assert (k - 1) ** (width - 4) < independently_biggest <= k ** (width - 4)
            if width == 5:
                direct_g[independently_biggest] += 1
        certificates.append({"phase_mask": mask, "largest_boundary": g, "min_k_w5_through_w11": minima})
    result = {"start_utc": start, "end_utc": utc(), "control_seconds": control_seconds,
              "wall_seconds": time.perf_counter() - clock, "controls": controls,
              "minimum_alphabet_distribution_by_width": table, "independent_projected_partitions": 768,
              "width5_independent_boundary_histogram": direct_g, "phase_rows": certificates}
    save("alphabet.json", result)
    print(json.dumps(table, sort_keys=True))


if __name__ == "__main__":
    main()
