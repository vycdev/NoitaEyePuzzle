"""Validate tiny restarts and independently spot-check reconstructed refutations."""
from collections import Counter
import ctypes
from pathlib import Path
import sys
from threading import Timer

from cb1654_worker import child_lookahead, partition
from cg1426_pool import ProjectedModel
from ck1571_transport import CheckedCadical
from cr1657_frontier import audit, reconstruct, record
from cu1651_checks import PlainGlucose, cases
from cu1651_worker import eager_pool, lookahead, support
from fm1577_common import awake, read, replay, write
from fm1577_encoding import assumptions
from ls1649_checks import layout
from sc1409_replay_sat import TRUE
from sc1409_sat import FixedValues, SEED
from sm1645_checks import enumerate_sat, finite, fingerprint
from sm1645_prefix import key_projection, restrict_worker

PROBE_CAP = 20
STRATA = {(0, 'propagation'): 18, (1, 'propagation'): 18,
          (0, 'conflicts'): 2, (1, 'conflicts'): 2}


def configure(solver, query):
    solver.configure({'seed': SEED})
    pool = eager_pool(solver, query)
    solver.set_phases(pool.formula.phases)
    return pool


def tiny_case(label, query, stop, path):
    def guard():
        assert awake() < stop, 'Tiny check ran out of time'

    groups, opened, closed, witnesses = [], {}, [], []

    def add_group(parent, prefix, plan, surviving, dropped, probes):
        group = len(groups)
        leaves = 1 << len(plan)
        counts = leaves-len(surviving)
        groups.append(dict(id=group, parent_group=parent, parent_cube=prefix,
                           depth=0 if parent is None else groups[parent]['depth']+1,
                           leaves=leaves, split_variables=plan, refuted=counts,
                           unit_refuted=counts, solved=0, children=[],
                           unit_probes=probes, refuted_prefixes=len(dropped)))
        if parent is not None:
            groups[parent]['children'].append(group)
            del opened[prefix]
        opened.update((p, record(group, p, 'open')) for p in surviving)
        closed.extend(record(group, p, 'propagation') for p in dropped)

    def enumerate_cube(solver, pool, cube):
        found = set()
        values = ProjectedModel(FixedValues(solver))
        while solver.solve(assumptions=list(cube)):
            guard()
            key = key_projection(pool, values)
            assert all(lit in values for lit in cube)
            assert replay(query, key | dict(plaintext=query['crib']), 'W4') == len(query['crib'])
            projected = fingerprint(key)
            assert projected not in found
            found.add(projected)
            pool.formula.add(*(-lit for lit in assumptions(pool, key['q'], key['T']) if lit != TRUE))
        return found

    before = set()
    with CheckedCadical() as solver:
        pool = configure(solver, query)
        plan, _ = lookahead(solver, pool) if solver.propagate()[0] else ([], {})
        if plan:
            add_group(None, (), plan, *partition(solver, (), plan, guard))
        else:
            # The contradiction case has no root indicators. Interrupt it before
            # classifying its single empty cube, so the restart actually checks it.
            add_group(None, (), [], [()], [], 0)
        for cube, row in list(opened.items()):
            if not plan:
                break
            more, consistent = child_lookahead(solver, pool, cube, guard)
            assert consistent
            if more:
                add_group(row['group'], cube, more, *partition(solver, cube, more, guard))
                break
        if len(opened) > 1:
            cube, row = next(iter(opened.items()))
            before = enumerate_cube(solver, pool, cube)
            del opened[cube]
            group = groups[row['group']]
            if before:
                group['solved'] += 1
                witnesses.append(record(row['group'], cube, 'enumerated'))
            else:
                group['refuted'] += 1
                group['refuted_prefixes'] += 1
                closed.append(record(row['group'], cube, 'enumerated_unsat'))

    snapshot = dict(status='INTERRUPTED', groups=groups, levels=[],
                    closed_assignments=closed, witness_assignments=witnesses,
                    open_assignments=list(opened.values()),
                    completed_keys=[[list(q), [list(t) for t in rows]] for q, rows in sorted(before)])
    write(path, snapshot)
    saved = read(path)
    pending, roots, depths = audit(saved)
    assert pending
    preexisting = {fingerprint(dict(q=q, T=t)) for q, t in saved['completed_keys']}
    resumed = set()
    with CheckedCadical() as solver:
        pool = configure(solver, query)
        for _, cube in pending:
            found = enumerate_cube(solver, pool, cube)
            assert not resumed.intersection(found)
            resumed.update(found)
    truth, count = finite(layout(query))
    eager, _ = enumerate_sat(query, False)
    assert preexisting.isdisjoint(resumed) and preexisting | resumed == eager == truth, label
    return dict(legal_keys=count, projected_keys=len(truth), pre_interrupt=len(preexisting),
                resumed=len(resumed), open_cubes=len(pending), roots=roots, depths=depths)


