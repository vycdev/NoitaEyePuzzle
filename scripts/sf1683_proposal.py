"""Adapt the 1266 practice-puzzle smoother to the complete W4 move menu."""

from itertools import combinations, permutations
import math
from random import Random

import numpy as np
from scipy.optimize import linear_sum_assignment

from fm1577_common import awake, draw_row, encrypt, legal
from fm1577_encoding import opening_root
from cl1466_engine import LayoutCase

SEED = 1283
ITERATIONS = 480
SMOOTH_SECONDS = 120


def layout(packet):
    return LayoutCase(**(packet | {field: dict(packet[field]) for field in ('names', 'moves')}))


def sinkhorn(values, iterations, mask=None):
    balanced = np.maximum(values, 1e-250)
    if mask is not None:
        balanced *= mask
    for _ in range(iterations):
        balanced /= np.maximum(balanced.sum(axis=1, keepdims=True), 1e-250)
        balanced /= np.maximum(balanced.sum(axis=0, keepdims=True), 1e-250)
    return balanced


def evidence(values, glyph, site):
    current = values.copy()
    current[glyph] *= 1e-4
    current[:, site] *= 1e-4
    current[glyph, site] = values[glyph, site]
    return sinkhorn(current, 5)


def w4_menu(n):
    for width in range(2, min(4, n) + 1):
        supports = np.array(list(combinations(range(n), width)), dtype=np.intp)
        orders = np.array([order for order in permutations(range(width))
                           if all(i != j for i, j in enumerate(order))], dtype=np.intp)
        yield supports, supports[:, orders]


def project(rows, names, packet, move_mask=None, name_mask=None):
    """Maximum log weight per legal W4 row, then a reset-name assignment."""
    n = packet['n']
    identity = np.arange(n)
    menu = list(w4_menu(n))
    weights = np.log(np.maximum(rows, 1e-250))
    result = []
    for x, weight in enumerate(weights):
        diagonal = weight.diagonal()
        diag_allowed = (move_mask[x].diagonal() if move_mask is not None
                        else np.ones(n, dtype=bool))
        best_score, best = (0. if diag_allowed.all() else -np.inf), identity.copy()
        for sites, images in menu:
            scores = (weight[sites[:, None, :], images] - diagonal[sites][:, None, :]).sum(axis=2)
            if move_mask is not None:
                allowed = move_mask[x, sites[:, None, :], images].all(axis=2)
                allowed &= ((~diag_allowed[sites]).sum(axis=1) == (~diag_allowed).sum())[:, None]
                scores[~allowed] = -np.inf
            support, order = np.unravel_index(scores.argmax(), scores.shape)
            if scores[support, order] > best_score:
                best_score, best = scores[support, order], identity.copy()
                best[sites[support]] = images[support, order]
        if not np.isfinite(best_score):
            raise ValueError(f'Supplied crop facts have no W4 row for letter {x}')
        result.append(best.tolist())

    costs = -np.log(np.maximum(names, 1e-250))
    if name_mask is not None:
        costs[~name_mask] = np.inf
    _, q = linear_sum_assignment(costs.T)
    key = dict(T=result, q=q.tolist(), sites=packet['sites'])
    assert all(legal(row, x, packet['sites'], 'W4', n) for x, row in enumerate(result))
    assert all(key['q'][s] == y for s, y in packet['names'])
    assert all(result[x] == row for x, row in packet['moves'])
    return key


def smooth_step(packet, moves, reset, fixed, stop):
    """The 1266 forward/backward update, with W4 readers and fixed rows."""
    n = packet['n']
    sites = packet['sites']
    counts, names = np.zeros_like(moves), np.zeros_like(reset)
    loss, total = 0., 0
    for text, cipher in zip(packet['crib'], packet['ciphertext'], strict=True):
        if awake() >= stop:
            return None
        length = len(text)
        assert length > 0 and None not in text
        forward = np.empty((length, n, n))
        loss -= math.log(max(float(reset[cipher[0], sites[text[0]]]), 1e-250))
        forward[0] = evidence(reset, cipher[0], sites[text[0]])
        total += length
        for t in range(1, length):
            x = text[t - 1]
            old = forward[t - 1]
            before = old[:, fixed[x]] if x in fixed else old @ moves[x].T
            loss -= math.log(max(float(before[cipher[t], sites[text[t]]]), 1e-250))
            forward[t] = evidence(before, cipher[t], sites[text[t]])
        backward = np.ones((n, n))
        for t in range(length - 1, 0, -1):
            x, glyph, site = text[t - 1], cipher[t], sites[text[t]]
            weights = backward.copy()
            weights[glyph] *= 1e-4
            weights[:, site] *= 1e-4
            weights[glyph, site] = backward[glyph, site]
            weights /= np.maximum(weights.max(axis=1, keepdims=True), 1e-250)
            if x not in fixed:
                old = forward[t - 1]
                normalizer = np.maximum(((old @ moves[x].T) * weights).sum(axis=1), 1e-250)
                counts[x] += moves[x] * ((weights / normalizer[:, None]).T @ old)
            backward = weights[:, np.argsort(fixed[x])] if x in fixed else weights @ moves[x]
            backward /= np.maximum(backward.max(axis=1, keepdims=True), 1e-250)
        first = forward[0] * backward
        names += first / np.maximum(first.sum(axis=1, keepdims=True), 1e-250)
    return counts, names, loss / total


