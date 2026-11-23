"""Add a move-row Hamming bound to the stock W4 practice prefix solver."""

from cg1426_pool import ProjectedModel, peak_rss
from ck1571_transport import CheckedCadical
from cu1651_worker import bounded, eager_pool
from fm1577_common import awake, replay
from fm1577_encoding import assumptions
from pysat.card import CardEnc, EncType
from sc1409_replay_sat import FALSE, TRUE
from sc1409_sat import FixedValues, SEED
from sm1645_prefix import key_projection

MAX_RADIUS = 6


def restrict_rows(pool, rows, radius):
    """A row counts once if any selected pull arc differs from the proposal."""
    assert 0 <= radius <= MAX_RADIUS
    formula = pool.formula
    indicators = []
    with formula.section('proposal_radius'):
        for move, row in zip(pool.moves, rows, strict=True):
            arcs = [move.inverse[site].get((old + 1) % pool.n, FALSE)
                    for site, old in enumerate(row)]
            if FALSE in arcs:
                indicators.append(TRUE)
                continue
            live = [arc for arc in arcs if arc != TRUE]
            if not live:
                indicators.append(FALSE)
                continue
            changed = formula.fresh()
            for arc in live:
                formula.add(changed, arc)
            formula.add(-changed, *(-arc for arc in live))
            indicators.append(changed)
        remaining = radius - indicators.count(TRUE)
        live = [indicator for indicator in indicators if abs(indicator) != TRUE]
        if remaining < 0:
            formula.add()
        elif remaining < len(live):
            counter = CardEnc.atmost(live, bound=remaining, top_id=formula.variables,
                                     encoding=EncType.seqcounter)
            formula.by_family[formula.family]['variables'] += max(0, counter.nv - formula.variables)
            formula.variables = max(counter.nv, formula.variables)
            for clause in counter.clauses:
                formula.add(*clause)
    return indicators


def prepare(solver, packet, key, radius):
    solver.configure({'seed': SEED})
    pool = eager_pool(solver, packet)
    base = pool.formula.counts()
    indicators = []
    if pool.names is not None:
        indicators = restrict_rows(pool, key['T'], radius)
        preferred = {lit for lit in assumptions(pool, key['q'], key['T']) if abs(lit) != TRUE}
        preferred.update(-lit for lit in indicators if abs(lit) != TRUE)
        overridden = {abs(lit) for lit in preferred}
        solver.set_phases([lit for lit in pool.formula.phases if abs(lit) not in overridden]
                          + sorted(preferred, key=abs))
    counts = pool.formula.counts()
    metrics = dict(stock_cnf=base, restricted_cnf=counts,
                   added_cnf={k: counts[k] - base[k] for k in base},
                   forced_changed=indicators.count(TRUE), forced_same=indicators.count(FALSE))
    return pool, indicators, metrics


def search(packet, key, radius, stop, publish, build_only=False):
    began = awake()
    with CheckedCadical() as solver:
        pool, _, metrics = prepare(solver, packet, key, radius)
        metrics['build_seconds'] = awake()-began
        calls, certificate = 0, None

        def snapshot(status):
            row = dict(status=status, elapsed_seconds=awake()-began, **metrics,
                       calls=calls, sat=solver.accum_stats(), peak_rss_bytes=peak_rss(),
                       certificate=certificate)
            publish(row)
            return row

        if build_only:
            assert pool.names is not None
            return snapshot('BUILT')
        if pool.names is None:
            return snapshot('RADIUS_UNSAT')
        values = ProjectedModel(FixedValues(solver))
        last = awake()
        snapshot('SEARCHING')
        while awake() < stop-.55:
            result = bounded(solver, pool, (), 240)
            calls += 1
            if result is False:
                return snapshot('RADIUS_UNSAT')
            if result is True:
                candidate = key_projection(pool, values)
                assert sum(left != right for left, right in zip(candidate['T'], key['T'],
                                                               strict=True)) <= radius
                candidate.update(plaintext=packet['crib'], sites=packet['sites'])
                assert replay(packet, candidate, 'W4') == len(packet['crib'])
                certificate = candidate
                return snapshot('SAT')
            if awake()-last >= 5:
                last = awake()
                snapshot('SEARCHING')
        return snapshot('TIME_CAP')
