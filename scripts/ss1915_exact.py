"""Exact letter-driven deck feasibility with a cheap chart-completion filter."""

from collections import defaultdict
from functools import cache
from itertools import combinations

import z3

from cr1768_geometry import partition
from gr1911_model import clause_cells, nodes_for
from ss1915_model import Key, charts, decode, encode


def arrow_map(left, right):
    forward, backward = {}, {}
    for a, b in zip(left, right, strict=True):
        if forward.get(a, b) != b or backward.get(b, a) != a:
            return None
        forward[a], backward[b] = b, a
    return forward


def completion_floors(arrows, n):
    """Exact minima over completions versus identity and versus any n-cycle."""
    seen = set()
    closed = closed_vertices = 0
    for start in arrows:
        path = set()
        p = start
        while p in arrows and p not in seen:
            seen.add(p)
            path.add(p)
            p = arrows[p]
        if p in path:
            closed += 1
            closed_vertices += len(path)
    return len(arrows)-closed, closed-int(closed_vertices == n)


def implied_runs(cells, groups):
    """All maximal aligned runs implied by the asserted letter equalities."""
    members, diagonals = defaultdict(list), defaultdict(set)
    for cell, group in zip(cells, groups, strict=True):
        members[group].append(cell)
    for group in members.values():
        for (i, s), (j, t) in combinations(group, 2):
            diagonals[i, j, t-s].add(s)
    for (i, j, offset), values in sorted(diagonals.items()):
        for s in sorted(values):
            if s-1 in values:
                continue
            stop = s+1
            while stop in values:
                stop += 1
            yield i, s, j, s+offset, stop-s


def cheap_filter(packet, openings, windows, n):
    cells = [(i, t) for i, row in enumerate(packet) for t in range(len(row))]
    index = {cell: p for p, cell in enumerate(cells)}
    equal, unequal = clause_cells(openings, windows)
    groups = partition(cells, equal)
    for a, b in unequal:
        i, s = a
        j, t = b
        if groups[index[a]] == groups[index[b]] or packet[i][s] == packet[j][t]:
            return dict(status='REFUTED', reason='opening_fork', cells=[a, b]), None
    depths = {(i, j): f for i, j, f in openings}
    power_classes, run_count = {}, 0
    runs = list(implied_runs(cells, groups))
    exact_windows = [(w['i'], w['s'], w['j'], w['t'], w['n']) for w in windows]
    tagged = [(w['id'], run) for w, run in zip(windows, exact_windows, strict=True)]
    tagged.extend((None, run) for run in runs if run not in exact_windows)
    for window_id, (i, s, j, t, length) in tagged:
        run_count += 1
        left, right = packet[i][s:s+length], packet[j][t:t+length]
        arrows = arrow_map(left, right)
        if arrows is None:
            return dict(status='REFUTED', reason='chart_collision', run=[i, s, j, t, length]), None
        f = min(depths.get((i, j), 0), s, t) if i != j else min(s, t)
        budget = s+t-2*f-2*int(s > f and t > f)
        floors = completion_floors(arrows, n)
        parity_floors = [x + (x-budget) % 2 for x in floors]
        classes = [floor <= budget for floor in parity_floors]
        # The distinct letters at a same-clock fork use different strides.
        if i != j and s == t == depths.get((i, j), -2)+1:
            classes[0] = False
        if not any(classes):
            return dict(status='REFUTED', reason='swap_bound', run=[i, s, j, t, length],
                        fork=f, allowance=budget, distance_floors=parity_floors), None
        if window_id is not None:
            power_classes[window_id] = classes
    return dict(runs=run_count, window_power_classes=power_classes), (cells, index, groups, unequal)


