"""Use fixed-path contradiction cores to propose new legal puzzle move rows."""
from collections import defaultdict
import ctypes
from itertools import chain
from pathlib import Path

import numpy as np
from scipy.optimize import linear_sum_assignment

from eh1708_solver import bits, route_cores
from ft1578_runtime import awake, read, write
from ms1705_worker import ASSETS, restrict
from rr1702_solver import pull_rows, used_rows
from ss1686_moves import prefix_hits
import wt1694_solver as stock


def by_letter(case):
    """Index same-card return paths with exactly one use of the candidate move."""
    paths = defaultdict(list)
    for text, cipher in zip(case.crib, case.ciphertext, strict=True):
        seen = {}
        for j, (letter, glyph) in enumerate(zip(text, cipher, strict=True)):
            if letter is None:
                break
            i = seen.get(glyph)
            if i is not None and j - i <= 36:
                segment = text[i:j]
                for k, x in enumerate(segment):
                    if x not in case.moves and segment.count(x) == 1:
                        paths[x].append((case.readers[text[i]], case.readers[letter],
                                         segment[:k], segment[k + 1:], 1 / (1 + .05*(j-i))))
            seen[glyph] = j
    return paths


def best_names(case, adapted, table, letter, candidates, allowed):
    """Reassign reset glyphs by exact maximum matching of supplied emissions."""
    n, count = case.n, len(candidates)
    indexes = np.arange(count)[:, None]
    candidate_pulls = (np.asarray(candidates, dtype=np.intp) + 1) % n
    pulls = (np.asarray(table, dtype=np.intp) + 1) % n
    votes = np.zeros((count, n, n), dtype=np.int16)
    batch = indexes[:, 0]
    for text, cipher in zip(adapted["crib"], adapted["ciphertext"], strict=True):
        deck = np.broadcast_to(np.arange(n), (count, n))
        for x, g in zip(text, cipher, strict=True):
            votes[batch, deck[:, case.readers[x]], g] += 1
            deck = deck[indexes, candidate_pulls] if x == letter else deck[:, pulls[x]]
    best = None
    for i, v in enumerate(votes):
        rows, q = linear_sum_assignment(np.where(allowed, -v, 2048))
        assert allowed[rows, q].all()
        hits = int(v[rows, q].sum())
        if best is None or hits > best[0]:
            best = hits, i, q.tolist()
    return best


def fresh_rows(case, ranker, x, weights, options, table, paths, strength, blame):
    """Rank legal rows from the smoother and return-path constraints."""
    n = case.n
    pulls = (np.asarray(table) + 1) % n
    forward = np.argsort(pulls, axis=1)
    votes = np.zeros((n, n))
    for source, dest, head, tail, weight in paths[x]:
        for row in head:
            source = forward[row, source]
        for row in reversed(tail):
            dest = pulls[row, dest]
        wanted = (source - 1) % n
        votes[dest, wanted] += weight
        old = table[x][dest]
        if old != wanted:
            votes[dest, old] -= weight
    score = np.log(np.maximum(weights[x], 1e-250)) + strength * votes
    # Equal per-arc costs demote the implicated first row while leaving the
    # frozen smoother's relative preferences intact for alternative arcs.
    score[np.arange(n), table[x]] -= min(.75, .12 * blame)
    score = np.where(options[x], score, -1e6)
    score -= score.max(axis=1, keepdims=True)
    probs = np.ascontiguousarray(np.exp(np.maximum(score, -575)))
    limit = stock.LEVELS[-2]
    output = np.empty((limit, n), dtype=np.intc)
    count = ctypes.c_int()
    length = ranker.rank(n, x, np.asarray(case.readers, dtype=np.intc), case.a, probs,
                         limit, 0, stock.RANDOM_SEED + x, np.empty(0, dtype=np.intc),
                         output, ctypes.byref(count))
    assert 1 <= length <= count.value
    return output[:length].tolist()


