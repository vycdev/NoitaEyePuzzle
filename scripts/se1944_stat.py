"""The frozen offset-power, commutation, and composition statistics."""

from collections import Counter, defaultdict
import ctypes
from functools import cache
from itertools import combinations, permutations, product
from random import Random
import subprocess

from se1944_practice import counts
from se1944_runtime import N, ROOT, TRIM, WORK, tick

FIT_SOURCE = ROOT / "scripts/se1944_fit.cpp"
FIT_BINARY = WORK / "se1944_fit.dylib"
SQUARE_SPANS = ((6, 59, 7, 61, 17), (6, 56, 8, 57, 33))
F_NAMES = ("F_fix", "F_free")
METRICS = (*F_NAMES, "commutation_defect", "power_agreement", "side_square_agreement")


def build_fit(end):
    subprocess.run(["clang++", "-std=c++20", "-O3", "-Wall", "-Wextra", "-Werror", "-dynamiclib",
                    str(FIT_SOURCE), "-o", str(FIT_BINARY)], cwd=ROOT, check=True,
                   timeout=min(90, end - tick(end)))


@cache
def fitter():
    function = ctypes.CDLL(str(FIT_BINARY)).cycle_fit
    ints = ctypes.POINTER(ctypes.c_int)
    function.argtypes = [ctypes.c_int] * 3 + [ints] * 5
    function.restype = None
    return function


def fit(edges, offsets, n=N, details=False):
    # Canonicalize glyph IDs by first occurrence so tie-breaking is unchanged
    # by a single global relabelling. Unseen glyphs only fill spare positions.
    glyphs = dict.fromkeys(g for a, b, _, _ in edges for g in (a, b))
    glyphs.update(dict.fromkeys(range(n)))
    indexes = {g: i for i, g in enumerate(glyphs)}
    flattened = [x for a, b, w, weight in edges for x in (indexes[a], indexes[b], w, weight)]
    args = (ctypes.c_int * len(flattened))(*flattened)
    shifts = (ctypes.c_int * len(offsets))(*(o % n for o in offsets))
    scores, chart, free_shifts = (ctypes.c_int * 2)(), (ctypes.c_int * (2 * n))(), type(shifts)()
    fitter()(n, len(shifts), len(edges), args, shifts, scores, chart, free_shifts)
    positions = [dict(zip(glyphs, chart[start:start + n], strict=True)) for start in (0, n)]
    fitted_shifts = [list(shifts), list(free_shifts)]
    assert scores[0] <= scores[1]
    for idx, (pos, delta) in enumerate(zip(positions, fitted_shifts, strict=True)):
        assert set(pos.values()) == set(range(n))
        assert scores[idx] == sum(weight for a, b, w, weight in edges
                                  if (pos[b] - pos[a]) % n == delta[w])
    result = dict(zip(F_NAMES, scores, strict=True))
    if details:
        return result, positions, fitted_shifts
    return result


def edge_groups(cipher, windows):
    unique = set()
    weighted = Counter()
    for w, (i, s, j, t, width) in enumerate(windows):
        for k in range(TRIM, width - TRIM):
            pair = (i, s + k, j, t + k)
            if pair in unique:
                continue
            unique.add(pair)
            weighted[cipher[i][s + k], cipher[j][t + k], w] += 1
    offsets = [t - s for _, s, _, t, _ in windows]
    return [(*edge, weight) for edge, weight in weighted.items()], offsets


def partial_map(cipher, window, trim=0):
    i, s, j, t, width = window
    cells = list(zip(cipher[i][s + trim:s + width - trim],
                     cipher[j][t + trim:t + width - trim], strict=True))
    forward = dict(cells)
    reverse = {b: a for a, b in cells}
    return forward if len(forward) == len(reverse) == len(set(cells)) else None


def compose(first, second):
    return {a: second[b] for a, b in first.items() if b in second}


def agree(first, second):
    shared = first.keys() & second.keys()
    return sum(first[a] == second[a] for a in shared), len(shared)


