"""Incremental top-m move domains for the full synthetic W4 puzzle."""

from collections import defaultdict
from math import prod

from cg1426_pool import MeteredFormula, ProjectedModel, peak_rss
from cp1589_worker import solve
from fm1577_common import awake, legal, replay
from fm1577_encoding import MovePool, opening_root
from pysat.solvers import Cadical300
from sc1409_replay_sat import FALSE, TRUE
from sc1409_sat import FixedValues, SEED
from sf1683_proposal import layout
from wd1579_lazy import DEFER_KNOWN, LazyMovePool

LADDER = (2, 4, 8, 16)
LADDER_SECONDS = (95, 125, 170, 250)
ARM_SECONDS = 850
SMOOTH_SECONDS = 120
EAGER_SECONDS = 1800


class RowDomainPool(LazyMovePool):
    """Use stock eager copies, built against the union of the admissible arcs."""

    def __init__(self, solver, case, root):
        self.pending = {}
        self.eager_edges = set()
        self.deck_edges = {}
        self.port_rows = None
        self.rounds = []
        self.eager_counts = 0
        for crib, cipher in zip(case.crib, case.ciphertext, strict=True):
            known = crib.index(None) if None in crib else len(crib)
            self.eager_edges.update(tuple(cipher[:step])
                                    for step in range(1, known - DEFER_KNOWN))
        MovePool.__init__(self, MeteredFormula(solver), case, root, 'W4')
        if self.names is not None:
            for slot in range(case.n):
                self.decks[()].bits(slot)
            for edge in tuple(self.pending):
                self.copy_edge(edge)
            self.register_bits()
            assert not self.pending and not self.deferred_copies


def reduced_root(case, ranked):
    root = opening_root(case, 'W4')
    if root['status'] == 'UNSAT':
        return root, ranked
    domains = root['root_domains'].copy()
    eligible = []
    n = case.n
    for x, rows in enumerate(ranked):
        assert len({tuple(row) for row in rows}) == len(rows)
        allowed = domains[x*n:(x+1)*n]
        arcs = [0] * n
        keep = []
        for row in rows:
            assert legal(row, x, case.readers, 'W4', n)
            bits = [1 << ((old+1) % n) for old in row]
            if all(mask & bit for mask, bit in zip(allowed, bits, strict=True)):
                keep.append(row)
                arcs = [left | right for left, right in zip(arcs, bits, strict=True)]
            else:
                keep.append(None)
        if not all(arcs):
            return dict(status='UNSAT'), ranked
        domains[x*n:(x+1)*n] = arcs
        eligible.append(keep)
    return root | dict(root_domains=domains), eligible


def install_choices(pool, ranked, ladder):
    """Channel complete rows to inverse arcs and guard the smaller domains."""
    formula = pool.formula
    with formula.section('top_row_domains'):
        gates = {m: formula.fresh() for m in ladder[:-1]}
        for move, rows in zip(pool.moves, ranked, strict=True):
            selectors = [formula.fresh() if row is not None else FALSE for row in rows]
            formula.add(*selectors)
            support = defaultdict(list)
            for selector, row in zip(selectors, rows, strict=True):
                if row is None:
                    continue
                for site, old in enumerate(row):
                    arc = move.inverse[site][(old+1) % pool.n]
                    formula.add(-selector, arc)
                    support[arc].append(selector)
            for arc, options in support.items():
                if arc != TRUE:
                    formula.add(-arc, *options)
            for m, gate in gates.items():
                formula.add(-gate, *selectors[:m])
    return gates


def prepare(solver, packet, ranked, ladder):
    assert ladder and all(m > 0 for m in ladder) and list(ladder) == sorted(set(ladder))
    assert len(ranked) == packet['a']
    solver.configure({'seed': SEED})
    case = layout(packet)
    root, domains = reduced_root(case, [rows[:ladder[-1]] for rows in ranked])
    pool = RowDomainPool(solver, case, root)
    stock = pool.formula.counts()
    gates = install_choices(pool, domains, ladder) if pool.names is not None else {}
    counts = pool.formula.counts()
    solver.set_phases(pool.formula.phases)
    return pool, gates, dict(cnf=counts,
                             domain_clauses=counts['clauses']-stock['clauses'],
                             domain_variables=counts['variables']-stock['variables'])


def witness(pool, values, packet):
    key = pool.check(values)
    assert key is not None
    key['sites'] = packet['sites']
    assert replay(packet, key, 'W4') == len(packet['ciphertext'])
    return key


def search(packet, ranked, stop, publish):
    began = awake()
    with Cadical300() as solver:
        pool, gates, metrics = prepare(solver, packet, ranked, LADDER)
        metrics['build_seconds'] = awake()-began
        rounds, certificate = [], None

        def snapshot(status, current=None):
            row = dict(status=status, elapsed_seconds=awake()-began, rounds=rounds,
                       active_round=current, certificate=certificate,
                       sat=solver.accum_stats(), peak_rss_bytes=peak_rss(), **metrics)
            publish(row)
            return row

        if pool.names is None:
            return snapshot('ROOT_UNSAT')
        values = ProjectedModel(FixedValues(solver))
        snapshot('SEARCHING')
        for m, cap in zip(LADDER, LADDER_SECONDS, strict=True):
            rung_start = last = awake()
            rung_stop = min(stop-.55, rung_start + cap)
            calls, state = 0, 'TIME_CAP'
            start_conflicts = solver.accum_stats()['conflicts']
            counts = [min(m, len(row)) for row in ranked]

            def report():
                return dict(m=m, budget_seconds=cap, elapsed_seconds=awake()-rung_start,
                            calls=calls, conflicts=solver.accum_stats()['conflicts']-start_conflicts,
                            status=state, product=prod(counts))

            while awake() < rung_stop:
                result = solve(solver, pool, [gates[m]] if m in gates else [], rung_stop)
                calls += 1
                if result is False:
                    state = 'UNSAT'
                    break
                if result is True:
                    certificate = witness(pool, values, packet)
                    assert all(row in allowed[:m] for row, allowed in zip(certificate['T'], ranked,
                                                                        strict=True))
                    state = 'SAT'
                    break
                if awake()-last >= 5:
                    snapshot('SEARCHING', report())
                    last = awake()
            rounds.append(report())
            if certificate is not None:
                return snapshot('SAT')
            if awake() >= stop-.55:
                break
            snapshot('SEARCHING')
        return snapshot('DOMAINS_UNSAT' if rounds[-1]['m'] == LADDER[-1]
                        and rounds[-1]['status'] == 'UNSAT' else 'TIME_CAP')
