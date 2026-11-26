"""Re-rank a fixed bank list with exact paths through supplied move rows."""
import numpy as np

from ft1578_runtime import write
from js1789_fit import Objective, packed
from jl1778_signal import SURVIVAL
from sp1788_paths import observations, pairs


def root_positions(supplied, rows):
    """Map every observation's local deck coordinates to reset coordinates."""
    n = len(rows[0])
    traces = {}
    for m, body in enumerate(supplied['crib']):
        deck = np.arange(n, dtype=np.uint8)
        for clock, x in enumerate(body):
            traces[m, clock] = deck
            deck = deck[(np.asarray(rows[x]) + 1) % n]
    return traces


def fixed_row_scores(supplied, obj, banks, rows):
    """Preserve the pair term, horizon and hazard, with row confidence fixed to one."""
    obs = observations(supplied)
    # The frozen path iterator and this observation order have identical pair order.
    from itertools import combinations
    from jl1778_signal import shared_depth
    from sp1788_paths import HORIZON

    depths = [[shared_depth(a, b) for b in supplied['crib']] for a in supplied['crib']]
    endpoints = [(m, t, k, u) for (m, t, _, _), (k, u, _, _) in combinations(obs, 2)
                 if t + u - 2 * min(t, u, depths[m][k]) <= HORIZON]
    assert len(endpoints) == len(obj.paths)
    traces = root_positions(supplied, rows)
    delta = np.zeros(len(banks))
    mismatches = np.zeros(len(banks), dtype=np.int64)
    for first in range(0, len(endpoints), 128):
        block = list(zip(obj.paths[first:first+128], endpoints[first:first+128], strict=True))
        take = [(p, e) for p, e in block if p[-1]]
        if not take:
            continue
        x = [obj.index[p[0]] for p, _ in take]
        y = [obj.index[p[1]] for p, _ in take]
        t = np.array([e[1] for _, e in take], dtype=np.int16)
        u = np.array([e[3] for _, e in take], dtype=np.int16)
        start, end = banks[:, x], banks[:, y]
        pure = (start.astype(np.int16) + t - end - u) % obj.n == 0
        columns = np.arange(len(take))
        left = np.stack([traces[e[:2]] for _, e in take])[columns, start]
        right = np.stack([traces[e[2:]] for _, e in take])[columns, end]
        through = left == right
        equal = np.asarray([p[4] for p, _ in take])
        survival = SURVIVAL ** np.array([len(p[-1]) for p, _ in take])
        hazard = (1 - survival) / obj.n
        match = np.log(np.where(equal, hazard + survival, 1 - hazard - survival))
        miss = np.log(np.where(equal, hazard, 1 - hazard))
        delta += ((through.astype(np.int8) - pure) * (match - miss)).sum(axis=1)
        mismatches += (through != equal).sum(axis=1)
    return delta, mismatches


def ranks(banks, scores, true, disputed, violations=None):
    order = sorted(range(len(banks) - 1), key=lambda i: (-round(float(scores[i]), 10), bytes(banks[i])))
    target = (-round(float(scores[-1]), 10), bytes(true))
    return dict(true_bank_rank=1 + sum((-round(float(scores[i]), 10), bytes(banks[i])) < target
                                      for i in order),
                true_bank_retained=any(np.array_equal(banks[i], true) for i in order),
                coordinate_rank=next((j for j, i in enumerate(order, 1)
                                      if banks[i, disputed] == true[disputed]), None),
                true_score=float(scores[-1]), top_score=float(scores[order[0]]),
                top_coordinate=int(banks[order[0], disputed]),
                true_violations=int(violations[-1]) if violations is not None else None,
                minimum_violations=int(violations[:-1].min()) if violations is not None else None,
                best_violation_rank=(1 + int((violations[:-1] < violations[-1]).sum())
                                     if violations is not None else None))


def rescore(data, output, library):
    from ft1578_runtime import read

    ranked = read(data['banks'])
    sites = data['sites']
    true = [sites[x] for x in ranked['used']]
    disputed = ranked['used'].index(data['disputed'])
    banks = packed([row[0] for row in ranked['banks']] + [true])
    objective = Objective(data['supplied'], library)
    try:
        hard, pair = objective.pair(banks)
        assert not hard.any()
        baseline = np.asarray([row[3] for row in ranked['banks']] +
                              [float(pair[-1] + objective.path(banks[-1:])[0])])
        scores = dict(frozen=ranks(banks, baseline, true, disputed))
        for label, rows in data['rows'].items():
            correction, violations = fixed_row_scores(data['supplied'], objective, banks, rows)
            scores[label] = ranks(banks, pair + correction, true, disputed, violations)
        write(output, dict(status='FINISHED', retained=len(banks)-1, scores=scores))
    finally:
        objective.close()
