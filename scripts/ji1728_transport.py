"""Use discrepancies between glyph sightings to seed legal puzzle moves."""

from collections import defaultdict
from ctypes import byref, c_int
from dataclasses import dataclass
from itertools import combinations
import time

import numpy as np

from ji1728_joint import prefix_tree
from scipy.optimize import linear_sum_assignment
import wt1694_solver as archive


@dataclass
class Route:
    steps: tuple
    start: int
    end: int
    weight: float


def ancestry(nodes):
    parents = [(None, None)] * len(nodes)
    depths = [0] * len(nodes)
    by_glyph = defaultdict(list)
    for parent, node in enumerate(nodes):
        for x, child in node.children.items():
            parents[child] = parent, x + 1
            depths[child] = depths[parent] + 1
        for seat, glyph in node.reads.items():
            by_glyph[glyph].append((parent, seat))
    return parents, depths, by_glyph


def chord(parents, depths, left, right, maximum):
    """Travel backward to the common deck, then forward to the second read."""
    backward = []
    forward = []
    while left != right:
        if len(backward) + len(forward) >= maximum:
            return ()
        if depths[left] >= depths[right]:
            left, arc = parents[left]
            backward.append(-arc)
        else:
            right, arc = parents[right]
            forward.append(arc)
    return tuple(backward + forward[::-1])


def routes(nodes, maximum):
    parents, depths, glyphs = ancestry(nodes)
    paired = []
    roots = defaultdict(list)
    for glyph, sightings in glyphs.items():
        for (left, start), (right, stop) in combinations(sightings, 2):
            steps = chord(parents, depths, left, right, maximum)
            if steps:
                paired.append(Route(steps, start, stop, np.exp(-len(steps) / 42)))
        for node, seat in sightings:
            path = chord(parents, depths, 0, node, max(depths) + 1)
            if path:
                roots[glyph].append((path, seat))
    return paired, roots


def named_routes(roots, q, qmask, horizon, scale):
    result = []
    for glyph, routes_from_reset in roots.items():
        slot = q[glyph]
        fixed = qmask[glyph].sum() == 1
        for path, seat in routes_from_reset:
            if len(path) > horizon:
                continue
            weight = scale * (1.7 if fixed else 1.0) / (1 + len(path) / 48)
            result.append(Route(path, slot, seat, weight))
    return result


@dataclass
class Packed:
    steps: np.ndarray
    start: np.ndarray
    end: np.ndarray
    weights: np.ndarray


def pack(routes, a):
    width = max(len(route.steps) for route in routes)
    actions = np.zeros((width, len(routes)), dtype=np.intp)
    for i, route in enumerate(routes):
        actions[:len(route.steps), i] = [step if step > 0 else a - step for step in route.steps]
    return Packed(actions, np.asarray([r.start for r in routes]), np.asarray([r.end for r in routes]),
                  np.asarray([r.weight for r in routes]))


def restrict_paths(routes, row, a):
    relevant = np.any((routes.steps == row + 1) | (routes.steps == a + row + 1), axis=0)
    return Packed(routes.steps[:, relevant], routes.start[relevant], routes.end[relevant],
                  routes.weights[relevant])


def score_arcs(paths, actions, row, n, a):
    depth, count = paths.steps.shape
    inverse = np.concatenate(([0], np.arange(a + 1, 2 * a + 1), np.arange(1, a + 1)))
    suffix = np.empty((depth + 1, count), dtype=np.intp)
    suffix[depth] = paths.end
    for t in range(depth - 1, -1, -1):
        suffix[t] = actions[inverse[paths.steps[t]], suffix[t + 1]]
    solved = paths.start == suffix[0]
    positive = np.zeros((n, n))
    keep = np.zeros((n, n))
    positions = paths.start
    for t, sequence in enumerate(paths.steps):
        direct = sequence == row + 1
        reverse = sequence == a + row + 1
        new_slots = np.where(direct, suffix[t + 1], positions)
        old_slots = (np.where(direct, positions, suffix[t + 1]) - 1) % n
        for tally, mask in ((positive, (direct | reverse) & ~solved),
                            (keep, (direct | reverse) & solved)):
            np.add.at(tally, (new_slots[mask], old_slots[mask]), paths.weights[mask])
        positions = actions[sequence, positions]
    return positive, keep


def evaluate(paths, actions, options, row, a):
    n = actions.shape[1]
    candidate_pulls = (options + 1) % n
    candidate_pushes = np.argsort(candidate_pulls, axis=1)
    locations = np.broadcast_to(paths.start, (len(options), len(paths.start)))
    for step in paths.steps:
        direct, reverse = step == row + 1, step == a + row + 1
        next_locations = actions[step, locations]
        if direct.any():
            next_locations[:, direct] = np.take_along_axis(candidate_pushes, locations[:, direct], axis=1)
        if reverse.any():
            next_locations[:, reverse] = np.take_along_axis(candidate_pulls, locations[:, reverse], axis=1)
        locations = next_locations
    return (locations == paths.end) @ paths.weights


