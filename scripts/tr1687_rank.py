"""Rank full W4 move rows using the same unrounded objective as step 1683."""

from functools import lru_cache

import numpy as np

from tr1687_smoother import w4_menu


@lru_cache(maxsize=4)
def menu(n):
    identity = np.arange(n, dtype=np.int16)
    groups = [tuple(map(np.asarray, item)) for item in w4_menu(n)]
    rows = np.broadcast_to(
        identity, (1 + sum(images.shape[0] * images.shape[1] for _, images in groups), n)
    ).copy()
    cursor = 1
    for sites, images in groups:
        count, orders, width = images.shape
        stop = cursor + count * orders
        rows[np.arange(cursor, stop)[:, None],
             np.repeat(sites, orders, axis=0)] = images.reshape(-1, width)
        cursor = stop
    return rows, groups


def scores(weights, mask):
    """Return per-row log advantage over the identity, with impossible rows masked."""
    rows, groups = menu(len(weights))
    log = np.log(np.maximum(weights, 1e-250))
    diagonal = log.diagonal()
    denied_diagonal = ~mask.diagonal()
    scores = np.empty(len(rows), dtype=np.float64)
    scores[0] = -np.inf if denied_diagonal.any() else 0.
    cursor = 1
    for sites, images in groups:
        values = (log[sites[:, None, :], images] - diagonal[sites][:, None, :]).sum(axis=2)
        allowed = mask[sites[:, None, :], images].all(axis=2)
        allowed &= (denied_diagonal[sites].sum(axis=1) == denied_diagonal.sum())[:, None]
        values[~allowed] = -np.inf
        stop = cursor + values.size
        scores[cursor:stop] = values.ravel()
        cursor = stop
    return rows, scores


def top_domains(weights, masks, m, random_seed):
    rng = np.random.default_rng(random_seed)
    smooth, random, counts = [], [], []
    for table, mask in zip(weights, masks, strict=True):
        rows, values = scores(table, mask)
        legal = np.flatnonzero(np.isfinite(values))
        ranked = legal[np.argsort(-values[legal], kind='stable')]
        smooth.append(rows[ranked[:m]].tolist())
        random.append(rows[rng.permutation(legal)[:m]].tolist())
        counts.append(len(legal))
    return dict(smoother=smooth, random=random, eligible_counts=counts)


def measure(weights, masks, original, prefix):
    used = {x for body in original['plaintext'] for x in body[:-1]}
    prefix_used = {x for body in prefix['crib'] for x in body[:-1]}
    report = []
    for x, (table, mask, planted) in enumerate(zip(weights, masks, original['T'], strict=True)):
        menu_rows, values = scores(table, mask)
        indices = np.flatnonzero((menu_rows == planted).all(axis=1))
        assert len(indices) == 1
        i = indices[0]
        assert np.isfinite(values[i]), (x, planted)
        position = 1 + np.count_nonzero(values > values[i]) + np.count_nonzero(values[:i] == values[i])
        best = int(values.argmax())
        report.append(dict(row=x, used=x in used, prefix_used=x in prefix_used,
                           rank=int(position), eligible=int(np.isfinite(values).sum()),
                           planted_score=float(values[i]), best_score=float(values[best]),
                           best_row=menu_rows[best].tolist(), planted_row=planted))
    return report
