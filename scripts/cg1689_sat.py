"""Guard independent top-ranked cuts on the unchanged eager W4 puzzle formula."""

from cg1426_pool import ProjectedModel, peak_rss
from cp1589_worker import solve
from fm1577_common import awake
from fm1577_encoding import opening_root
from pysat.solvers import Cadical300
from sc1409_replay_sat import FALSE, TRUE
from sc1409_sat import FixedValues, SEED
from sf1683_proposal import layout
from tr1687_sat import RowDomainPool, witness

LEVELS = (2, 8, 32, 128, None)
ROUND_LIMIT = 27 * (len(LEVELS) - 1) + 1


def cut_gates(pool, rankings):
    gates = []
    n, formula = pool.n, pool.formula
    with formula.section('row_cut_assumptions'):
        for move, ranking in zip(pool.moves, rankings, strict=True):
            # Preserve rank indices even when a complete move conflicts with
            # a pinned arc. Only the base formula constrains unrestricted rows.
            entries = []
            for row in ranking[:LEVELS[-2]]:
                arcs = [move.inverse[site].get((old + 1) % n, FALSE)
                        for site, old in enumerate(row)]
                selector = FALSE
                if FALSE not in arcs:
                    selector = formula.fresh()
                    for arc in arcs:
                        formula.add(-selector, arc)
                entries.append((selector, arcs))

            thresholds = {}
            for m in LEVELS[:-1]:
                gate = thresholds[m] = formula.fresh()
                formula.add(-gate, *(selector for selector, _ in entries[:m]))
                # The guarded arc union exposes common restrictions directly
                # to propagation, even before the complete move is selected.
                option_arcs = [arcs for selector, arcs in entries[:m] if selector != FALSE]
                if option_arcs:
                    for options in zip(*option_arcs, strict=True):
                        formula.add(-gate, *sorted(set(options)))
            gates.append(thresholds)
    return gates


def prepare(solver, packet, rankings):
    assert len(rankings) == packet['a']
    solver.configure({'seed': SEED})
    case = layout(packet)
    pool = RowDomainPool(solver, case, opening_root(case, 'W4'))
    base = pool.formula.counts()
    gates = cut_gates(pool, rankings) if pool.names is not None else []
    solver.set_phases(pool.formula.phases)
    return pool, gates, dict(base_cnf=base, cnf=pool.formula.counts())


def active_gates(gates, cutoffs):
    return {by_cut[m]: x for x, (by_cut, m) in enumerate(zip(gates, cutoffs, strict=True))
            if m is not None}


def next_cutoffs(cutoffs, core_rows):
    widened = cutoffs.copy()
    for row in core_rows:
        widened[row] = LEVELS[LEVELS.index(cutoffs[row]) + 1]
    return widened


def search(packet, rankings, deadline, publish):
    began = awake()
    cutoffs = [LEVELS[0]] * packet['a']
    rounds, certificate, build = [], None, {}
    with Cadical300() as solver:

        def snapshot(status, active_round=None):
            stamp = awake()
            row = dict(status=status, elapsed_seconds=stamp - began, snapshot_awake=stamp, rounds=rounds,
                       active_round=active_round, final_m=cutoffs, certificate=certificate,
                       sat=solver.accum_stats(), peak_rss_bytes=peak_rss(), **build)
            publish(row)
            return row

        snapshot('BUILDING')
        pool, gates, build = prepare(solver, packet, rankings)
        build['build_seconds'] = awake() - began
        if pool.names is None:
            rounds.append(dict(round=1, m_before=cutoffs, core_rows=[], m_after=cutoffs,
                               status='UNSAT', calls=0, elapsed_seconds=0))
            return snapshot('UNSAT')

        values = ProjectedModel(FixedValues(solver))
        for number in range(1, ROUND_LIMIT + 1):
            start = last = awake()
            active = active_gates(gates, cutoffs)
            calls, conflicts = 0, solver.accum_stats()['conflicts']
            before = cutoffs

            def report(status, core=None):
                return dict(round=number, status=status, m_before=before, m_after=cutoffs,
                            core_rows=core, calls=calls, elapsed_seconds=awake() - start,
                            conflicts=solver.accum_stats()['conflicts'] - conflicts)

            snapshot('SEARCHING', report('SEARCHING'))
            while awake() < deadline - 0.55:
                result = solve(solver, pool, list(active), deadline)
                calls += 1
                if result is False:
                    core = sorted(active[lit] for lit in solver.get_core() or [])
                    cutoffs = next_cutoffs(cutoffs, core)
                    rounds.append(report('UNSAT', core))
                    if not core:
                        return snapshot('UNSAT')
                    snapshot('SEARCHING')
                    break
                if result is True:
                    key = witness(pool, values, packet)
                    assert all(m is None or row in entries[:m] for row, entries, m in
                               zip(key['T'], rankings, cutoffs, strict=True))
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
