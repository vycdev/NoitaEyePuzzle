"""Answer-free initializations for the archived joint practice-puzzle smoother."""

from collections import defaultdict
import math

import numpy as np
from scipy.optimize import linear_sum_assignment

from ft1578_runtime import awake
import wt1694_solver as archived


def archived_scope(case):
    scope = dict(np=np, math=math, linear_sum_assignment=linear_sum_assignment,
                 model_banks=lambda n, a: case.readers)
    archived.archived_functions("rx1254_soft.py", {"sinkhorn", "evidence", "initialise"}, scope)
    archived.archived_functions("nh1266_soft.py", {"hard", "anchors", "bootstrap", "joint_step"},
                                scope)
    # The archived initializer has the same floor readers for sizes in this run.
    assert (case.n, case.a) != (83, 27)
    return scope


def prefix_assignment(p, readers, rows, mask=None):
    """Best reset names for a single fixed move table and the supplied letters."""
    n = p["n"]
    counts = np.zeros((n, n), dtype=np.int64)
    pulls = (np.asarray(rows) + 1) % n
    for text, cipher in zip(p["crib"], p["ciphertext"], strict=True):
        deck = np.arange(n)
        for letter, glyph in zip(text, cipher, strict=True):
            counts[deck[readers[letter]], glyph] += 1
            deck = deck[pulls[letter]]
    costs = -counts if mask is None else np.where(mask.T, -counts, np.inf)
    slots, glyphs = linear_sum_assignment(costs)
    return glyphs, int(counts[slots, glyphs].sum())


def bridge_layout(p, readers, horizon):
    """Arrange all consecutive sightings of one glyph by elapsed path step."""
    paths = []
    for text, cipher in zip(p["crib"], p["ciphertext"], strict=True):
        seen = {}
        for end, glyph in enumerate(cipher):
            start = seen.get(glyph)
            if start is not None and end - start <= horizon:
                paths.append((np.asarray(text[start:end]), readers[text[start]],
                              readers[text[end]], np.asarray([readers[x] for x in text[start + 1:end]])))
            seen[glyph] = end
    groups = [defaultdict(list) for _ in range(horizon)]
    for index, (letters, _, _, _) in enumerate(paths):
        for depth, letter in enumerate(letters):
            groups[depth][int(letter)].append(index)
    return paths, [{x: np.asarray(indices, dtype=np.intp) for x, indices in group.items()}
                   for group in groups]


def bridge_step(n, probabilities, paths, groups, avoidance):
    """Exact single-card bridge counts for the current projected move tables."""
    counts = np.zeros_like(probabilities)
    if not paths:
        return counts, 0.0
    initial = np.asarray([path[1] for path in paths])
    target = np.asarray([path[2] for path in paths])
    lengths = np.asarray([len(path[0]) for path in paths])
    ids = np.arange(len(paths))
    f = np.zeros((len(groups) + 1, len(paths), n))
    f[0, ids, initial] = 1
    # At intermediate positions the emitted glyph is a different card.
    excluded = [([i for i, path in enumerate(paths) if len(path[0]) > d],
                 [path[3][d - 1] for path in paths if len(path[0]) > d])
                for d in range(1, len(groups) + 1)]
    for depth, layer in enumerate(groups, 1):
        for letter, indices in layer.items():
            f[depth, indices] = f[depth - 1, indices] @ probabilities[letter].T
        indices, positions = excluded[depth - 1]
        f[depth, indices, positions] *= avoidance
    weights = f[lengths, ids, target]
    # Zero-probability paths can occur in deliberately contradictory tiny controls.
    scale = 1 / np.maximum(weights, 1e-200)
    b = np.zeros((len(paths), n))
    b[ids, target] = scale
    for depth in range(len(groups), 0, -1):
        indices, positions = excluded[depth - 1]
        b[indices, positions] *= avoidance
        for letter, indices in groups[depth - 1].items():
            end = b[indices]
            counts[letter] += (end.T @ f[depth - 1, indices]) * probabilities[letter]
            b[indices] = end @ probabilities[letter]
    return counts, float(-np.log(np.maximum(weights, 1e-200)).mean())


def reset_weights(p, readers, probabilities, avoidance):
    """Use each glyph's first sighting to score its possible reset slots."""
    n = p["n"]
    log_weights = np.zeros((n, n))
    for text, cipher in zip(p["crib"], p["ciphertext"], strict=True):
        back = np.ones((n, n))
        for i in range(len(text) - 1, -1, -1):
            glyph, site = cipher[i], readers[text[i]]
            back[:, site] *= avoidance
            back[glyph, :] = 0
            back[glyph, site] = 1
            if i:
                back = back @ probabilities[text[i - 1]]
                back /= np.maximum(back.max(axis=1, keepdims=True), 1e-200)
        back /= np.maximum(back.max(axis=1, keepdims=True), 1e-200)
        log_weights += np.log(np.maximum(back, 1e-7))
    return log_weights


def soften_names(score, mask, sinkhorn):
    score = score - np.max(np.where(mask, score, -np.inf), axis=1, keepdims=True)
    return sinkhorn(np.exp(np.maximum(score, -38)), mask, 60)