def commutation(maps, detailed=False):
    same = defined = 0
    records = []
    for i, j in combinations(range(len(maps)), 2):
        good, comparisons = agree(compose(maps[i], maps[j]), compose(maps[j], maps[i]))
        same += good
        defined += comparisons
        if detailed:
            records.append([i, j, good, comparisons])
    return [defined - same, defined], records


@cache
def power_geometry(offsets):
    shifted = defaultdict(list)
    oriented = [(w, direction) for w in range(len(offsets)) for direction in (1, -1)]
    for (i, sign_i), (j, sign_j) in product(oriented, repeat=2):
        shifted[(sign_i * offsets[i] + sign_j * offsets[j]) % N].append((i, sign_i, j, sign_j))
    return tuple((k, i, a, j, b) for k, offset in enumerate(offsets)
                 for i, a, j, b in shifted[offset % N] if k not in (i, j))


def powers(maps, offsets, detailed=False):
    inverse = [{b: a for a, b in forward.items()} for forward in maps]
    oriented = {1: maps, -1: inverse}
    same = defined = 0
    records = []
    composed = {}
    geometry = power_geometry(tuple(offsets))
    for k, i, a, j, b in geometry:
        pair = (i, a, j, b)
        if pair not in composed:
            composed[pair] = compose(oriented[a][i], oriented[b][j])
        good, comparisons = agree(composed[pair], maps[k])
        same += good
        defined += comparisons
        if detailed:
            records.append([k, i, a, j, b, good, comparisons])
    return [same, defined], records, len(geometry)


def square(cipher, details=False):
    two, one = [partial_map(cipher, window) for window in SQUARE_SPANS]
    if two is None or one is None:
        return [0, 0], dict(bijection=[x is not None for x in (two, one)])
    composed = compose(one, one)
    shared = sorted(two.keys() & composed.keys())
    return list(agree(two, composed)), (
        dict(bijection=[True, True], comparisons=[[g, two[g], composed[g]] for g in shared])
        if details else dict(bijection=[True, True]))


def measure(cipher, windows, details=False):
    if not all(window[-1] > 2 * TRIM for window in windows):
        raise ValueError("Detected windows must survive the frozen trim")
    edges, offsets = edge_groups(cipher, windows)
    comparisons = sum(edge[-1] for edge in edges)
    fitted = fit(edges, offsets, details=details)
    fitted_counts = fitted[0] if details else fitted
    maps = [partial_map(cipher, window, TRIM) for window in windows]
    assert all(m is not None for m in maps)
    comm, comm_rows = commutation(maps, details)
    power, power_rows, relation_count = powers(maps, offsets, details)
    side, side_rows = square(cipher, details)
    tally = dict(fitted_counts, pairs=comparisons, commutation=comm, power=power,
                 triples=relation_count, side_square=side)
    if details:
        tally.update(window_counts=counts(windows), commutation_rows=comm_rows,
                     power_rows=power_rows, side_square_detail=side_rows)
        return tally, (edges, fitted[1], fitted[2])
    return tally


def ratios(row):
    def fraction(pair):
        return pair[0] / pair[1] if pair[1] else None

    return dict(F_fix=row["F_fix"] / row["pairs"] if row["pairs"] else 0,
                F_free=row["F_free"] / row["pairs"] if row["pairs"] else 0,
                commutation_defect=fraction(row["commutation"]),
                power_agreement=fraction(row["power"]),
                side_square_agreement=fraction(row["side_square"]))


def relabel(cipher, draw_seed):
    rng = Random(draw_seed)
    return [[permutation[g] for g in row] for row in cipher
            for permutation in [rng.sample(range(N), N)]]


