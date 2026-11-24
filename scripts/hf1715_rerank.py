"""Rank legal L1249 rows by transport between supplied glyph observations."""
import ctypes

import numpy as np

from ft1578_runtime import read, write
from ms1705_worker import restrict
from ss1686_moves import adapter, prefix_hits
import wt1694_solver as original

SWEEPS = 6
MENU = 128
TRIALS = 32
CAP = 60


class Routes:
    def __init__(self, data, names):
        supplied = adapter(data)
        origins, targets, routes = [], [], []
        reset = np.argsort(names).tolist()
        for letters, glyphs in zip(supplied["crib"], supplied["ciphertext"], strict=True):
            last = [None] * data["n"]
            for at, (letter, glyph) in enumerate(zip(letters, glyphs, strict=True)):
                here = data["sites"][letter]
                prior = last[glyph]
                if at:
                    begin, old = (0, reset[glyph]) if prior is None else prior
                    origins.append(old)
                    targets.append(here)
                    routes.append(letters[begin:at])
                last[glyph] = at, here
        self.origins = np.array(origins, dtype=np.intp)
        self.targets = np.array(targets, dtype=np.intp)
        self.actions = np.full((len(routes), max(map(len, routes))), data["a"], dtype=np.intp)
        for row, route in zip(self.actions, routes, strict=True):
            row[:len(route)] = route

    def evidence(self, x, pushes, pulls, n):
        affected = np.any(self.actions == x, axis=1)
        steps = self.actions[affected]
        begins, ends = self.origins[affected], self.targets[affected]
        routed = np.flatnonzero(np.sum(steps == x, axis=1) == 1)
        anchored_steps = steps[routed]
        pivots = np.argmax(anchored_steps == x, axis=1)
        indices = np.arange(len(routed))
        shape = len(routed), steps.shape[1] + 1
        forward, backward = np.empty(shape, dtype=np.intp), np.empty(shape, dtype=np.intp)
        forward[:, 0], backward[:, -1] = begins[routed], ends[routed]
        for j in range(steps.shape[1]):
            k = steps.shape[1] - j - 1
            forward[:, j + 1] = pushes[anchored_steps[:, j], forward[:, j]]
            backward[:, k] = pulls[anchored_steps[:, k], backward[:, k + 1]]
        votes = np.zeros((n, n))
        old = (forward[indices, pivots] - 1) % n
        np.add.at(votes, (backward[indices, pivots + 1], old), 1)
        return votes, steps, begins, ends


def matches(options, x, pushes, evidence, n):
    _, steps, begins, ends = evidence
    candidate_pushes = np.argsort((np.asarray(options) + 1) % n, axis=1)
    at = np.broadcast_to(begins, (len(options), len(begins))).copy()
    alternatives = np.arange(len(options))[:, None]
    for letters in steps.T:
        current = letters == x
        at[:, ~current] = pushes[letters[~current], at[:, ~current]]
        at[:, current] = candidate_pushes[alternatives, at[:, current]]
    return np.count_nonzero(at == ends, axis=1)


def promote(choices, current, original_choices, count):
    unique = dict.fromkeys(tuple(row) for row in (current, *choices, *original_choices))
    return [list(row) for row in tuple(unique)[:min(MENU, count)]]


def rerank(data, root, guess, soft, native):
    n, a = data["n"], data["a"]
    width = sum(x is not None for row in data["crib"] for x in row)
    original_hits = prefix_hits(data, guess)
    assert original_hits == guess["prefix_hits"]
    if original_hits == width:
        return guess, dict(status="FULL_PREFIX", before=original_hits, after=original_hits, sweeps=[])

    original.BINARY = native
    rank = original.NativeRanking().rank
    readers = np.asarray(data["sites"], dtype=np.intc)
    routes = Routes(data, guess["q"])
    use = sorted(set(routes.actions.ravel()) - {a} - dict(data["moves"]).keys())
    by_freq = sorted(use, key=lambda x: (-np.count_nonzero(routes.actions == x), x))
    identity = np.arange(n)
    chosen = np.asarray(guess["T"]).copy()
    pulls = np.vstack(((chosen + 1) % n, identity))
    pushes = np.argsort(pulls, axis=1)
    domains = np.asarray([[(mask >> ((old + 1) % n)) & 1 for old in range(n)]
                          for mask in root["root_domains"][:a*n]], dtype=bool).reshape(a, n, n)
    menus = guess["rankings"].copy()
    sweep_scores = []
    best_hits, best = original_hits, guess
    for sweep in range(SWEEPS):
        gains = []
        for x in by_freq:
            evidence = routes.evidence(x, pushes, pulls, n)
            votes = evidence[0]
            # One extra anchored transport dominates the archived soft tie-break.
            weights = votes / (1 + votes.sum())
            weights += np.tanh(np.log(np.maximum(soft[x], 1e-250)) / 10) / (
                32 * n * (1 + votes.sum()))
            weights[identity, chosen[x]] += 1 / (16 * n * (1 + votes.sum()))
            weights[~domains[x]] = -16
            buffer = np.empty((MENU, n), dtype=np.intc)
            count = ctypes.c_int()
            size = rank(n, int(x), readers, a, np.exp(weights), MENU, 0, 0,
                        np.empty(0, dtype=np.intc), buffer, ctypes.byref(count))
            assert count.value == guess["menu_counts"][x] and size == min(MENU, count.value)
            allowed = buffer[domains[x, identity, buffer].all(axis=1)]
            options = [chosen[x].tolist(), *allowed[:TRIALS].tolist()]
            scores = matches(options, x, pushes, evidence, n)
            winner = int(np.argmax(scores))
            if winner:
                chosen[x] = options[winner]
                pulls[x] = (chosen[x] + 1) % n
                pushes[x] = np.argsort(pulls[x])
                gains.append([int(x), int(scores[winner] - scores[0])])
            menus[x] = promote(allowed.tolist(), chosen[x].tolist(), guess["rankings"][x], count.value)
        candidate = dict(guess, T=chosen.tolist(), rankings=menus.copy())
        hits = prefix_hits(data, candidate)
        sweep_scores.append(dict(sweep=sweep + 1, supplied_hits=hits, anchored_gains=gains))
        if hits > best_hits:
            best_hits, best = hits, dict(candidate, prefix_hits=hits)
        if not gains or best_hits == width:
            break
    return best, dict(status="IMPROVED" if best_hits > original_hits else "UNCHANGED",
                      before=original_hits, after=best_hits, sweeps=sweep_scores)


def run(packet, root, proposal, soft, native, output, receipt):
    restrict(packet, root, proposal, soft, native, output, output.with_suffix(".json.tmp"),
             receipt, receipt.with_suffix(".json.tmp"))
    data, domains, guess = read(packet), read(root), read(proposal)
    with np.load(soft, allow_pickle=False) as bank:
        updated, info = rerank(data, domains, guess, bank["moves"], native)
    write(output, updated)
    write(receipt, info)
