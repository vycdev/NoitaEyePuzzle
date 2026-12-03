"""Place disclosed pair cribs using training glyphs and per-body capacity."""

from collections import Counter, defaultdict, deque


CAPACITY = 32
SPAN_OFFSET = 83
SOURCE = -2
SINK = -1


def graph_for(labels, memberships, spans):
    residual = defaultdict(dict)

    def edge(origin, target, capacity):
        residual[origin][target] = capacity
        residual[target][origin] = 0

    for glyph in sorted(labels):
        edge(SOURCE, glyph, 2)
        for span in sorted(memberships[glyph]):
            edge(glyph, SPAN_OFFSET + span, 1)
    for span in range(spans):
        edge(SPAN_OFFSET + span, SINK, CAPACITY)
    return residual


def augment(residual):
    queue = deque([SOURCE])
    predecessor = {SOURCE: None}
    while queue and SINK not in predecessor:
        node = queue.popleft()
        for target, capacity in residual[node].items():
            if capacity > 0 and target not in predecessor:
                predecessor[target] = node
                queue.append(target)
    if SINK not in predecessor:
        return False
    target = SINK
    while target != SOURCE:
        node = predecessor[target]
        residual[node][target] -= 1
        residual[target][node] += 1
        target = node
    return True


def span_min_cut(labels, memberships, spans):
    """Optimize across glyph nodes analytically for each of the 64 span cuts."""
    cuts = []
    for mask in range(1 << spans):
        left_spans = {i for i in range(spans) if mask & (1 << i)}
        cuts.append(CAPACITY * len(left_spans) + sum(
            min(2, len(memberships[glyph] - left_spans)) for glyph in labels
        ))
    return min(cuts)


def plan_assignment(training):
    appearances = Counter(g for row in training for g in row if g is not None)
    memberships = defaultdict(set)
    for i, body in enumerate(training):
        for g in set(body) - {None}:
            memberships[g].add(i)
    recurrent = {glyph for glyph, spans in memberships.items() if len(spans) >= 2}
    retained = set(recurrent)
    dropped = []
    attempts = []
    while True:
        residual = graph_for(retained, memberships, len(training))
        flow = 0
        while augment(residual):
            flow += 1
        cut = span_min_cut(retained, memberships, len(training))
        assert cut == flow
        attempts.append([len(retained), flow])
        if flow == 2 * len(retained):
            break
        least = min(retained, key=lambda g: (appearances[g], -g))
        retained.remove(least)
        dropped.append(least)

    assigned = [[] for _ in training]
    for g in sorted(retained):
        bodies = [b for b in sorted(memberships[g]) if residual[g][SPAN_OFFSET + b] == 0]
        assert len(bodies) == 2
        for i in bodies:
            assigned[i].append(g)
    positions = []
    for row, labels in zip(training, assigned):
        loc = {row.index(g) for g in labels}
        assert len(loc) == len(labels) <= CAPACITY
        spare = [i for i in range(len(row)) if i not in loc]
        loc.update(spare[:CAPACITY - len(loc)])
        positions.append(sorted(loc))
    return {
        "positions": positions, "recurrent": sorted(recurrent),
        "assigned": assigned, "dropped": dropped, "flow_attempts": attempts,
    }


def plans(training):
    return {
        "singleton64": [list(range(64)) for _ in training],
        "prefix32": [list(range(CAPACITY)) for _ in training],
        "spread32": [[j * (len(row) - 1) // (CAPACITY - 1) for j in range(CAPACITY)] for row in training],
        "targeted32": plan_assignment(training),
    }


def independent_check(training, plan):
    assigned = plan["assigned"]
    chosen = Counter(g for labels in assigned for g in labels)
    appearances = Counter(g for row in training for g in row if g is not None)
    supports = {g: {i for i, body in enumerate(training) if g in body} for g in appearances}
    eligible = {g for g in appearances if len(supports[g]) >= 2}
    assert plan["recurrent"] == sorted(eligible)
    assert set(chosen) == eligible - set(plan["dropped"])
    assert all(n == 2 for n in chosen.values())
    retained = set(eligible)
    for dropped, (size, flow) in zip(plan["dropped"], plan["flow_attempts"]):
        assert (size, flow) == (len(retained), span_min_cut(retained, supports, len(training)))
        assert flow < 2 * size
        assert dropped == sorted(retained, key=lambda g: (-appearances[g], g))[-1]
        retained.remove(dropped)
    assert plan["flow_attempts"][-1] == [len(retained), 2 * len(retained)]
    for body, glyphs, sites in zip(training, assigned, plan["positions"]):
        assert len(sites) == CAPACITY and len(set(glyphs)) == len(glyphs)
        initial = []
        needed = set(glyphs)
        for i, glyph in enumerate(body):
            if glyph in needed:
                initial.append(i)
                needed.remove(glyph)
        assert not needed
        fill = [i for i in range(len(body)) if i not in initial][:CAPACITY - len(initial)]
        assert sorted(initial + fill) == sites
    return eligible