def spot_check(packet, frontier, stop, publish):
    groups = frontier['groups']
    strata = {category: [] for category in STRATA}
    for row in frontier['closed_assignments']:
        category = groups[row['group']]['depth'], row['method']
        if category in strata and (row['method'] != 'conflicts' or row['budget'] == 2048):
            strata[category].append(row)
    # Evenly spaced within each stratum, fixed before the independent queries.
    sample = [rows[(2*i+1)*len(rows)//(2*STRATA[category])]
              for category, rows in strata.items() for i in range(STRATA[category])]
    assert all(len(rows) >= STRATA[category] for category, rows in strata.items())
    results = []
    with PlainGlucose() as solver:
        pool = eager_pool(solver, packet)
        lookup = {}
        for group in groups:
            for row in group['split_variables']:
                prior = row['literal']
                now = support(pool, row['letter'], row['site'])
                assert lookup.setdefault(prior, now) == now
                assert lookup.setdefault(-prior, -now) == -now
        for row in sample:
            assert awake() < stop-PROBE_CAP, 'Glucose dispatch lacks a full probe window'
            start = awake()
            # The idle timer only interrupts the single native search. Glucose
            # releases the Python GIL in the interruptible solve.
            timer = Timer(PROBE_CAP, solver.interrupt)
            timer.start()
            try:
                found = solver.solve_limited(assumptions=[lookup[lit] for lit in row['path']],
                                             expect_interrupt=True)
            finally:
                timer.cancel()
                timer.join()
                solver.clear_interrupt()
            outcome = 'SAT' if found is True else 'UNSAT' if found is False else 'TIMEOUT'
            results.append(row | dict(status=outcome, awake_seconds=awake()-start))
            publish(dict(status='FAIL' if outcome == 'SAT' else 'RUNNING', probes=results))
            if outcome == 'SAT':
                return dict(status='FAIL', probes=results)
    return dict(status='PASS', probes=results, outcomes=Counter(r['status'] for r in results))


if __name__ == '__main__':
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    out, stop, mode, *inputs = sys.argv[1:]
    output, stop = Path(out), float(stop)
    inputs = list(map(Path, inputs))
    allowed = [output, output.with_suffix('.json.tmp'), *inputs]
    if mode == 'tiny':
        paths = {label: output.with_name('tiny_'+label+'.json') for label, _ in cases()}
        allowed += list(paths.values()) + [p.with_suffix('.json.tmp') for p in paths.values()]
    restrict_worker(allowed)
    publish = lambda data: write(output, data)
    if mode == 'tiny':
        publish(dict(status='PASS', cases={label: tiny_case(label, query, stop, paths[label])
                                           for label, query in cases()}))
    elif mode == 'reconstruct':
        publish(reconstruct(read(inputs[0]), read(inputs[1]), stop, publish))
    elif mode == 'spot':
        publish(spot_check(read(inputs[0]), read(inputs[1]), stop, publish))
    else:
        raise ValueError(mode)
