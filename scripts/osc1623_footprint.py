"""The fixed S3, body-7 two-link chart with coordinate-only guard provenance."""

from collections import defaultdict, deque
from itertools import product

from cc1618_cycles import Branch
from ccc1621_charts import EDITS, LENGTHS, Run, aligned_runs, retained
from ccc1621_verify import SourceAudit

TARGET = ((7, 66), (7, 67))
# Run IDs use CLOSECOPY83's sorted implied-run order. Each leaf is directed
# (run, carried offset, forward through the run as archived).
ROUTES = (
    ((59, 8, False), (61, 0, True)),
    ((66, 33, True), (67, 0, False)),
)
EXPECTED_RUNS = {
    59: ((6, 56), (7, 58), 8),
    61: ((6, 64), (7, 67), 6),
    66: ((7, 33), (8, 32), 33),
    67: ((7, 67), (8, 65), 16),
}
EXPECTED_STATES = (
    ((7, 66), (6, 64), (7, 67)),
    ((7, 66), (8, 65), (7, 67)),
)


def directed(pair, forward):
    return pair if forward else pair[::-1]


def states(runs, leaf):
    rid, carry, forward = leaf
    return directed(runs[rid].at(carry), forward)


def source_incidences(meta):
    windows = [(wid, meta["windows"][wid]) for wid in meta["selections"]["S3"]]
    originals = {wid: Run.dense((w["i"], w["s"]), (w["j"], w["t"]), w["n"])
                 for wid, w in windows}
    base = tuple((tuple(a), tuple(b)) for a, b in meta["base_equalities"]["S3"])
    graph = defaultdict(dict)
    for idx, (a, b) in enumerate(base):
        graph[a].setdefault(b, []).append(("background", idx))
        graph[b].setdefault(a, []).append(("background", idx))
    excluded = []
    all_copy_edges = []
    for wid, run in originals.items():
        for k in run.mask:
            a, b = run.at(k)
            all_copy_edges.append((a, b))
            if a in EDITS or b in EDITS:
                excluded.append((wid, k, a, b))
            else:
                graph[a].setdefault(b, []).append(("window", wid, k))
                graph[b].setdefault(a, []).append(("window", wid, k))
    return originals, base, graph, excluded, tuple(all_copy_edges)


def path(incidences, start, end):
    """Return a coordinate equality proof with its original source incidences."""
    todo = deque([start])
    parent = {start: None}
    while todo and end not in parent:
        here = todo.popleft()
        for there in sorted(incidences[here]):
            if there not in parent:
                parent[there] = here
                todo.append(there)
    assert end in parent
    proof = []
    here = end
    while here != start:
        prev = parent[here]
        proof.append((prev, here, tuple(incidences[prev][here])))
        here = prev
    return tuple(reversed(proof))


def geometry(meta):
    originals, base, incidences, excluded, all_copy_edges = source_incidences(meta)
    edges = retained(originals.values(), EDITS)
    branch = Branch(LENGTHS, base + edges)
    audit = SourceAudit(LENGTHS, base + edges)
    runs = aligned_runs(branch)
    assert len(originals) == 18 and len(base) == 126 and len(runs) == 69
    assert len(set(branch.root(c) for c in branch.parent)) == 651
    assert len(edges) == 360 and len(excluded) == 9
    assert [c for c in branch.parent if branch.root(c) == branch.root(TARGET[0])] == [TARGET[0]]
    for rid, shape in EXPECTED_RUNS.items():
        r = runs[rid]
        assert (r.left, r.right, r.length) == shape and r.mask == tuple(range(r.length))
    for route, expected_states in zip(ROUTES, EXPECTED_STATES):
        left, middle = states(runs, route[0])
        same, right = states(runs, route[1])
        assert same == middle and (left, middle, right) == expected_states
    # Verify only the two requested endpoints. The complete incidence below is
    # a coordinate check on the fixed chart, with no search over other targets.
    incident = [defaultdict(list), defaultdict(list)]
    for rid, run in enumerate(runs):
        for offset in range(run.length + 1):
            one, two = run.at(offset)
            for key, end in enumerate(TARGET):
                if one == end:
                    incident[key][two].append((rid, offset, True))
                if two == end:
                    incident[key][one].append((rid, offset, False))
    assert TARGET[1] not in incident[0]
    between = sorted(incident[0].keys() & incident[1].keys())
    detected = tuple((a, (b[0], b[1], not b[2])) for mid in between
                     for a, b in product(incident[0][mid], incident[1][mid]))
    assert detected == ROUTES
    details = {}
    for rid in EXPECTED_RUNS:
        run = runs[rid]
        details[rid] = dict(start=[run.left, run.right], length=run.length, mask=run.mask,
                            guards=[path(incidences, *run.at(i)) for i in run.mask])
    footprint = dict(coordinates=meta["coordinates"], target=TARGET, routes=ROUTES,
                     state_routes=EXPECTED_STATES, runs=details, direct_links=0,
                     repair_cells=EDITS, excluded_incidences=excluded,
                     background_count=len(base), selected_window_ids=tuple(originals),
                     retained_window_pairs=len(edges), implied_runs=len(runs),
                     candidate_offset_pairs=[len(runs[a[0]].mask) * len(runs[b[0]].mask)
                                             for a, b in ROUTES],
                     reduced_word=audit.word(*TARGET))
    assert len(footprint["reduced_word"]) == 133
    return footprint, branch, audit, runs, base, edges, all_copy_edges


