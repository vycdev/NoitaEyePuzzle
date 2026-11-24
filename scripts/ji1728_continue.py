"""Extend an answer-free tree start, then polish its legal row choices."""

from pathlib import Path
import sys
import time

import numpy as np

from ds1484_packets import legal_row
from ft1578_runtime import read, write
from ji1728_joint import (Ranker, emission_masks, floor_scope, move_counts, prefix_tree, rounded,
                          upward)
from ji1728_precheck import ARCHIVE
from ji1728_transport import polish
from ms1705_moves import domain_masks, phase_prior, soften_names
from ms1705_worker import restrict
from sh1723_guarded_worker import check_limit
from ss1686_moves import prefix_hits
import wt1694_solver as ranking

CPU = 125


def run(packet, root, base, base_weights, output):
    native_path = ARCHIVE / "assets/rank.dylib"
    weight = output.with_suffix(".npz")
    trace_path = output.with_suffix(".trace.json")
    restrict(packet, root, base, base_weights, native_path, output, output.with_suffix(".json.tmp"),
             weight, trace_path, trace_path.with_suffix(".json.tmp"))
    source = read(packet)
    case = ranking.stock.load_case(packet)
    data, scope = ranking.adapt(case), floor_scope(case)
    ranking.BINARY = native_path
    native = Ranker()
    sinkhorn = scope["sinkhorn"]
    incumbent = read(base)
    assert incumbent["prefix_hits"] == prefix_hits(source, incumbent)
    n = case.n
    _, unknown, pmask = scope["initialise"](data, 172817)
    _, _, qmask = scope["bootstrap"](data)
    qmask, pmask = domain_masks(case, read(root), qmask, pmask)
    with np.load(base_weights, allow_pickle=False) as original:
        probabilities = original["moves"].copy()
    moves = probabilities[:, :, (np.arange(n) - 1) % n]
    prior = phase_prior(n, .30)
    nodes = prefix_tree(data, case.readers, None)
    emissions = emission_masks(nodes, n, .003)
    trace = []
    ranking_weights = probabilities
    best, best_loss = incumbent, incumbent["stats"]["best_surrogate_loss"]

    def save(reset, choices, menus, menu_counts, hints, hits, score, progress):
        nonlocal best, best_loss, ranking_weights
        key = dict(q=list(map(int, reset)), T=[list(map(int, row)) for row in choices])
        assert all(legal_row(row, x, case.readers, n) for x, row in enumerate(key["T"]))
        assert hits == prefix_hits(source, key)
        best = key | dict(rankings=menus, menu_counts=menu_counts, prefix_hits=hits,
                          stats=dict(best_surrogate_loss=score, joint_start=18,
                                     observations=progress.copy()))
        best_loss = score
        ranking_weights = hints.copy()
        np.savez(weight, q=reset, moves=hints)
        write(output, best)

    for iteration in range(96):
        below, through = upward(nodes, emissions, moves)
        names = soften_names(np.log(np.maximum(below[0], 1e-100)), qmask, sinkhorn)
        counts = move_counts(nodes, below, through, moves, names, unknown)
        for letter in unknown:
            target = sinkhorn(counts[letter] + prior, pmask[letter], 20)
            moves[letter] = sinkhorn(.25 * moves[letter] + .75 * target, pmask[letter], 12)
        if (iteration + 1) % 24 and time.process_time() < 73:
            continue
        hits, reset, hints, choices, _, _ = rounded(case, data, qmask, moves, native, False)
        _, _, loss, _ = scope["joint_step"](data, moves, names, unknown, lambda: None)
        trace.append(dict(iterations=iteration + 1, hits=hits, loss=loss, cpu_s=time.process_time()))
        if (hits, -loss) > (best["prefix_hits"], -best_loss):
            choices_ranked, menu_counts = native.rows(case, hints, limit=128)
            save(reset, choices, choices_ranked, menu_counts, hints, hits, loss, trace)
        if time.process_time() >= 73:
            break

    def publish(hits, reset, choices, polish_trace):
        from hf1715_rerank import promote

        menus = [promote([], row.tolist(), orig, size)
                 for row, orig, size in zip(choices, best["rankings"], best["menu_counts"], strict=True)]
        hard = np.eye(n)[(choices + 1) % n]
        soft = .98 * hard + .02 * ranking_weights[:, :, (np.arange(n) - 1) % n]
        for row in unknown:
            soft[row] = sinkhorn(soft[row], pmask[row], 20)
        _, _, score, _ = scope["joint_step"](data, soft, np.eye(n)[reset].T, unknown, lambda: None)
        save(reset, choices, menus, best["menu_counts"], ranking_weights, hits, score, trace + polish_trace)

    polish_trace = polish(case, data, qmask, pmask, native, best, ranking_weights, 116, publish)
    if not output.exists():
        np.savez(weight, q=best["q"], moves=ranking_weights)
        write(output, best)
    write(trace_path, dict(tree=trace, polish=polish_trace))


if __name__ == "__main__":
    limit, packet, root, base, base_weights, output = sys.argv[1:]
    check_limit(int(limit))
    run(*map(Path, (packet, root, base, base_weights, output)))
