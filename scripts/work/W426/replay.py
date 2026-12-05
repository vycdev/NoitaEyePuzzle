"""Verify bank and cut receipts and recompute feasibility by unit augmentation."""

from collections import Counter, deque


def graph(packet, trim):
    """Reconstruct counted edges directly by panel and position."""
    counts = Counter()
    for panel in packet:
        for i in range(trim + 1, len(panel)):
            counts[panel[i - 1], panel[i]] += 1
    return counts


def check_bank(n, loopless, moves, edges, k):
    domain = set(range(n))
    assert len(moves) == k
    for move in moves:
        assert len(move) == n and set(move) == domain
    row_for = {}
    for u in range(n):
        used = set()
        for index, move in enumerate(moves):
            v = move[u]
            assert v not in used
            assert not loopless or u != v
            used.add(v)
            row_for[u, v] = index
    for u, v in edges:
        move = row_for[u, v]
        assert moves[move][u] == v
    return row_for


def replay_occurrences(packet, trim, moves, row_for):
    checked = 0
    for panel in packet:
        for i in range(trim, len(panel) - 1):
            u, v = panel[i], panel[i + 1]
            assert moves[row_for[u, v]][u] == v
            checked += 1
    return checked


def check_exclusion(n, loopless, edges, failure):
    kind, k = failure["kind"], failure["k"]
    if kind == "forbidden":
        u, v = failure["edge"]
        assert loopless and u == v and (u, v) in edges
        return {}
    if kind == "ceiling":
        assert k > n - int(loopless) == failure["allowed_degree"]
        return {}
    out = Counter(u for u, _ in edges)
    inc = Counter(v for _, v in edges)
    if kind == "degree":
        degrees = {"left": out, "right": inc}[failure["side"]]
        assert degrees[failure["vertex"]] == failure["degree"] > k
        return {}
    assert kind == "cut"
    s = set(failure["source_left"])
    t = set(failure["source_right"])
    domain = set(range(n))
    assert s <= domain and t <= domain
    assert max([0, *out.values(), *inc.values()]) <= k
    source_arcs = sum(k - out[u] for u in domain - s)
    missing_arcs = sum((u, v) not in edges and (not loopless or u != v)
                       for u in s for v in domain - t)
    sink_arcs = sum(k - inc[v] for v in t)
    capacity = source_arcs + missing_arcs + sink_arcs
    deficit = k * n - len(edges)
    assert capacity == failure["capacity"] < deficit == failure["deficit"]
    return {"source_arcs": source_arcs, "missing_arcs": missing_arcs,
            "sink_arcs": sink_arcs, "short_by": deficit - capacity}


def feasible(n, loopless, edges, k):
    """Use one-unit alternating paths without a source/sink flow network."""
    if k > n - int(loopless) or (loopless and any(u == v for u, v in edges)):
        return False
    out = Counter(u for u, _ in edges)
    inc = Counter(v for _, v in edges)
    left_need = [k - out[u] for u in range(n)]
    right_need = [k - inc[v] for v in range(n)]
    if min(left_need + right_need) < 0:
        return False
    total_need = sum(left_need)
    if not total_need:
        return True

    candidates = [[v for v in range(n) if (u, v) not in edges and (not loopless or u != v)]
                  for u in range(n)]
    assigned = [set() for _ in range(n)]
    reverse = [set() for _ in range(n)]
    for _ in range(total_need):
        queue = deque(u for u in range(n) if left_need[u])
        parent_left = {u: -1 for u in queue}
        parent_right = {}
        terminal = None
        while queue and terminal is None:
            u = queue.popleft()
            for v in candidates[u]:
                if v in assigned[u] or v in parent_right:
                    continue
                parent_right[v] = u
                if right_need[v]:
                    terminal = v
                    break
                for preceding_row in reverse[v]:
                    if preceding_row not in parent_left:
                        parent_left[preceding_row] = v
                        queue.append(preceding_row)
        if terminal is None:
            return False

        right_need[terminal] -= 1
        v = terminal
        while True:
            u = parent_right[v]
            assigned[u].add(v)
            reverse[v].add(u)
            previous = parent_left[u]
            if previous == -1:
                left_need[u] -= 1
                break
            assigned[u].remove(previous)
            reverse[previous].remove(u)
            v = previous
    return True


def minimum(n, loopless, edges):
    out = Counter(u for u, _ in edges)
    inc = Counter(v for _, v in edges)
    floor = max([0, *out.values(), *inc.values()])
    for k in range(floor, n - int(loopless) + 1):
        if feasible(n, loopless, edges, k):
            return k
    return None