def leaf_values(glyphs, runs, leaf, obs):
    rid, _, forward = leaf
    inds = directed(runs[rid].at(obs), forward)
    return tuple(glyphs[b][k] for b, k in inds)


def chart(glyphs, runs):
    """Only exact middle glyph matches between the two pinned copy links."""
    result = defaultdict(list)
    for route_id, (first, second) in enumerate(ROUTES):
        by_middle = defaultdict(list)
        for j in runs[second[0]].mask:
            middle, right = leaf_values(glyphs, runs, second, j)
            by_middle[middle].append((j, right))
        for i in runs[first[0]].mask:
            left, middle = leaf_values(glyphs, runs, first, i)
            for j, right in by_middle.get(middle, ()):
                result[left, right].append((route_id, i, j, middle))
    return {pair: tuple(sorted(proofs)) for pair, proofs in sorted(result.items())}


def replay_chart(glyphs, runs, audit, chart_proofs, physical=None, bodies=None):
    """Independent all-pairs replay using explicit endpoint and guard coordinates."""
    independently = defaultdict(list)
    carried = 0
    for r, ((i, c, f), (j, d, g)) in enumerate(ROUTES):
        left_run, right_run = runs[i], runs[j]
        left, mid, right = EXPECTED_STATES[r]
        two = audit.word(mid, right)
        one = audit.word(left, mid)
        assert audit.reduce(two + one) == audit.word(*TARGET)
        for run, carry_clock, forward, start, finish in (
            (left_run, c, f, left, mid), (right_run, d, g, mid, right)
        ):
            a, b = (run.left, run.right) if forward else (run.right, run.left)
            assert (a[0], a[1] + carry_clock) == start
            assert (b[0], b[1] + carry_clock) == finish
            for obs in range(run.length):
                # The last *state* is allowed. The last emission remains n-1.
                for k in range(min(obs, carry_clock), min(run.length, max(obs, carry_clock) + 1)):
                    assert audit.labels[a[0], a[1] + k] == audit.labels[b[0], b[1] + k]
                    if bodies is not None:
                        assert bodies[a[0]][a[1] + k] == bodies[b[0]][b[1] + k]
                x = glyphs[a[0]][a[1] + obs]
                y = glyphs[b[0]][b[1] + obs]
                if physical is not None:
                    assert physical[start[0]][start[1]][x] == physical[finish[0]][finish[1]][y]
                carried += 1
        a, b = (left_run.left, left_run.right) if f else (left_run.right, left_run.left)
        e, h = (right_run.left, right_run.right) if g else (right_run.right, right_run.left)
        for x in range(left_run.length):
            for y in range(right_run.length):
                join = glyphs[b[0]][b[1] + x]
                if join == glyphs[e[0]][e[1] + y]:
                    p = glyphs[a[0]][a[1] + x]
                    q = glyphs[h[0]][h[1] + y]
                    independently[p, q].append((r, x, y, join))
                    if physical is not None:
                        assert physical[left[0]][left[1]][p] == physical[right[0]][right[1]][q]
    assert {pair: tuple(sorted(proofs)) for pair, proofs in independently.items()} == chart_proofs
    return dict(carried_links=carried, two_link_proofs=sum(map(len, independently.values())),
                arrows=len(independently))