def run(packet, root, selected, output, deadline, starts):
    out = output.with_suffix(".json")
    soft = out.with_suffix(".npz")
    trace = output.with_suffix(".progress.json")
    limit = float(deadline)
    all_inputs = [Path(p) for p in starts]
    root = Path(root)
    selected = Path(selected)
    packet = Path(packet)
    library = ASSETS / "rank.dylib"
    proposal_files = [selected, *all_inputs]
    restrict(packet, root, library, out, out.with_suffix(".json.tmp"), soft, trace,
             trace.with_suffix(".json.tmp"), *proposal_files,
             *(p.with_suffix(".npz") for p in proposal_files))
    original = read(packet)
    case = stock.stock.load_case(packet)
    adapted = stock.adapt(case)
    domains = read(root)
    n, a = case.n, case.a
    masks = np.array([[(mask >> g) & 1 for g in range(n)]
                      for mask in domains["root_domains"][:(a + 1)*n]], dtype=bool)
    allowed = masks[a*n:]
    options = masks[:a*n].reshape(a, n, n)[:, :, (np.arange(n) + 1) % n]
    stock.BINARY = library
    ranker = stock.NativeRanking()
    candidates = [read(path) for path in all_inputs]
    bases = sorted(zip(candidates, all_inputs, strict=True), key=lambda pair: (
        -pair[0]["prefix_hits"], pair[0]["stats"]["best_surrogate_loss"]))
    original_proposal = read(selected)
    used = used_rows(case)
    paths = by_letter(case)
    common = [[row for key, _ in bases for row in key["rankings"][x][:8]]
              for x in range(a)]
    proposals = []
    tried = set()
    record = dict(final=False, proposals=proposals, steps=0, row_evaluations=0, best=None)
    best = original_proposal["prefix_hits"]
    with np.load(selected.with_suffix(".npz"), allow_pickle=False) as saved:
        best_weights = saved["moves"].copy()

    def publish(proposal, weights):
        write(out, proposal)
        np.savez(soft, moves=weights, q=proposal["q"])

    def record_proposal(source, q, table, hits, cores, edited, weights):
        nonlocal best
        ordinal = len(proposals)
        info = dict(ordinal=ordinal, source=source.name, hits=hits, q=q, T=table.copy(),
                    cores=len(cores), changes=edited)
        assert prefix_hits(original, info) == hits
        proposals.append(info)
        if record["best"] is None or hits > best:
            best = hits
            record["best"] = {k: info[k] for k in ("ordinal", "source", "hits", "changes", "cores")}
            base = read(source)
            rankings = [[row] + [old for old in ranks if old != row][:len(ranks) - 1]
                        for row, ranks in zip(table, base["rankings"], strict=True)]
            assert all(len(p) == len(q) for p, q in zip(rankings, base["rankings"], strict=True))
            publish(dict(base, q=q, T=table, rankings=rankings, prefix_hits=hits,
                         rerank_ordinal=ordinal), weights)
        write(trace, record)

    record_proposal(selected, original_proposal["q"], original_proposal["T"],
                    best, [], [], best_weights)
    slots = np.arange(n)
    for k in range(64):
        if awake() >= limit - 2 or best == sum(map(len, adapted["crib"])):
            break
        base, source = bases[k % len(bases)]
        table = base["T"].copy()
        strength = (1., 2.5, 5., 9.)[k // len(bases) % 4]
        with np.load(source.with_suffix(".npz"), allow_pickle=False) as saved:
            weights = saved["moves"]
        hits, _, q = best_names(case, adapted, table, -1, [table[0]], allowed)
        updated, cores = [], []
        for step in range(28):
            if awake() >= limit - 2:
                break
            cores = route_cores(case, domains, pull_rows(case, table), combine_both=True)
            if 0 in cores:
                raise ValueError("Unconditional contradiction in reranking root")
            if not cores:
                break
            # A short proof blames fewer selected moves, so it carries more weight.
            blame = defaultdict(float)
            for core in cores:
                for x in bits(core):
                    blame[x] += 1 / core.bit_count()
            ordering = sorted(used, key=lambda x: (-blame[x], (x-k-step) % a))
            improved = False
            record["steps"] += 1
            for x in ordering:
                if awake() >= limit - 2 or not blame[x]:
                    break
                rows = fresh_rows(case, ranker, x, weights, options, table, paths, strength, blame[x])
                menu = dict.fromkeys(map(tuple, chain([table[x]], rows, base["rankings"][x], common[x])))
                legal = [row for row in menu if options[x, slots, row].all()][:224]
                if not legal:
                    continue
                visited = (x, tuple(map(tuple, table)), strength)
                if visited in tried:
                    continue
                tried.add(visited)
                score, index, names = best_names(case, adapted, table, x, legal, allowed)
                record["row_evaluations"] += len(legal)
                if score <= hits:
                    continue
                table[x] = list(legal[index])
                hits, q = score, names
                updated.append(x)
                improved = True
                if hits > best:
                    record_proposal(source, q, table, hits, cores, updated.copy(), weights)
                break
            if not improved:
                break
        record_proposal(source, q, table, hits, cores,
                        updated.copy(), weights)
    record["final"] = True
    record["stopped"] = ("TIME_BUDGET" if awake() >= limit - 2 else
                         "FULL_REPLAY" if best == sum(map(len, adapted["crib"])) else "ALL_RESTARTS")
    write(trace, record)
