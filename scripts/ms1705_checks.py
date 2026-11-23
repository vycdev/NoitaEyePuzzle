"""Literal tiny checks for the practice proposal and its new bridge path."""

from itertools import permutations, product
from random import Random

import numpy as np

from cl1466_engine import LayoutCase
from fm1577_common import encrypt
from he1699_engine import ASSETS
from ms1705_moves import (archived, archived_scope, bridge_layout, bridge_step, prefix_assignment,
                          reset_weights, smooth_start)
from wt1694_checks import literal_moves


def literal_bridge(n, phases, paths, avoidance):
    counts = np.zeros_like(phases)
    losses = []
    paths_evaluated = 0
    for letters, start, stop, excluded in paths:
        weighted = []
        for inside in product(range(n), repeat=len(letters) - 1):
            path = (start, *inside, stop)
            weight = avoidance ** sum(x == y for x, y in zip(inside, excluded, strict=True))
            for x, old, new in zip(letters, path[:-1], path[1:], strict=True):
                weight *= phases[x, new, old]
            weighted.append((path, weight))
        likelihood = sum(w for _, w in weighted)
        losses.append(-np.log(likelihood))
        paths_evaluated += len(weighted)
        for path, weight in weighted:
            for x, old, new in zip(letters, path[:-1], path[1:], strict=True):
                counts[x, new, old] += weight / likelihood
    return counts, float(np.mean(losses)), paths_evaluated


def literal_reset(n, p, readers, phases, avoidance):
    scores = np.zeros((n, n))
    for text, cipher in zip(p["crib"], p["ciphertext"], strict=True):
        for glyph in range(n):
            first = cipher.index(glyph) if glyph in cipher else len(cipher)
            weights = np.ones(n)
            if first < len(cipher):
                weights = np.eye(n)[readers[text[first]]]
            for time in range(first - 1, -1, -1):
                if time < len(cipher) - 1:
                    weights = weights @ phases[text[time]]
                weights[readers[text[time]]] *= avoidance
            scores[glyph] += np.log(np.maximum(weights / weights.max(), 1e-7))
    return scores


def tiny():
    archived.BINARY = ASSETS / "rank.dylib"
    rng = Random(1705007)
    tests = []
    for n in (7, 9, 11):
        a = 3
        readers = [n * x // a for x in range(a)]
        choices = [list(literal_moves(n, letter, readers)) for letter in range(a)]
        rows = [rng.choice(bank) for bank in choices]
        q = rng.sample(range(n), n)
        text = [[rng.randrange(a) for _ in range(8)] for _ in range(3)]
        cipher = encrypt(text, q, rows, readers)
        case = LayoutCase(n, a, {}, {0: rows[0]}, cipher, text, "-", "-", readers)
        p = archived.adapt(case)
        paths, groups = bridge_layout(p, readers, 4)
        phases, _, _ = archived_scope(case)["initialise"](p, n)
        actual, loss = bridge_step(n, phases, paths, groups, .2)
        expected, want_loss, paths_evaluated = literal_bridge(n, phases, paths, .2)
        assert np.allclose(actual, expected, atol=2e-12) and abs(loss - want_loss) < 2e-12
        np.testing.assert_allclose(reset_weights(p, readers, phases, .2),
                                   literal_reset(n, p, readers, phases, .2), atol=2e-12)
        # Restrict all but three names and compare every remaining permutation.
        free = rng.sample(range(n), 3)
        mask = np.eye(n)[q].T.astype(bool)
        mask[np.ix_([q[x] for x in free], free)] = True
        others = rows.copy()
        others[1] = rng.choice(choices[1])
        guessed, score = prefix_assignment(p, readers, others, mask)
        scores = []
        for values in permutations([q[x] for x in free]):
            reset = q.copy()
            for x, glyph in zip(free, values, strict=True):
                reset[x] = glyph
            enc = encrypt(text, reset, others, readers)
            scores.append(sum(x == y for left, right in zip(enc, cipher, strict=True)
                              for x, y in zip(left, right, strict=True)))
        assert score == max(scores) and all(mask[g, x] for x, g in enumerate(guessed))
        n1 = (1 << n) - 1
        root = dict(root_complete=True, root_consistent=True,
                    root_domains=[n1] * (n * a) + [n1 if x in free else 1 << g
                                                   for x, g in enumerate(q)])
        spec = dict(seed=1705007, root=True, bridge=4, bridge_prior=.8, bridge_steps=3,
                    avoidance=.2, reset_weight=1.0, early_weight=1.0, horizon=6,
                    jitter=.2, iterations=3, sparse_weight=.55)
        ranked, guessed, qmask, meta = smooth_start(case, root, spec)
        assert np.isfinite(ranked).all() and sorted(guessed) == list(range(n))
        assert all(qmask[g, x] for x, g in enumerate(guessed))
        tests.append(dict(cards=n, intervals=len(paths), literal_paths=paths_evaluated,
                          literal_reset_permutations=len(scores), bridge_loss=loss,
                          projected_starts=meta["iterations"]))
    return dict(status="PASS", seed=1705007, cases=tests)
