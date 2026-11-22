"""Verify sparse W4 transport against physical decks and the frozen formula."""
from collections import Counter
import ctypes
from itertools import permutations, product
from pathlib import Path
import sys
from unittest.mock import patch

import cf1617_trajectories as original
from cf1617_toys import encode, fingerprint, oracle, packet
from cg1426_pool import MeteredFormula
from fm1577_common import read, write
from fm1577_encoding import keys
from lg1603_worker import restrict
from pysat.solvers import Cadical300
from sc1409_replay_sat import FALSE, Permutation
from sc1409_sat import CountOnly
import spf1620_trajectories as sparse


def transport_table(n, rows):
    """Probe all ordered site pairs with each complete row pinned."""
    full = (1 << n) - 1
    shape = type('RowCase', (), {'n': n, 'a': 1})
    legal_rows, invalid_rows, pairs, accepted, pinned_slots = 0, 0, 0, 0, 0
    support_shapes = Counter()
    with Cadical300() as solver:
        formula = MeteredFormula(solver)
        _, (move,) = keys(formula, shape, [full] * (2 * n), 'W4')
        shared = {}
        left, right = [sparse.Position({i: formula.fresh() for i in range(n)}) for _ in range(2)]
        for position in (left, right):
            formula.exactly_one(list(position.choices.values()))
        sparse.wide_link(formula, left, right, move, shared)
        slots = shared[move].slots
        for row in rows:
            fixed = [move.inverse[new][(old + 1) % n] for new, old in enumerate(row)]
            support = [s for s, old in enumerate(row) if s != old]
            if sorted(row) != list(range(n)) or len(support) > 4:
                assert solver.solve(assumptions=fixed) is False, row
                invalid_rows += 1
                continue
            # Independent physical convention: rotate a deck of distinct tags and pull it.
            deck = list(range(n))
            rotated = deck[1:] + deck[:1]
            physical = [rotated[old] for old in row]
            legal_rows += 1
            support_shapes[len(support)] += 1
            for before, after in product(range(n), repeat=2):
                decision = solver.solve(assumptions=[*fixed, left.choices[before], right.choices[after]])
                expect = physical[after] == before
                assert decision is expect, (row, before, after)
                pairs += 1
                accepted += decision
            # Every individual bit of the canonical slots is forced. This rules out
            # duplicate, missing or reordered sites and any spurious unused-slot image.
            assert solver.solve(assumptions=fixed) is True
            for k, (sources, destinations, unused) in enumerate(slots):
                expected_source = support[k] if k < len(support) else None
                expected_dest = row.index(expected_source) if expected_source is not None else None
                literals = [unused if expected_source is None else -unused]
                literals.extend(lit if site == expected_source else -lit for site, lit in sources.items())
                literals.extend(lit if site == expected_dest else -lit for site, lit in destinations.items())
                for literal in literals:
                    assert solver.solve(assumptions=[*fixed, -literal]) is False, (row, k, literal)
                    pinned_slots += 1
        # A matrix may also be malformed by selecting multiple arcs out of one site.
        assert solver.solve(assumptions=[move.forward[0][0], move.forward[0][1]]) is False
    return dict(cards=n, legal_rows=legal_rows, malformed_rows=invalid_rows,
                multiarc_rejections=1, support_shapes=dict(support_shapes), site_pairs=pairs,
                accepted_pairs=accepted, forced_slot_literals=pinned_slots)


def full_rows(n):
    def cycles(*cycles_):
        row = list(range(n))
        for cycle in cycles_:
            for site, old in zip(cycle, cycle[1:] + cycle[:1], strict=True):
                row[site] = old
        return row
    return [
        cycles(), cycles((0, 28)), cycles((0, 4, 28)),
        cycles((0, 28), (9, 17)), cycles((28, 3, 17, 0)), cycles((0, 17, 3, 28)),
        cycles((0, 4, 11, 17, 28)), cycles((0, 4, 11), (5, 17, 28)),
        [0, 0, *range(2, n)],
    ]


def key_set(worker, case, count):
    emitted = [fingerprint(key) for key in worker.enumerate_keys(case, start_count=count, exhaust=True)]
    assert len(emitted) == len(set(emitted))
    return set(emitted)


def check_key_sets(history):
    q4 = [2, 0, 3, 1]
    cycle, identity = [1, 2, 3, 0], list(range(4))
    shared = packet(q4, [cycle, identity], [0, 2], [[0, 0, 1, 0], [0, 1, 1], [1, 0, 0, 1]])
    multiple = packet(q4, [cycle, identity], [0, 2], [[0], [1]])
    root_bad = packet(q4, [cycle], [0], [[0, 0], [0]])
    root_bad['ciphertext'][1][0] = (root_bad['ciphertext'][1][0] + 1) % 4
    interior_bad = packet(q4, [identity], [0], [[0, 0, 0, 0]])
    interior_bad['ciphertext'] = [[0, 1, 0, 2]]
    witness = history['toy_packet']
    records = []
    cases = [shared, multiple, root_bad, interior_bad, witness]
    assert len(cases) == len(history['rows'])
    for case, historical in zip(cases, history['rows'], strict=True):
        enumerated, expected = oracle(case)
        assert (enumerated, len(expected)) == (historical['enumerated'], historical['oracle_keys'])
        counts = [case['n'], 1, sparse.INITIAL_GLYPHS]
        for count in counts:
            assert key_set(original, case, count) == key_set(sparse, case, count) == expected
            # Toy endpoints are below the production cutoff. Force the new path too.
            with patch.object(sparse, 'DIRECT_WIDTH', -1):
                assert key_set(sparse, case, count) == expected
        records.append(dict(case=historical['case'], enumerated=enumerated, keys=len(expected),
                            start_counts=counts, original_production_and_forced_wide_match=True))
    return records


