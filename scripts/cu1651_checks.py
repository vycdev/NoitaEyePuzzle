"""Compare complete cube unions with eager and literal W4 key enumeration."""
import ctypes
import sys

from pysat.solvers import Glucose4

from cg1426_pool import ProjectedModel
from ck1571_transport import CheckedCadical
from cu1651_worker import CONFLICT_LEVELS, bounded, covered, eager_pool, lookahead, support, up_filter
from fm1577_common import awake, replay, write
from fm1577_encoding import assumptions
from ls1649_checks import layout
from sc1409_replay_sat import TRUE
from sc1409_sat import FixedValues, SEED
from sm1645_checks import enumerate_sat, finite, fingerprint, packet
from sm1645_prefix import key_projection


class PlainGlucose(Glucose4):
    def attach(self, pool):
        assert not pool.deferred_copies


def cases():
    q, rows = [1, 0, 3, 2], [[0, 1, 2, 3], [1, 2, 3, 0]]
    p = packet(q, rows, [[0]*24 + [1, 1, 0, 1, 0]*3, [0]*34] + [[0]*k for k in range(25, 32)])
    bad = packet(q, rows, [[0]*28, [0]*28])
    bad['ciphertext'][1][-1] = (bad['ciphertext'][1][-1]+1) % 4
    p5 = packet([4, 1, 0, 3, 2], [[1, 2, 3, 0, 4]], [[0]*31, [0]*26])
    p3 = packet([1, 2, 0], [[1, 2, 0], [0, 2, 1]], [[0, 1]*18, [1, 0]*16, [0, 0], [1]])
    return [('nine_shared_openings', p), ('late_contradiction', bad),
            ('width_bound', p5), ('reindexed_paths', p3)]


def check_case(query, stop):
    truth, count = finite(layout(query))
    eager, _ = enumerate_sat(query, False)
    assert truth == eager
    accepted, dropped = set(), []
    with CheckedCadical() as solver:
        solver.configure({'seed': SEED})
        pool = eager_pool(solver, query)
        solver.set_phases(pool.formula.phases)
        plan, _ = lookahead(solver, pool) if solver.propagate()[0] else ([], {})
        splits = [r['literal'] for r in plan]
        surviving, pruned, tested = up_filter(solver, splits)
        dropped.extend(pruned)
        checked = {}
        for cube in surviving:
            assert awake() < stop
            decision = bounded(solver, pool, cube, CONFLICT_LEVELS[0])
            if decision is False:
                dropped.append(cube)
            checked[cube] = decision
        values = ProjectedModel(FixedValues(solver))
        # Filtering precedes model blocking, so no other cube is refuted by an enumeration block.
        by_cube = {}
        for cube, decision in checked.items():
            if decision is False:
                continue
            local = set()
            while solver.solve(assumptions=cube):
                assert awake() < stop
                key = key_projection(pool, values)
                assert replay(query, key | dict(plaintext=query['crib']), 'W4') == len(query['crib'])
                for lit, row in zip(cube, plan, strict=True):
                    x, site = row['letter'], row['site']
                    assert (key['T'][x][site] != site) == (lit == row['literal'])
                k = fingerprint(key)
                assert k not in accepted
                accepted.add(k)
                local.add(k)
                pool.formula.add(*(-lit for lit in assumptions(pool, key['q'], key['T']) if lit != TRUE))
            by_cube[cube] = local
    assert truth == accepted
    with PlainGlucose() as independent:
        independent_pool = eager_pool(independent, query)
        lookup = {r['literal']: support(independent_pool, r['letter'], r['site']) for r in plan}
        lookup.update({-k: -v for k, v in list(lookup.items())})
        for cube in dropped:
            assert not independent.solve(assumptions=[lookup[x] for x in cube])
    for cube, seen in by_cube.items():
        literal = {key for key in truth if all(
            (key[1][r['letter']][r['site']] != r['site']) == (lit == r['literal'])
            for lit, r in zip(cube, plan, strict=True))}
        assert literal == seen
    return dict(legal_keys_enumerated=count, projected_keys=len(truth), depth=len(splits),
                full_cubes=1 << len(splits), propagation_calls=tested, propagation_pruned_prefixes=len(pruned),
                propagation_pruned_leaves=covered(len(splits), pruned),
                short_budget_drops=len(dropped)-len(pruned), independently_unsat=len(dropped),
                enumerated_cubes=len(by_cube), nonempty_cubes=sum(bool(ks) for ks in by_cube.values()))


if __name__ == '__main__':
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    out, deadline = sys.argv[1:]
    write(out, dict(status='PASS', cases={name: check_case(query, float(deadline)) for name, query in cases()}))
