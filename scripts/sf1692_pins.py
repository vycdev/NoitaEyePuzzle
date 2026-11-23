"""Add releasable frequent-letter pins to the 1689 puzzle solver."""

from collections import Counter

from cg1426_pool import ProjectedModel, peak_rss
from cg1689_sat import LEVELS, ROUND_LIMIT, active_gates, next_cutoffs, prepare
from cp1589_worker import solve
from fm1577_common import awake
from pysat.solvers import Cadical300
from sc1409_replay_sat import FALSE
from sc1409_sat import FixedValues
from tr1687_sat import witness


def frequent_rows(crib, k):
    counts = Counter(letter for body in crib for letter in body if letter is not None)
    return sorted(counts, key=lambda letter: (-counts[letter], letter))[:k]


def prepare_pins(solver, packet, rankings, pinned_rows):
    pool, gates, build = prepare(solver, packet, rankings)
    pins = {}
    if pool.names is not None:
        with pool.formula.section('frequent_row_pins'):
            for row in pinned_rows:
                gate = pool.formula.fresh()
                for site, old in enumerate(rankings[row][0]):
                    arc = pool.moves[row].inverse[site].get((old + 1) % pool.n, FALSE)
                    pool.formula.add(-gate, arc)
                pins[gate] = row
        build['cnf'] = pool.formula.counts()
    return pool, gates, pins, build


def release(cutoffs, pins, failed, cuts):
    core_pins = [gate for gate in failed if gate in pins]
    core_rows = sorted(cuts[gate] for gate in failed if gate in cuts)
    if core_pins:
        remaining = {gate: row for gate, row in pins.items() if gate not in core_pins}
        return cutoffs, remaining, sorted(pins[gate] for gate in core_pins), core_rows
    return next_cutoffs(cutoffs, core_rows), pins, [], core_rows


def search(packet, rankings, k, deadline, publish):
    began = awake()
    pinned = frequent_rows(packet['crib'], k)
    cutoffs = [LEVELS[0]] * packet['a']
    rounds, certificate, build, pins = [], None, {}, {}
    with Cadical300() as solver:
        def snapshot(status, active_round=None):
            stamp = awake()
            row = dict(status=status, elapsed_seconds=stamp - began, snapshot_awake=stamp,
                       rounds=rounds, active_round=active_round, final_m=cutoffs,
                       pins_initial=pinned, pins_remaining=list(pins.values()),
                       certificate=certificate, sat=solver.accum_stats(),
                       peak_rss_bytes=peak_rss(), **build)
            publish(row)
            return row

        snapshot('BUILDING')
        pool, gates, pins, build = prepare_pins(solver, packet, rankings, pinned)
        build['build_seconds'] = awake() - began
        if pool.names is None:
            return snapshot('UNSAT')

        values = ProjectedModel(FixedValues(solver))
        for number in range(1, ROUND_LIMIT + len(pinned) + 1):
            start = last = awake()
            cuts = active_gates(gates, cutoffs)
            active = [*pins, *cuts]
            calls, conflicts = 0, solver.accum_stats()['conflicts']
            before, pins_before = cutoffs, list(pins.values())

            def report(status, core_rows=None, dropped=None):
                return dict(round=number, status=status, m_before=before, m_after=cutoffs,
                            pins_before=pins_before, pins_after=list(pins.values()),
                            core_rows=core_rows, pins_dropped=dropped, calls=calls,
                            elapsed_seconds=awake() - start,
                            conflicts=solver.accum_stats()['conflicts'] - conflicts)

            snapshot('SEARCHING', report('SEARCHING'))
            while awake() < deadline - 0.55:
                result = solve(solver, pool, active, deadline)
                calls += 1
                if result is False:
                    failed = solver.get_core() or []
                    assert set(failed).issubset(active)
                    cutoffs, pins, dropped, core_rows = release(cutoffs, pins, failed, cuts)
                    rounds.append(report('UNSAT', core_rows, dropped))
                    if not failed:
                        return snapshot('UNSAT')
                    snapshot('SEARCHING')
                    break
                if result is True:
                    key = witness(pool, values, packet)
                    assert all(m is None or row in entries[:m] for row, entries, m in
                               zip(key['T'], rankings, cutoffs, strict=True))
                    assert all(key['T'][row] == rankings[row][0] for row in pins.values())
                    if awake() >= deadline:
                        rounds.append(report('TIME_CAP'))
                        return snapshot('TIME_CAP')
                    certificate = key
                    rounds.append(report('SAT'))
                    return snapshot('SAT')
                if awake() - last >= 4:
                    snapshot('SEARCHING', report('SEARCHING'))
                    last = awake()
            else:
                rounds.append(report('TIME_CAP'))
                return snapshot('TIME_CAP')
        return snapshot('ROUND_CAP')