def smooth(packet, stop):
    began = awake()
    n, a, sites = packet['n'], packet['a'], packet['sites']
    fixed = {x: (np.asarray(row) + 1) % n for x, row in packet['moves']}
    identity = np.arange(n)
    advance = (identity + 1) % n
    root = opening_root(layout(packet), 'W4')
    if root['status'] != 'ROOT_COMPLETE':
        raise ValueError('Contradictory supplied crop')
    domains = np.array(root['root_domains'][:(a + 1)*n], dtype=np.uint64).reshape(a + 1, n)
    allowed = (domains[:, :, None] & (np.uint64(1) << identity.astype(np.uint64))) != 0
    move_mask, name_mask = allowed[:a], allowed[a].T
    scores = np.zeros((n, n))
    for text, cipher in zip(packet['crib'], packet['ciphertext'], strict=True):
        deck, unfixed = identity.copy(), 0
        for x, glyph in zip(text, cipher, strict=True):
            scores[glyph, deck[sites[x]]] += math.exp(-4 * unfixed / n)
            if x not in fixed:
                unfixed += 1
            deck = deck[fixed.get(x, advance)]
    boot = sinkhorn(np.exp(np.minimum(scores * 5, 60)), 100, name_mask)
    prior = np.full((n, n), .02 / (n - 1))
    prior[identity, advance] = .4
    initial = np.full((n, n), 4 / (n * (n - 1)))
    initial[identity, advance] = 1 - 4 / n if n > 4 else .25
    unknown = sorted(set(range(a)) - fixed.keys())
    best, passes = None, []
    for restart in range(3):
        rng = np.random.default_rng(SEED + restart)
        moves = np.array([np.eye(n)[fixed[x]] if x in fixed else
                          sinkhorn(initial * np.exp(rng.normal(0, .15, (n, n))), 70,
                                   move_mask[x]) for x in range(a)])
        reset = boot.copy() if restart == 0 else sinkhorn(
            boot ** (.7 if restart == 1 else 1.4), 40, name_mask)
        for iteration in range(ITERATIONS // 3):
            observed = smooth_step(packet, moves, reset, fixed, stop)
            if observed is None:
                break
            counts, names, loss = observed
            passes.append(dict(restart=restart, iteration=iteration, loss=loss))
            if best is None or loss < best[0]:
                best = loss, moves.copy(), reset.copy()
            temperature = max(.7, 1.25 - .55 * iteration / 50)
            for x in unknown:
                target = sinkhorn((counts[x] + prior) ** (1 / temperature), 20, move_mask[x])
                moves[x] = sinkhorn(.45 * moves[x] + .55 * target, 12, move_mask[x])
            target = sinkhorn((names + 1e-4) ** (1 / temperature), 30, name_mask)
            reset = sinkhorn(.5 * reset + .5 * target, 30, name_mask)
        if awake() >= stop:
            break
    if best is None:
        raise TimeoutError('Smoother did not complete its first pass')
    loss, moves, reset = best
    key = project(moves[:, :, advance], reset, packet, move_mask[:, :, advance], name_mask)
    return key, dict(awake_seconds=awake()-began, passes=len(passes), best_loss=loss,
                     restart_passes=[sum(row['restart'] == r for row in passes) for r in range(3)],
                     selection=min(passes, key=lambda row: row['loss']))


def random_key(packet, seed):
    rng = Random(seed)
    n, a = packet['n'], packet['a']
    names, fixed = dict(packet['names']), dict(packet['moves'])
    left = sorted(set(range(n)) - set(names.values()))
    rng.shuffle(left)
    values = iter(left)
    q = [names[s] if s in names else next(values) for s in range(n)]
    rows = [fixed[x] if x in fixed else draw_row(rng, n, 'W4') for x in range(a)]
    return dict(q=q, T=rows, sites=packet['sites'])


def match_counts(packet, key):
    actual = encrypt(packet['crib'], key['q'], key['T'], packet['sites'])
    return [sum(x == y for x, y in zip(found, expected, strict=True))
            for found, expected in zip(actual, packet['ciphertext'], strict=True)]
