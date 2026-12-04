"""Directed-bigram-preserving nulls and exact counts of admissible run permutations."""

from collections import Counter, defaultdict
from itertools import product
from math import comb, factorial, prod

from run import CAP, PANELS, ShuffleCap
from run import legal


def bigrams(tape):
    return Counter(zip(tape, tape[1:]))


def draw_euler_run(observed, rng):
    """Choose a uniform labeled Euler trail with a uniform last-exit tree."""
    if len(observed) == 1:
        return list(observed), 0
    start, root = observed[0], observed[-1]
    outgoing = defaultdict(list)
    for edge, (left, right) in enumerate(zip(observed, observed[1:])):
        outgoing[left].append((edge, right))

    tree = {root}
    last_exit = {}
    proposals = 0
    for vertex in sorted(outgoing):
        if vertex in tree:
            continue
        selected = {}
        cursor = vertex
        while cursor not in tree:
            if proposals == CAP:
                raise ShuffleCap(f"Euler last-exit walk exhausted {CAP} proposals")
            selected[cursor] = rng.choice(outgoing[cursor])
            proposals += 1
            cursor = selected[cursor][1]
        # The final successor at each visited vertex traces the loop-erased path.
        cursor = vertex
        while cursor not in tree:
            tree.add(cursor)
            last_exit[cursor] = selected[cursor]
            cursor = last_exit[cursor][1]

    stack = {}
    for vertex, edges in outgoing.items():
        exits = [edge for edge in edges if edge != last_exit.get(vertex)]
        rng.shuffle(exits)
        if vertex != root:
            exits.append(last_exit[vertex])
        stack[vertex] = list(reversed(exits))

    result = [start]
    for _ in range(len(observed) - 1):
        _, next_vertex = stack[result[-1]].pop()
        result.append(next_vertex)
    assert result[-1] == root and not any(stack.values())
    assert bigrams(result) == bigrams(observed)
    return result, proposals


def shuffle_euler(bodies, runs, rng):
    packets = []
    diagnostics = []
    for panel, (body, panel_runs) in enumerate(zip(bodies, runs)):
        shuffled = list(body)
        for start, stop in panel_runs:
            observed = body[start:stop]
            try:
                trial, proposals = draw_euler_run(observed, rng)
            except ShuffleCap as error:
                raise ShuffleCap(f"{PANELS[panel]} [{start},{stop}) {error}") from error
            shuffled[start:stop] = trial
            moved = sum(old != new for old, new in zip(observed, trial))
            diagnostics.append((proposals, moved))
        assert bigrams(shuffled) == bigrams(body)
        packets.append(tuple(shuffled))
    return packets, diagnostics


def endpoint_support(run):
    """Use inclusion-exclusion on bonds between successive copies of each glyph."""
    if len(run) <= 1:
        return 1
    totals = {0: 1}
    for glyph, copies in Counter(run).items():
        anchors = (glyph == run[0]) + (glyph == run[-1])
        new_totals = defaultdict(int)
        for blocks in range(max(1, anchors), copies + 1):
            free_blocks = blocks - anchors
            bonds = copies - blocks
            coefficient = (-1)**bonds * comb(copies - 1, bonds)
            for before, score in totals.items():
                after = before + free_blocks
                new_totals[after] += score * coefficient * comb(after, free_blocks)
        totals = new_totals
    return sum(totals.values())


def determinant(matrix):
    """Exact fraction-free elimination."""
    matrix = [row.copy() for row in matrix]
    size = len(matrix)
    if size == 0:
        return 1
    denominator = sign = 1
    for index in range(size - 1):
        pivot_row = next((i for i in range(index, size) if matrix[i][index]), None)
        if pivot_row is None:
            return 0
        if pivot_row != index:
            matrix[index], matrix[pivot_row] = matrix[pivot_row], matrix[index]
            sign = -sign
        pivot = matrix[index][index]
        for i in range(index + 1, size):
            for j in range(index + 1, size):
                numerator = matrix[i][j] * pivot - matrix[i][index] * matrix[index][j]
                quotient, remainder = divmod(numerator, denominator)
                assert remainder == 0
                matrix[i][j] = quotient
            matrix[i][index] = 0
        denominator = pivot
    return sign * matrix[-1][-1]


def euler_support(run):
    """Count visibly distinct tours with the directed matrix-tree theorem."""
    if len(run) <= 1:
        return 1
    root = run[-1]
    counts = bigrams(run)
    out_degree = Counter(run[:-1])
    other_vertices = sorted(set(run) - {root})
    matrix = [[out_degree[left] * (left == right) - counts[left, right] for right in other_vertices]
              for left in other_vertices]
    trees = determinant(matrix)
    labeled = trees * factorial(out_degree[root])
    labeled *= prod(factorial(out_degree[vertex] - 1) for vertex in other_vertices)
    parallel_multiplicity = prod(factorial(n) for n in counts.values())
    assert labeled > 0 and labeled % parallel_multiplicity == 0
    return labeled // parallel_multiplicity


def finite_checks():
    """Compare both analytic counts with direct enumeration on legal ternary tapes."""
    from random import Random

    rng = Random(202612042433)
    tapes_checked = 0
    unique_signatures = 0
    endpoint_signatures = 0
    sampler_draws = 0
    for width in range(1, 9):
        endpoint = defaultdict(list)
        trails = defaultdict(list)
        for tape in product("012", repeat=width):
            if legal(tape):
                keys = (tape[0], tape[-1], tuple(sorted(Counter(tape).items())))
                endpoint[keys].append(tape)
                edges = tuple(sorted(bigrams(tape).items()))
                trails[keys + (edges,)].append(tape)
                tapes_checked += 1
        for entries in endpoint.values():
            assert endpoint_support(entries[0]) == len(entries)
        for entries in trails.values():
            assert euler_support(entries[0]) == len(entries)
            sample, _ = draw_euler_run(entries[0], rng)
            assert tuple(sample) in entries
            sampler_draws += 1
        unique_signatures += len(trails)
        endpoint_signatures += len(endpoint)
    return {"legal_ternary_tapes": tapes_checked, "endpoint_signatures": endpoint_signatures,
            "euler_signatures": unique_signatures, "finite_sampler_draws": sampler_draws}
