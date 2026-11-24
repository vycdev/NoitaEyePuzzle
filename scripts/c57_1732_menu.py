"""Rank move rows using solver-side roots, archived weights and supplied glyphs."""
from collections import Counter
import ctypes
from itertools import zip_longest
import numpy as np

from hf1715_rerank import Routes


def roots(data, root, x):
    n = data["n"]
    domain = np.asarray(root["root_domains"][x*n:(x+1)*n], dtype=np.uint64)
    # Frozen roots index the pull after the +1 step.
    return np.ascontiguousarray((domain >> 1) | ((domain & 1) << (n - 1)))


class Candidates:
    def __init__(self, library, data, root):
        native = ctypes.CDLL(str(library))
        function = self.function = native.c57_1732_rows
        ints = np.ctypeslib.ndpointer(np.intc, flags="C_CONTIGUOUS")
        masks = np.ctypeslib.ndpointer(np.uint64, flags="C_CONTIGUOUS")
        function.argtypes = (ctypes.c_int, ctypes.c_int, ints, ctypes.c_int, masks, ctypes.c_int, ints)
        function.restype = ctypes.c_int
        doubles = np.ctypeslib.ndpointer(np.float64, flags="C_CONTIGUOUS")
        self.score = native.c57_1732_scores
        self.score.argtypes = (ctypes.c_int, doubles, ctypes.c_int, ints, doubles)
        self.score.restype = None
        self.readers = np.ascontiguousarray(data["sites"], dtype=np.intc)
        self.data, self.root = data, root

    def rows(self, x):
        n, a = self.data["n"], self.data["a"]
        domain = roots(self.data, self.root, x)
        args = (n, x, self.readers, a, domain)
        count = self.function(*args, 0, np.empty(0, dtype=np.intc))
        result = np.empty((count, 8), dtype=np.intc)
        assert self.function(*args, count, result) == count
        assert count
        return result

    def scores(self, probabilities, options):
        scores = np.empty(len(options))
        self.score(self.data["n"], np.ascontiguousarray(probabilities), len(options), options, scores)
        return scores


def deltas(evidence):
    n = len(evidence)
    result = np.zeros((n+1, n+1))
    result[:n, :n] = evidence - np.diag(evidence)[:, None]
    return result


def sums(evidence, sites, images):
    values = deltas(evidence)[sites, images]
    # Match native score accumulation order.
    return np.add.accumulate(values, axis=1)[:, -1]


def row_tuples(n, sites, images, order):
    rows = np.broadcast_to(np.arange(n+1), (len(order), n+1)).copy()
    rows[np.arange(len(order))[:, None], sites[order]] = images[order]
    return [tuple(row) for row in rows[:, :n].tolist()]


def recover_index(row, sites, images):
    n = len(row)
    moved = [(i, j) for i, j in enumerate(row) if i != j]
    padded = moved + [(n, n)] * (4 - len(moved))
    a, b = np.asarray(padded).T
    ix = np.flatnonzero(np.all(sites == a, axis=1) & np.all(images == b, axis=1))
    assert len(ix) == 1
    return ix[0]


def mix(first, streams, width):
    rows = dict.fromkeys(first)
    for group in zip_longest(*streams):
        for row in group:
            if row is not None:
                rows.setdefault(tuple(row), None)
        if len(rows) >= width:
            break
    return [list(row) for row in tuple(rows)[:width]]


def top(values, limit):
    if len(values) <= limit:
        return np.argsort(-values, kind="stable")
    threshold = np.partition(values, len(values)-limit)[len(values)-limit]
    higher = np.flatnonzero(values > threshold)
    tied = np.flatnonzero(values == threshold)[:limit-len(higher)]
    selected = np.concatenate((higher, tied))
    return selected[np.argsort(-values[selected], kind="stable")]


