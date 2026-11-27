"""Serialize the frozen position assertions directly to avoid per-AST FFI calls."""

from functools import cache

import z3

from gr1911_model import nodes_for
from ss1915_exact import arrow_map


def make_solver(packet, windows, data, n, bank_size):
    cells, index, groups, unequal = data
    assert n % 2 and 1 <= bank_size < n
    width = (n-1).bit_length()
    bv = f'(_ BitVec {width})'
    declarations, assertions = [], []

    def literal(value):
        return f'(_ bv{value} {width})'

    def constant(name):
        declarations.append(f'(declare-const {name} {bv})')
        return name

    reset = [constant(f'glyph_{g}') for g in range(n)]
    assertions.append(f'(distinct {" ".join(reset)})')
    modulus = literal(n)
    assertions.extend(f'(bvult {g} {modulus})' for g in reset)
    readers = {g: constant(f'read_{g}') for g in set(groups)}
    functions = ('bank_index', 'bank_site', 'stride', 'stride_site')
    declarations.extend(f'(declare-fun {name} ({bv}) {bv})' for name in functions)
    zero, one, size = literal(0), literal(1), literal(bank_size)
    for site in readers.values():
        slot, d = f'(bank_index {site})', f'(stride {site})'
        assertions.extend((f'(bvult {site} {modulus})', f'(bvult {slot} {size})',
                           f'(= (bank_site {slot}) {site})', f'(bvugt {d} {zero})',
                           f'(bvult {d} {modulus})', f'(= (stride_site {d}) {site})'))
    for a, b in unequal:
        left, right = readers[groups[index[a]]], readers[groups[index[b]]]
        assertions.append(f'(distinct {left} {right})')

    parents, _, events = nodes_for(packet)
    emissions = {}
    for coord, event in zip(cells, (event for row in events for event in row), strict=True):
        reader = readers[groups[index[coord]]]
        if event in emissions:
            assertions.append(f'(= {emissions[event]} {reader})')
        else:
            emissions[event] = reader
    update = {event: f'(stride {site})' for event, site in emissions.items()}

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
            shifted = f'(ite (bvult {old} {d}) (bvadd (bvsub {old} {d}) {modulus}) (bvsub {old} {d}))'
            expected = f'(let ((q {shifted})) (ite (= q {zero}) {one} (ite (= q {one}) {zero} q)))'
        if p is None:
            p = constant(f'position_{node}_{glyph}')
        assertions.append(f'(= {p} {expected})')
        return p

    copied = set()
    for w in windows:
        i, s, j, t, length = (w[k] for k in ('i', 's', 'j', 't', 'n'))
        assert i < j
        a, b = events[i][s][0], events[j][t][0]
        arrows = arrow_map(packet[i][s:s+length], packet[j][t:t+length])
        for g, h in arrows.items():
            left, right = position(a, g), position(b, h)
            assertions.append(f'(= {left} {right})')
        copied.update((j, t+k) for k in range(length))
    for i, t in cells:
        if (i, t) not in copied:
            position(*events[i][t])
    variable_count = position.cache_info().currsize
    position.cache_clear()

    solver = z3.SolverFor('QF_UFBV')
    solver.set(threads=1, random_seed=1915)
    solver.from_string('\n'.join([*declarations, *(f'(assert {expr})' for expr in assertions)]))
    sort = z3.BitVecSort(width)
    stride = z3.Function('stride', sort, sort)
    return (solver, [z3.BitVec(g, width) for g in reset],
            {g: z3.BitVec(name, width) for g, name in readers.items()},
            stride, len(assertions), variable_count)
