"""Infer shared reset names and sparse move rows from supplied puzzle prefixes."""

from dataclasses import dataclass
import time

import numpy as np

from ms1705_moves import (bridge_layout, bridge_step, domain_masks, phase_prior,
                          prefix_assignment, soften_names)
import ms1705_moves
import wt1694_solver as ranking

STARTS = (
    dict(index=16, seed=172816, prefixes=(18, 42, 75, None), iterations=(12, 16, 20, 28),
         bridge=12, bridge_steps=6, noise=.008, drift=.45),
    dict(index=17, seed=172817, prefixes=(48, None), iterations=(22, 54),
         bridge=25, bridge_steps=8, noise=.003, drift=.30),
)
START_CPU = 95
PROPOSAL_CPU = 2242


@dataclass
class Node:
    reads: dict
    children: dict


def prefix_tree(packet, readers, horizon):
    """Each node is a shared pre-emission deck, keyed by the path of supplied letters."""
    nodes = [Node({}, {})]
    for body, cipher in zip(packet["crib"], packet["ciphertext"], strict=True):
        length = min(len(body), horizon) if horizon is not None else len(body)
        index = 0
        for t, (letter, glyph) in enumerate(zip(body[:length], cipher[:length], strict=True)):
            node = nodes[index]
            seat = readers[letter]
            assert node.reads.setdefault(seat, glyph) == glyph
            if t + 1 < length:
                if letter not in node.children:
                    node.children[letter] = len(nodes)
                    nodes.append(Node({}, {}))
                index = node.children[letter]
    return nodes


def emission_masks(nodes, n, noise):
    masks = np.ones((len(nodes), n, n))
    for index, node in enumerate(nodes):
        for seat, glyph in node.reads.items():
            masks[index, glyph, :] *= noise
            masks[index, :, seat] *= noise
            masks[index, glyph, seat] = 1
    return masks


def normalize_max(values):
    return values / np.maximum(values.max(axis=1, keepdims=True), 1e-200)


def upward(nodes, emissions, moves):
    """All downstream evidence, with a separate row for each glyph."""
    below = emissions.copy()
    through = np.empty_like(below)
    for i in range(len(nodes) - 1, -1, -1):
        for letter, child in nodes[i].children.items():
            through[child] = normalize_max(below[child] @ moves[letter])
            below[i] *= through[child]
        below[i] = normalize_max(below[i])
    return below, through


def move_counts(nodes, below, through, moves, names, unknown):
    """Expected transitions after profiling the shared reset assignment."""
    counts = np.zeros_like(moves)
    outside = np.empty_like(below)
    outside[0] = names
    for parent, node in enumerate(nodes):
        whole = outside[parent] * below[parent]
        for letter, child in node.children.items():
            exterior = normalize_max(whole / np.maximum(through[child], 1e-200))
            prediction = exterior @ moves[letter].T
            outside[child] = normalize_max(prediction)
            if letter in unknown:
                norm = np.maximum((prediction * below[child]).sum(axis=1, keepdims=True), 1e-200)
                counts[letter] += ((below[child] / norm).T @ exterior) * moves[letter]
    return counts


def rounded(case, data, qmask, pmatrix, native, full):
    permutation = (np.arange(case.n) + 1) % case.n
    probabilities = np.ascontiguousarray(pmatrix[:, :, permutation])
    ranked, menu_counts = native.rows(case, probabilities, limit=128 if full else 1)
    moves = [row[0] for row in ranked]
    q, hits = prefix_assignment(data, case.readers, moves, qmask)
    return int(hits), q, probabilities, moves, ranked, menu_counts


class Ranker(ranking.NativeRanking):
    def rows(self, case, moves, *, limit):
        # Keep the historical enumeration and tie order at both menu widths.
        from ctypes import byref, c_int

        readers = np.asarray(case.readers, dtype=np.intc)
        empty = np.empty(0, dtype=np.intc)
        buffer = np.empty((limit, case.n), dtype=np.intc)
        menus, counts = [], []
        for letter, probabilities in enumerate(moves):
            count = c_int()
            length = self.rank(case.n, letter, readers, case.a, probabilities, limit,
                               0, ranking.RANDOM_SEED + letter, empty, buffer, byref(count))
            assert 0 < length <= count.value
            menus.append(buffer[:length].tolist())
            counts.append(count.value)
        return menus, counts


