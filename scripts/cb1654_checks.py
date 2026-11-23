"""Compare recursive support partitions, eager SAT, and literal W4 keys."""
from collections import Counter
import ctypes
from pathlib import Path
import sys

from cb1654_worker import child_lookahead, partition
from cg1426_pool import ProjectedModel
from ck1571_transport import CheckedCadical
from cu1651_checks import PlainGlucose, cases
from cu1651_worker import CONFLICT_LEVELS, bounded, eager_pool, lookahead, support
from fm1577_common import awake, replay, write
from fm1577_encoding import assumptions
from ls1649_checks import layout
from sc1409_replay_sat import TRUE
from sc1409_sat import FixedValues, SEED
from sm1645_checks import enumerate_sat, finite, fingerprint
from sm1645_prefix import key_projection, restrict_worker


def check(query, stop):
    def guard():
        assert awake() < stop, 'tiny exactness deadline reached'

    def contains(key, path):
        return all((key[1][x][site] != site) == (lit == move) for lit in path
                   for x, site, move in [indicators[abs(lit)]])

    guard()
    truth, enumerated = finite(layout(query))
    eager, _ = enumerate_sat(query, False)
    assert eager == truth
    indicators, dropped, terminal, accepted = {}, [], {}, set()
    stats = Counter()
    with CheckedCadical() as solver:
        solver.configure({'seed': SEED})
        pool = eager_pool(solver, query)
        solver.set_phases(pool.formula.phases)
        root, _ = lookahead(solver, pool) if solver.propagate()[0] else ([], {})
        values = ProjectedModel(FixedValues(solver))

        def explore(path, plan, depth):
            stats[f'partitions_depth_{depth}'] += 1
            for row in plan:
                lit = row['literal']
                assert abs(lit) not in {abs(x) for x in path}
                cell = row['letter'], row['site'], lit
                assert indicators.setdefault(abs(lit), cell) == cell
            children, pruned, tested = partition(solver, path, plan, guard)
            stats['unit_probes'] += tested
            stats['unit_refuted'] += len(pruned)
            dropped.extend(pruned)
            for child in children:
                guard()
                status = bounded(solver, pool, child, CONFLICT_LEVELS[0])
                if status is False:
                    dropped.append(child)
                    stats['short_conflict_refuted'] += 1
                    continue
                next_plan, consistent = child_lookahead(solver, pool, child, guard)
                if not consistent:
                    dropped.append(child)
                    stats['lookahead_refuted'] += 1
                elif next_plan:
                    explore(child, next_plan, depth+1)
                else:
                    terminal[child] = set()

        # Force timing-independent recursive calls so the tiny test covers the production split.
        explore((), root, 0)
        for path, keys in terminal.items():
            while solver.solve(assumptions=list(path)):
                guard()
                key = key_projection(pool, values)
                assert replay(query, key | dict(plaintext=query['crib']), 'W4') == len(query['crib'])
                projected = fingerprint(key)
                assert contains(projected, path) and projected not in accepted
                accepted.add(projected)
                keys.add(projected)
                pool.formula.add(*(-lit for lit in assumptions(pool, key['q'], key['T']) if lit != TRUE))
            assert keys == {key for key in truth if contains(key, path)}
    assert accepted == truth
    with PlainGlucose() as independent:
        other = eager_pool(independent, query)
        translation = {lit: support(other, x, site) for x, site, lit in indicators.values()}
        translation.update({-lit: -other_lit for lit, other_lit in list(translation.items())})
        for path in dropped:
            guard()
            assert not independent.solve(assumptions=[translation[lit] for lit in path])
            assert not any(contains(key, path) for key in truth)
    return dict(legal_keys=enumerated, projected_keys=len(truth),
                independently_unsat=len(dropped), root_indicators=len(root),
                terminal_cubes=len(terminal), **stats)


if __name__ == '__main__':
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    name, stop = sys.argv[1:]
    output = Path(name)
    restrict_worker([output, output.with_suffix('.json.tmp')])
    results = {label: check(query, float(stop)) for label, query in cases()}
    assert sum(r.get('partitions_depth_1', 0) for r in results.values()) > 0
    write(output, dict(status='PASS', cases=results))
