"""Compare full projected key sets and validate frontier growth on tiny packets."""
from pathlib import Path
import ctypes
import sys

from cg1426_pool import ProjectedModel
from ck1571_transport import CheckedCadical
from cl1466_engine import LayoutCase
from fm1577_common import awake, replay, write
from fm1577_encoding import assumptions
from ls1649_prefix import INITIAL, MARGIN, FrontierPool, search, trim
from sc1409_replay_sat import TRUE
from sc1409_sat import FixedValues, SEED
from sm1645_checks import enumerate_sat, finite, fingerprint, packet
from sm1645_prefix import crop_agreement, key_projection


def layout(query):
    return LayoutCase(**(query | dict(names={}, moves={})))


def enumerate_frontiers(query, stop, install_all=False):
    case = layout(query)
    accepted, growth = set(), []
    with CheckedCadical() as solver:
        solver.configure({'seed': SEED})
        menu = FrontierPool(solver, case, [min(INITIAL, len(row)) for row in case.crib])
        pool = menu.pool
        if install_all:
            earlier = list(pool.decks)
            menu.install(list(map(len, case.crib)))
            later = list(dict.fromkeys(node for path in pool.paths for node in path[:-1]))
            assert any(later.index(node) != i for i, node in enumerate(earlier))
        solver.set_phases(pool.formula.phases)
        values = ProjectedModel(FixedValues(solver))
        while solver.solve():
            assert awake() < stop
            key = key_projection(pool, values)
            mismatches = crop_agreement(query, key)
            pins = assumptions(pool, key['q'], key['T'])
            if any(t is not None for t in mismatches):
                menu.grow(mismatches)
                assert not solver.solve(assumptions=pins), 'Failed key survived its extensions'
                growth.append(menu.frontiers[:])
                continue
            projected = fingerprint(key)
            assert projected not in accepted
            accepted.add(projected)
            pool.formula.add(*(-lit for lit in pins if lit != TRUE))
    return accepted, growth


def check(stop, trace):
    q, rows = [1, 0, 3, 2], [[0, 1, 2, 3], [1, 2, 3, 0]]
    p = packet(q, rows, [[0]*24 + [1, 1, 0, 1, 0]*3, [0]*34]
               + [[0]*k for k in range(25, 32)])
    bad = packet(q, rows, [[0]*28, [0]*28])
    bad['ciphertext'][1][-1] = (bad['ciphertext'][1][-1]+1) % 4
    p5 = packet([4, 1, 0, 3, 2], [[1, 2, 3, 0, 4]], [[0]*31, [0]*26])
    p3 = packet([1, 2, 0], [[1, 2, 0], [0, 2, 1]],
                [[0, 1]*18, [1, 0]*16, [0, 0], [1]])
    rows_out = []
    for name, query in [('nine_shared_openings', p), ('late_contradiction', bad),
                        ('width_bound', p5), ('reindexed_paths', p3)]:
        assert awake() < stop
        truth, count = finite(layout(query))
        eager, _ = enumerate_sat(query, False)
        staged, growth = enumerate_frontiers(query, stop)
        assert truth == eager == staged, (name, len(truth), len(eager), len(staged))
        explicitly_reindexed = name == 'reindexed_paths'
        if explicitly_reindexed:
            enlarged, _ = enumerate_frontiers(query, stop, install_all=True)
            assert enlarged == truth
        rows_out.append(dict(case=name, enumerated_keys=count, projected_keys=len(truth),
                             growth=growth, explicitly_reindexed=explicitly_reindexed))

    case = layout(p)
    initial = [INITIAL]*9
    wrong = dict(q=q, T=[rows[0], list(range(4))])
    good = dict(q=q, T=rows, plaintext=p['crib'], sites=p['sites'])
    with CheckedCadical() as solver:
        menu = FrontierPool(solver, case, initial)
        pool = menu.pool
        assert len(pool.decks) == INITIAL and all(path == pool.paths[0] for path in pool.paths)
        wrong_pins = assumptions(pool, wrong['q'], wrong['T'])
        assert solver.solve(assumptions=wrong_pins)
        mismatches = crop_agreement(p, wrong)
        assert mismatches == [25] + [None]*8
        menu.grow(mismatches)
        assert menu.frontiers == [26+MARGIN] + [INITIAL]*8
        assert not solver.solve(assumptions=wrong_pins)
        assert solver.solve(assumptions=assumptions(pool, q, rows))
        assert key_projection(pool, ProjectedModel(FixedValues(solver))) == dict(q=q, T=rows)
        active_eager, _ = finite(trim(case, menu.frontiers))
        assert fingerprint(wrong) not in active_eager and fingerprint(good) in active_eager
    assert replay(p, good, 'W4') == 9
    incompatible = search(bad, 'length', stop, lambda _: None, trace)
    assert incompatible['status'] == 'UNSAT_CHECKED' and incompatible['extensions']
    compatible = search(p, 'length', stop, lambda _: None, trace)
    assert compatible['status'] == 'SAT' and compatible['extensions']
    return dict(status='PASS', projected_sets=rows_out, planted_replay_messages=9,
                wrong_key=dict(shared_opening=INITIAL, shared_paths=9, first_failed_letter=26,
                               extended_to=26+MARGIN, rejected=True),
                witness_solves=compatible['solves'], checked_refutation=incompatible['refutation'])


if __name__ == '__main__':
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    out, deadline, trace = sys.argv[1:]
    write(out, check(float(deadline), Path(trace)))