def search(case, root, spec, scope, native, cpu_end, on_best):
    data = ranking.adapt(case)
    sinkhorn = scope["sinkhorn"]
    moves, unknown, pmask = scope["initialise"](data, spec["seed"])
    _, _, qmask = scope["bootstrap"](data)
    if root is not None:
        qmask, pmask = domain_masks(case, root, qmask, pmask)
    paths, groups = bridge_layout(data, case.readers, spec["bridge"])
    prior = phase_prior(case.n, spec["drift"])
    for _ in range(spec["bridge_steps"]):
        counts, _ = bridge_step(case.n, moves, paths, groups, .03)
        for letter in unknown:
            target = sinkhorn(counts[letter] + prior, pmask[letter], 24)
            moves[letter] = sinkhorn(.35 * moves[letter] + .65 * target, pmask[letter], 12)
    completed = 0
    best_hits = -1
    observations = []
    for horizon, count in zip(spec["prefixes"], spec["iterations"], strict=True):
        tree = prefix_tree(data, case.readers, horizon)
        masks = emission_masks(tree, case.n, spec["noise"])
        for iteration in range(count):
            if time.process_time() >= cpu_end and completed:
                break
            below, through = upward(tree, masks, moves)
            power = min(1.0, .55 + completed / 80)
            names = soften_names(power * np.log(np.maximum(below[0], 1e-100)), qmask, sinkhorn)
            counts = move_counts(tree, below, through, moves, names, unknown)
            for letter in unknown:
                target = sinkhorn(counts[letter] + prior, pmask[letter], 20)
                moves[letter] = sinkhorn(.25 * moves[letter] + .75 * target, pmask[letter], 12)
            completed += 1
        result = rounded(case, data, qmask, moves, native, False)
        hits = result[0]
        observations.append(dict(horizon=horizon, iterations=completed, hits=hits,
                                 cpu_s=round(time.process_time(), 6)))
        if hits > best_hits:
            best_hits = hits
            best = rounded(case, data, qmask, moves, native, True)
            on_best(best, moves, names, unknown, observations)
        if time.process_time() >= cpu_end:
            break
    return observations


def floor_scope(case):
    """Load the historical floor-reader adapter without starting a historical fit."""
    import ast
    import math

    from scipy.optimize import linear_sum_assignment

    if (case.n, case.a) != (83, 27):
        return ms1705_moves.archived_scope(case)
    scope = dict(np=np, math=math, linear_sum_assignment=linear_sum_assignment,
                 model_banks=lambda n, a: case.readers)
    ranking.archived_functions("rx1254_soft.py", {"sinkhorn", "evidence"}, scope)
    ranking.archived_functions("nh1266_soft.py", {"hard", "anchors", "bootstrap", "joint_step"}, scope)
    path = ranking.SOURCE / "rx1254_soft.py"
    initializer = next(node for node in ast.parse(path.read_text()).body
                       if isinstance(node, ast.FunctionDef) and node.name == "initialise")
    old = "list(range(0, 81, 3)) if (n, a) == (83, 27) else [n * i // a for i in range(a)]"
    code = ast.unparse(initializer)
    assert code.count(old) == 1
    exec(compile(code.replace(old, "model_banks(n, a)"), str(path), "exec"), scope)
    return scope


def run(packet, root, output, spec, cpu_cap, native_path):
    from ft1578_runtime import read, write
    from ms1705_worker import restrict
    from ss1686_moves import prefix_hits

    weight = output.with_suffix(".npz")
    trace = output.with_suffix(".trace.json")
    restrict(packet, root, output, output.with_suffix(".json.tmp"), weight, native_path,
             trace, trace.with_suffix(".json.tmp"))
    case = ranking.stock.load_case(packet)
    source = read(packet)
    scope = floor_scope(case)
    data = ranking.adapt(case)
    ranking.BINARY = native_path

    def save(result, moves, names, unknown, observations):
        from ds1484_packets import legal_row

        hits, q, probs, rows, menus, sizes = result
        assert all(legal_row(row, i, case.readers, case.n) for i, row in enumerate(rows))
        key = dict(q=q.tolist(), T=rows)
        assert prefix_hits(source, key) == hits
        _, _, loss, _ = scope["joint_step"](data, moves, names, unknown, lambda: None)
        np.savez(weight, q=q, moves=probs)
        write(output, key | dict(rankings=menus, menu_counts=sizes, prefix_hits=hits,
                                 stats=dict(best_surrogate_loss=loss, joint_start=spec["index"],
                                            observations=observations.copy())))

    observations = search(case, read(root), spec, scope, Ranker(), cpu_cap - 12, save)
    write(trace, observations)
