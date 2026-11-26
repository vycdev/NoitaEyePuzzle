"""Score synthetic reader sites with the proposed move rows held fixed."""
from collections import Counter
import sys

from fs1813_run import WORK
from ft1578_runtime import read, write


def rescore(data, output):
    from fs1811_bank import fixed_row_scores
    from fs1811_repair import conflicts, reset_groups
    from js1789_audit import fill
    from js1789_fit import Objective, packed
    from sp1788_paths import observations

    supplied, ranked, moves, rule = (data[key] for key in ('supplied', 'ranked', 'moves', 'rule'))
    used, ridges = ranked['used'], ranked['banks']
    banks = packed([row[0] for row in ridges])
    objective = Objective(supplied, WORK / 'assets/js1789.dylib')
    try:
        hard, pair = objective.pair(banks)
        assert not hard.any()
        correction, _ = fixed_row_scores(supplied, objective, banks, moves)
    finally:
        objective.close()
    scores = pair + correction
    order = sorted(range(len(banks)), key=lambda j: (-round(float(scores[j]), 10), bytes(banks[j])))
    top = order[:rule['site_pool']]
    chosen = fill(ridges[top[0]][0], used, supplied['a'])
    counts = Counter(x for body in supplied['crib'] for x in body)
    mismatch = sum(map(conflicts, reset_groups(supplied, observations(supplied), chosen, moves)))
    anchor = ranked['anchor']
    settled = [[x, chosen[x]] for j, x in enumerate(used) if x != anchor and (
        mismatch == 0 or counts[x] >= rule['frequent_emissions'] and
        all(banks[i, j] == chosen[x] for i in top))]
    assert chosen[anchor] == 0
    write(output, dict(sites=chosen, settled=settled, anchor=anchor, retained=len(order),
                       selected_historical_rank=1 + top[0], selected_score=float(scores[top[0]]),
                       historical_top_score=float(scores[0]), prefix_conflicts=mismatch,
                       ranked_subset=top))


def main(limit, phase, *args):
    if phase != 'fixed-row-rescore':
        from fs1813_worker import main as frozen
        return frozen(limit, phase, *args)

    import sh1723_guarded_worker as guard
    guard.worker.ASSETS = WORK / 'assets'
    guard.check_limit(int(limit))
    src, output = args
    rescore(read(src), output)


if __name__ == '__main__':
    main(*sys.argv[1:])
