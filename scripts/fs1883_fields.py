"""Exact minimum number of nonzero field length differences."""

from collections import defaultdict, deque
from itertools import combinations

from ortools.sat.python import cp_model


def rigid_components(windows, size):
    """A window is a rigid run. Physical overlaps force its shared-axis offset."""
    by_message = [[] for _ in range(size)]
    for index, (i, s, j, t, n) in enumerate(windows):
        by_message[i].append((s, s + n, index))
        by_message[j].append((t, t + n, index))
    graph = [[] for _ in windows]
    for parts in by_message:
        parts.sort()
        for (s, end, a), (t, _, b) in combinations(parts, 2):
            if t < end:
                graph[a].append((b, t - s))
                graph[b].append((a, s - t))
    offsets = {}
    for index in range(len(windows)):
        if index in offsets:
            continue
        offsets[index] = (index, 0)
        queue = deque([index])
        visited = {index}
        while queue:
            u = queue.popleft()
            _, offset = offsets[u]
            for v, distance in graph[u]:
                expected = (index, offset + distance)
                if offsets.setdefault(v, expected) != expected:
                    return None, None
                if v not in visited:
                    queue.append(v)
                    visited.add(v)
    return by_message, offsets


def runs(parts):
    """Join overlapping intervals. Touching admits a zero-length field."""
    covered = []
    for start, end, index in parts:
        if covered and start < covered[-1][1]:
            first, last, anchor = covered[-1]
            covered[-1] = first, max(last, end), anchor
        else:
            covered.append((start, end, index))
    return covered


def optimum(windows, lengths, witness=False, seconds=30):
    """Infer a shared monotone integer clock with one field per uncovered gap.

    Minimize the number of message gaps differing in length from that clock.
    Start at clock 0 in all messages and leave each unobserved tail free.
    """
    if not windows:
        return dict(status="OPTIMAL", differences=0, candidate_gaps=0)
    pieces, offsets = rigid_components(windows, len(lengths))
    if pieces is None:
        return dict(status="INFEASIBLE", differences=None, reason="inconsistent rigid overlaps")

    model = cp_model.CpModel()
    # Fixing any proposed set of equal-width gaps yields difference constraints.
    # If feasible, shortest paths give a witness within (number of vertices + 1)
    # times the maximum absolute edge constant after unfolding rigid offsets.
    cap = (len(windows) + 2) ** 2 * (max(lengths) + 1)
    components = sorted({root for root, _ in offsets.values()})
    origins = {i: model.new_int_var(0, cap, f"origin_{i}") for i in components}
    charges, shape = [], []
    for parts in pieces:
        previous_end = previous_clock_end = 0
        message = []
        for start, end, index in runs(parts):
            root, offset = offsets[index]
            position = origins[root] + offset
            width = end - start
            gap = start - previous_end
            reference_gap = position - previous_clock_end
            model.add(reference_gap >= 0)
            charge = model.new_bool_var(f"gap_{len(charges)}")
            model.add(reference_gap == gap).only_enforce_if(~charge)
            model.add(reference_gap != gap).only_enforce_if(charge)
            charges.append(charge)
            message.append((start, end, position, gap, reference_gap))
            previous_end, previous_clock_end = end, position + width
        shape.append(message)

    model.minimize(sum(charges))
    solver = cp_model.CpSolver()
    solver.parameters.num_search_workers = 1
    solver.parameters.max_time_in_seconds = seconds
    status = solver.solve(model)
    result = dict(status=solver.status_name(status), differences=None, candidate_gaps=len(charges))
    if status != cp_model.OPTIMAL:
        return result
    result["differences"] = round(solver.objective_value)
    if witness:
        result["messages"] = [
            [dict(physical=[s, end], clock=solver.value(p), physical_gap=g,
                  reference_gap=solver.value(rg), difference=g - solver.value(rg))
             for s, end, p, g, rg in row] for row in shape
        ]
        assert sum(run["difference"] != 0 for row in result["messages"] for run in row) == result["differences"]
    return result