def top_lex(primary, secondary, limit):
    if len(primary) <= limit:
        return np.lexsort((-secondary, -primary))
    threshold = np.partition(primary, len(primary)-limit)[len(primary)-limit]
    higher = np.flatnonzero(primary > threshold)
    tied = np.flatnonzero(primary == threshold)
    selected = np.concatenate((higher, tied[top(secondary[tied], limit-len(higher))]))
    return selected[np.lexsort((selected, -secondary[selected], -primary[selected]))]


def vocab(data, root, guess, banks, library, ranked, limit=1024):
    n = data["n"]
    chosen = np.asarray(guess["T"])
    pulls = np.vstack(((chosen + 1) % n, np.arange(n)))
    pushes = np.argsort(pulls, axis=1)
    routes = Routes(data, guess["q"])
    candidates = Candidates(library, data, root)
    for x, incumbent in enumerate(chosen):
        options = candidates.rows(x)
        sites, images = options[:, :4], options[:, 4:]
        votes, steps, _, _ = routes.evidence(x, pushes, pulls, n)
        soft = [candidates.scores(bank[x], options) for bank in banks]
        vote = sums(votes, sites, images)
        anchor = sums(np.tanh(np.log(np.maximum(banks[0][x], 1e-250))/10), sites, images)
        distance = sums(np.eye(n)[incumbent], sites, images)
        archive_orders = [top(scores, limit) for scores in soft]
        ensemble = np.full(len(sites), limit, dtype=np.int32)
        for order in archive_orders:
            ensemble[order] = np.minimum(ensemble[order], np.arange(len(order)))
        adopted = candidates.scores(ranked[x][1], options)
        orders = {
            "adopted": top(adopted, limit),
            "soft": archive_orders[0],
            "paths": top_lex(vote, anchor, limit),
            "distance": top_lex(16*vote+distance, anchor, limit),
            "ensemble": top_lex(vote, -ensemble, limit),
            "soft-ensemble": top(-ensemble, limit),
        }
        yield x, sites, images, orders, dict(vote=vote, soft=soft, distance=distance,
                                             total_votes=int(votes.sum()), affected_routes=len(steps),
                                             adopted=adopted, options=options, candidates=candidates)


def banks_from(first, archive):
    with np.load(first, allow_pickle=False) as data:
        banks = [data["moves"]]
    for path in archive:
        if path == first:
            continue
        with np.load(path, allow_pickle=False) as other:
            banks.append(other["moves"])
    return banks


def widths(packet, width=256, wide=1024, rare=8):
    supplied_rows = ([x for x in body if x is not None] for body in packet["crib"])
    observed = Counter(x for body in supplied_rows for x in body[:-1])
    observed.pop(0, None)
    low = sorted(observed, key=lambda x: (observed[x], x))[:rare]
    return [1 if x == 0 else wide if x in low else width for x in range(packet["a"])]


def adaptive(n, sites, images, orders, old, width, full_prefix):
    adopted = row_tuples(n, sites, images, orders["adopted"][:width])
    soft = row_tuples(n, sites, images, orders["soft"][:width])
    streams = [adopted] if full_prefix else [soft, adopted]
    ranked = mix(tuple(map(tuple, old[:8])), streams, width)
    if len(ranked) < width:
        ranked = mix(tuple(map(tuple, ranked)), [old], width)
    return ranked


def generate(data, root, guess, bank, library, ranked, width):
    n = data["n"]
    candidate = Candidates(library, data, root)
    full_prefix = guess["prefix_hits"] == sum(x is not None for row in data["crib"] for x in row)
    rankings = []
    for x, maximum in enumerate(width):
        options = candidate.rows(x)
        orders = {"adopted": top(candidate.scores(ranked[x][1], options), maximum),
                  "soft": top(candidate.scores(bank[x], options), maximum)}
        rankings.append(adaptive(n, options[:, :4], options[:, 4:], orders,
                                 guess["rankings"][x], maximum, full_prefix))
    return rankings