def candidate_rows(native, readers, row, scores, menu):
    count = c_int()
    output = np.empty((menu, len(scores)), dtype=np.intc)
    size = native.rank(len(scores), row, readers, len(readers), np.ascontiguousarray(scores),
                       menu, 0, archive.RANDOM_SEED + row, np.empty(0, dtype=np.intc),
                       output, byref(count))
    return output[:size]


def reset_scores(data, readers, pulls, row, options, allowed):
    """Replay each candidate row and solve its best legal reset assignment."""
    n = pulls.shape[1]
    indices = np.arange(len(options))
    candidate_pulls = (options + 1) % n
    counts = np.zeros((len(options), n, n), dtype=np.intc)
    for body, cipher in zip(data["crib"], data["ciphertext"], strict=True):
        deck = np.broadcast_to(np.arange(n), (len(options), n))
        for x, glyph in zip(body, cipher, strict=True):
            counts[indices, deck[:, readers[x]], glyph] += 1
            if x == row:
                deck = np.take_along_axis(deck, candidate_pulls, axis=1)
            else:
                deck = deck[:, pulls[x]]
    results = []
    for count in counts:
        slots, glyphs = linear_sum_assignment(np.where(allowed.T, -count, np.inf))
        results.append((int(count[slots, glyphs].sum()), glyphs))
    return results


def polish(case, data, qmask, pmask, native, guess, weights, cpu_end, publish):
    """Alternate exact reset assignments and supplied-glyph route corrections."""
    n, a = case.n, case.a
    readers = np.asarray(case.readers, dtype=np.intc)
    allowed = pmask[:, :, (np.arange(n) + 1) % n].astype(bool)
    chosen = np.asarray(guess["T"]).copy()
    pulls = (chosen + 1) % n
    actions = np.concatenate((np.arange(n)[None, :], np.argsort(pulls, axis=1), pulls))
    tree = prefix_tree(data, case.readers, None)
    paired, roots = routes(tree, 30)
    q = np.argsort(guess["q"])
    best = guess["prefix_hits"]
    trace = []
    order = sorted(set(x for b in data["crib"] for x in b[:-1]) - case.moves.keys(),
                   key=lambda x: (-sum(b.count(x) for b in data["crib"]), x))
    for sweep, named_horizon in enumerate((30, 60, 95, 135, 135, 135)):
        changes = 0
        for row in order:
            if time.process_time() >= cpu_end:
                break
            # The reset-renaming step runs after each accepted move change.
            route_group = paired + named_routes(roots, q, qmask, named_horizon, .35)
            paths = restrict_paths(pack(route_group, a), row, a)
            if not len(paths.start):
                continue
            votes, keep = score_arcs(paths, actions, row, n, a)
            score = votes + .28 * keep
            score += .25 * np.log(np.maximum(weights[row], 1e-8))
            score -= .8 * (1 - np.eye(n))
            score[np.arange(n), chosen[row]] += .13
            score[~allowed[row]] = -200
            scale = max(1, np.max(score) / 10)
            proposed = candidate_rows(native, readers, row, np.exp(score / scale), 72)
            prior = np.asarray(guess["rankings"][row][:24])
            options = np.vstack((chosen[row], proposed, prior))
            legal = allowed[row, np.arange(n), options].all(axis=1)
            options = np.asarray(list(dict.fromkeys(map(tuple, options[legal]))))
            if not len(options) or not np.array_equal(options[0], chosen[row]):
                continue
            path_scores = evaluate(paths, actions, options, row, a)
            best_paths = np.argsort(-path_scores, kind="stable")
            top = np.asarray(list(dict.fromkeys((0, *best_paths[:8]))))
            exact = reset_scores(data, readers, pulls, row, options[top], qmask)
            winner = max(range(len(top)), key=lambda i: (
                exact[i][0] + .35 * (path_scores[top[i]] - path_scores[0]), -i))
            if winner == 0:
                continue
            hit, reset = exact[winner]
            chosen[row] = options[top[winner]]
            pulls[row] = (chosen[row] + 1) % n
            actions[a + row + 1] = pulls[row]
            actions[row + 1] = np.argsort(pulls[row])
            q = np.argsort(reset)
            changes += 1
            if hit > best:
                best = hit
                publish(hit, reset, chosen, trace + [dict(sweep=sweep, row=row, hits=hit)])
        trace.append(dict(sweep=sweep, changed_rows=changes, best_hits=best,
                          cpu_s=time.process_time()))
        if not changes or time.process_time() >= cpu_end:
            break
    return trace
