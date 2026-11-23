"""Complete synthetic W4 practice ciphertext with the pinned ending formula."""
from collections import Counter
import ctypes
from itertools import product
from pathlib import Path
import sys

from cf1583_worker import transfer
from cg1426_pool import NativeCounts, ProjectedModel, peak_rss
from cu1651_worker import support
from fm1577_common import awake, replay, write
import lg1603_worker as stock
from pysat.solvers import Cadical300
from sc1409_replay_sat import TRUE
from sc1409_sat import FixedValues
from sm1645_prefix import restrict_worker

CUBE_DEPTH = 6
MARGIN = .55


def initialize(solver, case, eager, metrics):
    began = awake()
    pool = stock.initialize(solver, case)
    metrics.update(stock_initial_cnf=pool.formula.counts(),
                   original_deferred_edges=len(pool.pending))
    if eager:
        for edge in tuple(pool.pending):
            pool.copy_edge(edge)
        pool.register_bits()
        solver.set_phases(pool.formula.phases)
        assert not pool.pending and not pool.deferred_copies
    metrics.update(initial_cnf=pool.formula.counts(), initial_pending_edges=len(pool.pending),
                   build_awake_seconds=awake()-began)
    return pool


def support_cubes(solver, pool, stop):
    """Use the crop's most frequent letters and two-polarity propagation."""
    frequency = Counter(x for row in pool.case.crib for x in row if x is not None)
    letters = sorted(frequency, key=lambda x: (-frequency[x], x))[:4]
    ranked = []
    for letter in letters:
        for site in range(pool.n):
            if awake() >= stop-MARGIN:
                return None, None
            lit = support(pool, letter, site)
            if abs(lit) == TRUE:
                continue
            plus, positive = solver.propagate(assumptions=[lit])
            minus, negative = solver.propagate(assumptions=[-lit])
            if plus and minus and positive and negative:
                score = (1+len(positive))*(1+len(negative))
                ranked.append(dict(letter=letter, site=site, literal=lit, score=score))
    counts, plan = Counter(), []
    for row in sorted(ranked, key=lambda r: (-r['score'], -frequency[r['letter']],
                                             r['letter'], r['site'])):
        letter = row['letter']
        if counts[letter] < 3:
            counts[letter] += 1
            plan.append(row)
            if len(plan) == CUBE_DEPTH:
                break
    assert len(plan) == len({abs(r['literal']) for r in plan}) == CUBE_DEPTH
    cubes = list(product(*[(-r['literal'], r['literal']) for r in plan]))
    assert len(set(cubes)) == 1 << CUBE_DEPTH
    return plan, cubes


def key_stream(packet, case, prior, seed, stop, mode, report, projection='text'):
    """Use stock solving, key checks and blocking with the selected build order."""
    assert mode in ('eager', 'opened', 'stock-cubes')
    assert projection in ('text', 'key')
    eager = mode != 'stock-cubes'
    metrics = dict(solve_calls=0, deferred_returns=0, model_returns=0, unsat_returns=0,
                   refinements=0)
    with Cadical300() as solver:
        pool = initialize(solver, case, eager, metrics)
        fixed = FixedValues(solver)
        native, values = NativeCounts(fixed), ProjectedModel(fixed)
        last = 0

        def snapshot(force=False):
            nonlocal last
            now = awake()
            if force or now-last >= 5:
                last = now
                report(metrics | dict(sat=solver.accum_stats(), live_clauses=native.counts(),
                                      current_cnf=pool.formula.counts(),
                                      remaining_deferred_edges=len(pool.pending),
                                      refinements=len(pool.rounds), peak_rss_bytes=peak_rss()))

        snapshot(True)
        if pool.names is None:
            return 'UNSAT'
        if prior is not None:
            # As in stock, a crop key sets phases and leaves all legal keys admissible.
            solver.set_phases(list(transfer(pool, prior)))

        deadline = None if stop == float('inf') else stop
        if mode == 'opened':
            assert seed is not None
            pins = list(transfer(pool, seed))
            while awake() < stop-MARGIN:
                found = stock.solve(solver, pool, pins, deadline)
                if found is not None:
                    break
            else:
                snapshot(True)
                return 'TIME_CAP'
            assert found is True
            verified = pool.check(values)
            assert verified is not None and all(verified[k] == seed[k] for k in ('q', 'T', 'plaintext'))
            metrics['opened_seed_verified_by_eager_sat'] = True
            snapshot(True)

        def block(key):
            if projection == 'key':
                pool.formula.add(*(-lit for lit in transfer(pool, key)))
            else:
                pool.block_text(key['plaintext'])
                assert not any(pool.blocked.values())

        if seed is not None:
            yield seed
            block(seed)

        cubes = [()]
        total = 1
        if mode == 'stock-cubes':
            assert seed is None
            plan, cubes = support_cubes(solver, pool, stop)
            if cubes is None:
                snapshot(True)
                return 'TIME_CAP'
            total = len(cubes)
            metrics.update(cube_plan=plan, cubes_open=total, cube_count=total, cube_rounds=0)
            snapshot(True)

        search_start = awake()
        while cubes and awake() < stop-MARGIN:
            later = []
            for index, cube in enumerate(cubes):
                if awake() >= stop-MARGIN:
                    later.extend(cubes[index:])
                    break
                found = stock.solve(solver, pool, cube, deadline)
                metrics['solve_calls'] += 1
                outcome = ('model_returns' if found is True else 'unsat_returns'
                           if found is False else 'deferred_returns')
                metrics[outcome] += 1
                if found is True:
                    assert all(lit in values for lit in cube)
                    key = pool.check(values)
                    assert not eager or key is not None
                    if key is not None:
                        assert replay(packet, key, 'W4') == len(case.ciphertext)
                        snapshot(True)
                        yield key
                        block(key)
                if found is not False:
                    later.append(cube)
                metrics['search_awake_seconds'] = awake()-search_start
                if mode == 'stock-cubes':
                    metrics.update(cubes_open=total-metrics['unsat_returns'],
                                   cubes_refuted=metrics['unsat_returns'])
                snapshot()
            cubes = later
            if mode == 'stock-cubes':
                metrics['cube_rounds'] += 1
        snapshot(True)
        return 'TIME_CAP' if cubes else 'UNSAT'


def run(output, stop, packet, prior, assets, language, mode, metrics_path):
    stock.c1.ASSETS = assets
    restrict_worker([packet, prior, output, output.with_suffix('.json.tmp'),
                     metrics_path, metrics_path.with_suffix('.json.tmp'), Path(stock.c1.GUARDS),
                     *map(Path, stock.c1.paths(language))])
    began = awake()

    def report(fields):
        write(metrics_path, fields | dict(awake_seconds=awake()-began))

    original_stream = stock.key_stream
    if mode != 'stock':
        def stream(packet_data, case, prefix, seed, deadline):
            return key_stream(packet_data, case, prefix, seed, deadline, mode, report)

        stock.key_stream = stream
    try:
        stock.search(packet, prior, output, stop, language)
    finally:
        stock.key_stream = original_stream


if __name__ == '__main__':
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    out, stop, packet, prior, assets, language, mode, metrics = sys.argv[1:]
    run(Path(out), float(stop), Path(packet), Path(prior), Path(assets),
        language, mode, Path(metrics))