def largest_component(fit_details, selected):
    edges, charts, shifts = fit_details
    idx = F_NAMES.index(selected)
    pos, offsets = charts[idx], shifts[idx]
    graph = defaultdict(set)
    used = []
    for a, b, w, weight in edges:
        if a != b and (pos[b] - pos[a]) % N == offsets[w]:
            graph[a].add(b)
            graph[b].add(a)
            used.append((a, b, w, weight))
    seen, components = set(), []
    for start in sorted(graph):
        if start in seen:
            continue
        todo, component = [start], {start}
        for node in todo:
            new = graph[node] - component
            todo.extend(sorted(new))
            component.update(new)
        seen.update(component)
        components.append(component)
    if not components:
        return None
    component = max(components, key=len)
    anchor = pos[min(component)]
    return dict(glyph_count=len(component),
                ordered_glyphs=sorted(((pos[g] - anchor) % N, g) for g in component),
                witnessed_pairs=sum(weight for a, b, _, weight in used
                                     if a in component and b in component))


def exhaustive(edges, offsets, n):
    result = [-1, -1]
    for pos in permutations(range(n)):
        histogram = [Counter() for _ in offsets]
        for a, b, w, weight in edges:
            histogram[w][(pos[b] - pos[a]) % n] += weight
        exact = sum(histogram[w][shift % n] for w, shift in enumerate(offsets))
        free = sum(max(row.values(), default=0) for row in histogram)
        result = [max(a, b) for a, b in zip(result, (exact, free), strict=True)]
    return dict(zip(F_NAMES, result, strict=True))


def toy_tests():
    rng = Random(1944001)
    exhaustive_checks = 0
    for n in range(3, 8):
        for case in range(12):
            offsets = [1, -2, 2]
            order = rng.sample(range(n), n)
            edges = [(a, order[(i + offset) % n], w, rng.randint(1, 4))
                     for w, offset in enumerate(offsets)
                     for i, a in enumerate(order) if rng.randrange(4)]
            actual = [*edges, *((rng.randrange(n), rng.randrange(n), w, 1)
                                for w in range(3) if case % 3 != 0)]
            assert fit(actual, offsets, n) == exhaustive(actual, offsets, n)
            if case % 3 == 0:
                assert fit(actual, offsets, n)["F_fix"] == sum(e[-1] for e in actual)
            exhaustive_checks += 1
    order = rng.sample(range(N), N)
    full_edges = [(a, order[(i + shift) % N], w, 1)
                  for w, shift in enumerate((1, 5, -1)) for i, a in enumerate(order)]
    perfect = len(full_edges)
    assert fit(full_edges, (1, 5, -1)) == dict(F_fix=perfect, F_free=perfect)
    changed = full_edges + [(order[0], order[2], 0, 1)]
    assert fit(changed, (1, 5, -1)) == dict(F_fix=perfect, F_free=perfect)
    assert fit(full_edges, (3, 15, -3)) == dict(F_fix=perfect, F_free=perfect)
    assert fit(full_edges, (1, 2, -1))["F_free"] == perfect
    assert fit([(0, 0, 0, 2), (0, 1, 1, 1)], (0, 0)) == dict(F_fix=2, F_free=3)

    one = dict(zip(order, order[1:] + order[:1], strict=True))
    two = compose(one, one)
    pure_comm, _ = commutation([one, two])
    pure_power, _, _ = powers([one, two], [1, 2])
    assert pure_comm == [0, N] and pure_power[0] == pure_power[1] > 0
    perturbed = dict(two)
    perturbed[order[0]], perturbed[order[1]] = two[order[1]], two[order[0]]
    assert commutation([one, perturbed])[0][0] == 3
    assert powers([one, perturbed], [1, 2])[0][0] < pure_power[0]
    small_cipher = [order[:25], [one[a] for a in order[:25]], [two[a] for a in order[:25]]]
    small_windows = [(0, 0, 1, 0, 25), (0, 0, 2, 0, 25), (1, 0, 2, 0, 25)]
    original = measure(small_cipher + [order[:3]] * 6, small_windows)
    # Repeat using a common renaming on every body.
    shuffled = dict(zip(order, rng.sample(range(N), N), strict=True))
    renamed = [[shuffled[g] for g in row] for row in small_cipher + [order[:3]] * 6]
    assert measure(renamed, small_windows) == original
    return dict(exhaustive_toys=exhaustive_checks, full_size_controls=5,
                commutation_expected_failures=3, global_renaming_invariant=True)