def make_solver(packet, windows, data, n, bank_size):
    cells, index, groups, unequal = data
    assert n % 2 and 1 <= bank_size < n
    bit_width = (n-1).bit_length()
    sort = z3.BitVecSort(bit_width)
    add = []
    reset = [z3.BitVec(f'glyph_{g}', bit_width) for g in range(n)]
    add.append(z3.Distinct(reset))
    add.extend(z3.ULT(value, n) for value in reset)
    readers = {g: z3.BitVec(f'read_{g}', bit_width) for g in set(groups)}
    bank_index = z3.Function('bank_index', sort, sort)
    index_site = z3.Function('bank_site', sort, sort)
    stride = z3.Function('stride', sort, sort)
    inverse_stride = z3.Function('stride_site', sort, sort)
    for site in readers.values():
        slot = bank_index(site)
        d = stride(site)
        add.extend((z3.ULT(site, n), z3.ULT(slot, bank_size), index_site(slot) == site,
                    z3.UGT(d, 0), z3.ULT(d, n), inverse_stride(d) == site))
    add.extend(readers[groups[index[a]]] != readers[groups[index[b]]] for a, b in unequal)

    parents, _, events = nodes_for(packet)
    emissions = {}
    for coord, event in zip(cells, (event for row in events for event in row), strict=True):
        reader = readers[groups[index[coord]]]
        if event in emissions:
            add.append(emissions[event] == reader)
        else:
            emissions[event] = reader
    update = {event: stride(site) for event, site in emissions.items()}

    @cache
    def position(node, glyph):
        p = emissions.get((node, glyph))
        if node == 0:
            expected = reset[glyph]
        else:
            parent, previous_glyph = parents[node]
            old = emissions.get((parent, glyph))
            if old is None:
                old = position(parent, glyph)
            d = update[parent, previous_glyph]
            # Carries wrap at 2**bit_width. Adding N on borrow also wraps.
            shifted = z3.If(z3.ULT(old, d), old-d+n, old-d)
            expected = z3.If(shifted == 0, z3.BitVecVal(1, bit_width),
                             z3.If(shifted == 1, z3.BitVecVal(0, bit_width), shifted))
        if p is None:
            p = z3.BitVec(f'position_{node}_{glyph}', bit_width)
        add.append(p == expected)
        return p

    copied = set()
    for w in windows:
        i, s, j, t, length = (w[k] for k in ('i', 's', 'j', 't', 'n'))
        assert i < j
        a, b = events[i][s][0], events[j][t][0]
        arrows = arrow_map(packet[i][s:s+length], packet[j][t:t+length])
        for g, h in arrows.items():
            add.append(position(a, g) == position(b, h))
        copied.update((j, t+k) for k in range(length))
    for i, t in cells:
        if (i, t) not in copied:
            position(*events[i][t])
    variable_count = position.cache_info().currsize
    position.cache_clear()
    solver = z3.SolverFor('QF_UFBV')
    solver.set(threads=1, random_seed=1915)
    solver.add(add)
    return solver, reset, readers, stride, len(add), variable_count


def solve(packet, openings, windows, n=83, bank_size=27, build_event=None):
    prefilter, data = cheap_filter(packet, openings, windows, n)
    if data is None:
        return prefilter
    if build_event is not None:
        build_event('filter_survived', prefilter)
    solver, reset, readers, stride, assertions, positions = make_solver(packet, windows, data, n, bank_size)
    if build_event is not None:
        build_event('solve_started', dict(assertions=assertions, position_states=positions))
    result = solver.check()
    if result == z3.unsat:
        return dict(status='REFUTED', reason='exact_unsat', filter=prefilter, assertions=assertions)
    if result != z3.sat:
        return dict(status='CAPPED', reason=solver.reason_unknown(), filter=prefilter, assertions=assertions)
    model = solver.model()
    value = lambda expression: model.eval(expression, model_completion=True).as_long()
    reset_deck = [None]*n
    for glyph, var in enumerate(reset):
        reset_deck[value(var)] = glyph
    used = {}
    for site in readers.values():
        used[value(site)] = value(stride(site))
    unused_d = iter(sorted(set(range(1, n)) - set(used.values())))
    for p in range(n):
        if len(used) == bank_size:
            break
        if p not in used:
            used[p] = next(unused_d)
    key = Key(tuple(reset_deck), tuple(used), tuple(used.values()), ((0, 1),)*bank_size)
    key.validate(common=True)
    plain = decode(packet, key)
    assert encode(plain, key) == [list(row) for row in packet]
    equal, unequal = clause_cells(openings, windows)
    assert all(plain[i][s] == plain[j][t] for (i, s), (j, t) in equal)
    assert all(plain[i][s] != plain[j][t] for (i, s), (j, t) in unequal)
    depths = {(i, j): f for i, j, f in openings}
    chart = charts(plain, key, windows, depths)
    return dict(status='ACCEPTED', reason='physical_replay', reset_cycle=reset_deck,
                reader_strides=sorted(used.items()), swap=[0, 1],
                window_charts=chart, filter=prefilter, assertions=assertions)
