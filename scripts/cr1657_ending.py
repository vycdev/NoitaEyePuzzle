"""Meter the pinned ending search without changing its search or C1 choices."""
import ctypes
from pathlib import Path
import sys

from fm1577_common import awake, write
import lg1603_worker as stock
from sm1645_prefix import restrict_worker


def run(output, stop, packet, prior, assets, language, metrics_path):
    stock.c1.ASSETS = assets
    restrict_worker([packet, prior, output, output.with_suffix('.json.tmp'),
                     metrics_path, metrics_path.with_suffix('.json.tmp'),
                     Path(stock.c1.GUARDS), *map(Path, stock.c1.paths(language))])
    initialize, solve = stock.initialize, stock.solve
    began, last = awake(), 0
    current = {}

    def report():
        nonlocal last
        last = awake()
        write(metrics_path, current | dict(awake_seconds=last-began))

    def metered_initialize(solver, case):
        pool = initialize(solver, case)
        current.update(initial_cnf=pool.formula.counts(), solve_calls=0,
                       maximum_refined_transition_depth=0, refinement_rounds=0,
                       model_returns=0, unsat_returns=0, deferred_returns=0,
                       initial_deferred_edges=len(pool.pending))
        report()
        return pool

    def metered_solve(solver, pool, assumptions, deadline):
        outcome = solve(solver, pool, assumptions, deadline)
        current['solve_calls'] += 1
        field = 'model_returns' if outcome is True else 'unsat_returns' if outcome is False else 'deferred_returns'
        current[field] += 1
        fresh = pool.rounds[current['refinement_rounds']:]
        if fresh:
            current['maximum_refined_transition_depth'] = max(
                current['maximum_refined_transition_depth'],
                max(position for row in fresh for _, position in row['first_mismatches']))
        current['refinement_rounds'] = len(pool.rounds)
        current.update(sat=solver.accum_stats(), remaining_deferred_edges=len(pool.pending),
                       current_cnf=pool.formula.counts())
        if outcome is False or awake()-last >= 5:
            report()
        return outcome

    stock.initialize, stock.solve = metered_initialize, metered_solve
    try:
        stock.search(packet, prior, output, stop, language)
    finally:
        report()


if __name__ == '__main__':
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    out, stop, packet, prior, assets, language, metrics = sys.argv[1:]
    run(Path(out), float(stop), Path(packet), Path(prior), Path(assets), language, Path(metrics))