def check_refinement(history):
    case, planted = history['toy_packet'], history['planted']
    assert encode(planted['q'], planted['T'], case['sites'], case['crib']) == case['ciphertext']
    initial = history['toy_initial_glyph']
    item, = history['refinement_evidence']
    rejected, added = item['rejected_key'], item['added']
    assert sparse.PrefixTree(case).rank[0] == initial
    assert sparse.mismatches(case, rejected)[0]['expected'] == added
    decisions = []
    for cutoff in (sparse.DIRECT_WIDTH, -1):
        with patch.object(sparse, 'DIRECT_WIDTH', cutoff), Cadical300() as solver:
            pool = sparse.Trajectories(solver, case)
            pool.add(initial)
            bad_lits = pool.key_literals(rejected)
            assert solver.solve(assumptions=bad_lits) is True
            pool.add(added)
            assert solver.solve(assumptions=bad_lits) is False
            assert solver.solve(assumptions=pool.key_literals(planted)) is True
            decisions.append(dict(direct_width=cutoff, before='SAT', after='UNSAT', planted='SAT',
                                  added_wide_links=pool.tracked[added].get('sparse_edges', 0)))
    assert decisions[-1]['added_wide_links'] > 0
    return dict(initial=initial, added=added, fixed_key_checks=decisions)


def sparse_sizes(prefix, saved):
    """Measure wide-link costs without changing the original formula."""
    def meter(function, family):
        def measured(instance, *args):
            formula = instance.formula if isinstance(instance, Permutation) else args[0]
            with formula.section(family):
                return function(instance, *args)
        return measured

    old_link = original.link

    def measure_old_link(formula, left, right, move, width, metrics):
        if min(len(left.choices), len(right.choices)) <= original.DIRECT_WIDTH:
            return old_link(formula, left, right, move, width, metrics)
        with formula.section('wide_coupling'):
            return old_link(formula, left, right, move, width, metrics)

    def build_formula(worker):
        pool = worker.Trajectories(CountOnly(), prefix)
        for glyph in pool.tree.rank[:worker.INITIAL_GLYPHS]:
            pool.add(glyph)
        totals = Counter()
        for entry in pool.tracked.values():
            totals.update(entry)
        families = pool.formula.family_counts()
        return dict(initial_glyphs=list(pool.tracked), totals=dict(totals),
                    tree_nodes=len(pool.tree.parents), cnf=pool.formula.counts(),
                    families=families,
                    wide_auxiliaries=sum(families[family].get('variables', 0)
                                         for family in ('wide_local', 'wide_shared')))

    with patch.object(original, 'link', measure_old_link), \
            patch.object(original.Position, 'binary', meter(original.Position.binary, 'wide_local')), \
            patch.object(Permutation, 'bits', meter(Permutation.bits, 'wide_shared')):
        baseline = build_formula(original)
    factored = build_formula(sparse)
    assert baseline['cnf'] == saved['initial_cnf']
    assert baseline['tree_nodes'] == factored['tree_nodes'] == saved['tree_nodes']
    assert baseline['initial_glyphs'] == factored['initial_glyphs'] == saved['initial_glyphs']
    for field in ('positions', 'fixed', 'sightings', 'direct_edges'):
        assert baseline['totals'][field] == factored['totals'][field] == saved['totals'][field]
    assert baseline['totals']['binary_edges'] == factored['totals']['sparse_edges'] == saved['totals']['binary_edges']
    assert baseline['families']['key_and_root'] == factored['families']['key_and_root']
    assert factored['wide_auxiliaries'] < baseline['wide_auxiliaries']
    assert all(factored['cnf'][field] < baseline['cnf'][field] for field in baseline['cnf'])
    return dict(baseline=baseline, sparse=factored)


if __name__ == '__main__':
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    output, _, prefix, build, prior = sys.argv[1:]
    output, prefix, build, prior = map(Path, (output, prefix, build, prior))
    restrict([output, output.with_suffix('.json.tmp'), prefix, build, prior])
    history = read(build)['oracle']
    tables = [transport_table(5, [*permutations(range(5)), [0, 0, 2, 3, 4]]),
              transport_table(29, full_rows(29))]
    key_sets = check_key_sets(history)
    refinement = check_refinement(history)
    sizes = sparse_sizes(read(prefix), read(prior))
    write(output, dict(status='PASS', tables=tables, key_sets=key_sets, refinement=refinement, sizes=sizes))