def early_weights(p, readers, horizon):
    """Count emissions along the no-swap trajectory, with an early-time discount."""
    n = p["n"]
    fixed = p["fixed_actions"]
    identity = list(range(n))
    score = np.zeros((n, n))
    for text, cipher in zip(p["crib"], p["ciphertext"], strict=True):
        deck, uncertain = identity, 0
        for letter, glyph in zip(text, cipher, strict=True):
            score[glyph, deck[readers[letter]]] += math.exp(-uncertain / horizon)
            uncertain += letter not in fixed
            deck = [deck[(old + 1) % n] for old in fixed.get(letter, identity)]
    return score


def domain_masks(case, root, standard_q, standard_p):
    if root is None:
        return standard_q, standard_p
    n, a = case.n, case.a
    assert root["root_complete"] and root["root_consistent"]
    domains = root["root_domains"][:n * (a + 1)]
    mask = np.asarray([[(domain >> x) & 1 for x in range(n)] for domain in domains])
    qmask = standard_q * mask[a*n:].T
    pmask = standard_p * mask[:a*n].reshape(a, n, n)
    assert qmask.any(axis=0).all() and qmask.any(axis=1).all()
    assert pmask.any(axis=1).all() and pmask.any(axis=2).all()
    return qmask, pmask


def phase_prior(n, diagonal):
    prior = np.full((n, n), .02 / (n - 1))
    prior[np.arange(n), (np.arange(n) + 1) % n] = diagonal
    return prior


def warm_start(case, p, root, spec, scope):
    n = case.n
    sinkhorn = scope["sinkhorn"]
    pmat, unknown, pmask = scope["initialise"](p, spec["seed"])
    boot, bmeta, qmask = scope["bootstrap"](p)
    if spec["root"]:
        qmask, pmask = domain_masks(case, root, qmask, pmask)
        for x in unknown:
            pmat[x] = sinkhorn(pmat[x], pmask[x], 40)
    rng = np.random.default_rng(spec["seed"])
    bridge = spec["bridge"]
    loss = None
    if bridge:
        paths, groups = bridge_layout(p, case.readers, bridge)
        prior = phase_prior(n, spec["bridge_prior"])
        for _ in range(spec["bridge_steps"]):
            counts, loss = bridge_step(n, pmat, paths, groups, spec["avoidance"])
            for x in unknown:
                target = sinkhorn(counts[x] + prior, pmask[x], 25)
                pmat[x] = sinkhorn(.35 * pmat[x] + .65 * target, pmask[x], 12)
        sparse = spec.get("sparse_weight", 0)
        if sparse:
            moves = pmat[:, :, (np.arange(n) + 1) % n]
            menus, _ = archived.NativeRanking().rows(case, moves)
            slots = np.arange(n)
            for x in unknown:
                allowed = next((row for row in menus[x]
                                if pmask[x, slots, (np.asarray(row) + 1) % n].all()), None)
                if allowed is not None:
                    pulls = (np.asarray(allowed) + 1) % n
                    pmat[x] = sinkhorn((1 - sparse) * pmat[x] + sparse * np.eye(n)[pulls],
                                       pmask[x], 30)
        name_score = spec["reset_weight"] * reset_weights(p, case.readers, pmat, .03)
        name_score += spec["early_weight"] * early_weights(p, case.readers, spec["horizon"])
    else:
        name_score = spec["early_weight"] * early_weights(p, case.readers, spec["horizon"])
        if spec["archived_boot"]:
            name_score = np.log(np.maximum(boot, 1e-38)) * spec["archived_boot"]
    qmat = soften_names(name_score + rng.normal(0, spec["jitter"], (n, n)), qmask, sinkhorn)
    return pmat, qmat, unknown, pmask, qmask, bmeta, loss


def smooth_start(case, root, spec):
    p, scope = archived.adapt(case), archived_scope(case)
    started = awake()
    pmat, qmat, unknown, pmask, qmask, bmeta, bridge_loss = warm_start(case, p, root, spec, scope)
    first = np.argsort(scope["hard"](qmat)).tolist()
    sinkhorn = scope["sinkhorn"]
    prior = phase_prior(case.n, .4)
    best = None
    for iteration in range(spec["iterations"]):
        counts, names, loss, obs = scope["joint_step"](p, pmat, qmat, unknown, lambda: None)
        if best is None or loss < best[0]:
            best = loss, pmat.copy(), qmat.copy(), iteration
        temp = max(.7, 1.25 - .55 * iteration / 50)
        for x in unknown:
            target = sinkhorn((counts[x] + prior) ** (1 / temp), pmask[x], 20)
            pmat[x] = sinkhorn(.45 * pmat[x] + .55 * target, pmask[x], 12)
        target = sinkhorn((names + 1e-4) ** (1 / temp), qmask, 30)
        qmat = sinkhorn(.5 * qmat + .5 * target, qmask, 30)
    loss, pmat, qmat, iteration = best
    q = np.argsort(scope["hard"](qmat))
    moves = pmat[:, :, ((np.arange(case.n) + 1) % case.n)]
    return moves, q, qmask, dict(seconds=awake() - started, iterations=spec["iterations"],
                                  winning_iteration=iteration, bridge_loss=bridge_loss,
                                  initial_reset=first, best_surrogate_loss=loss,
                                  all_observations_per_pass=obs,
                                  anchor_conflicts=bmeta["anchor_conflicts"])
