"""Propose sparse W4 rows from glyph routes through supplied letter blocks."""

from collections import defaultdict
import ctypes
from dataclasses import dataclass
from itertools import groupby
from pathlib import Path
import subprocess

import numpy as np

ROW_CAP = 256
HARD_SWEEPS = 6
SOFT_SWEEPS = 5
MOVE_RATE = 0.045
PSEUDOCOUNT = 24
PRIOR_BLEND = 0.30
MOVE_PENALTY = 0.4
LOW64 = (1 << 64) - 1


@dataclass(frozen=True)
class Block:
    reset: bool
    letters: tuple
    glyphs: tuple
    reads: tuple


def blocks(packet):
    sites = packet["sites"]
    for text, cipher in zip(packet["crib"], packet["ciphertext"], strict=True):
        for known, cells in groupby(enumerate(text), key=lambda cell: cell[1] is not None):
            if known:
                positions, letters = zip(*cells)
                glyphs = tuple(cipher[t] for t in positions)
                yield Block(positions[0] == 0, letters, glyphs,
                            tuple(sites[x] for x in letters))


def slots(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask ^= bit


def project(mask, arcs, full):
    out = 0
    for pos in slots(mask):
        out |= arcs[pos]
        if out == full:
            break
    return out


def transpose(arcs, n):
    inverse = [0] * n
    for start, next_sites in enumerate(arcs):
        for end in slots(next_sites):
            inverse[end] |= 1 << start
    return inverse


def after_advance(mask, n):
    return (mask >> 1) | ((mask & 1) << (n - 1))


def local_arcs(packet, routes):
    n = packet["n"]
    full = (1 << n) - 1
    fixed = {0: list(range(n))} | dict(packet["moves"])
    arcs = [[full] * n for _ in packet["sites"]]
    for x, row in fixed.items():
        arcs[x] = transpose([1 << ((s + 1) % n) for s in row], n)
    for block in routes:
        for x, u, v, g, h in zip(block.letters, block.reads, block.reads[1:],
                                  block.glyphs, block.glyphs[1:]):
            if g != h:
                arcs[x][u] &= ~(1 << v)
            else:
                arcs[x][u] &= 1 << v
                for other in range(n):
                    if other != u:
                        arcs[x][other] &= ~(1 << v)
    return arcs, fixed


def glyph_masks(block, glyph, full):
    return [(1 << read) if glyph == observed else full ^ (1 << read)
            for read, observed in zip(block.reads, block.glyphs, strict=True)]


def route_supports(block, masks, start, arcs, back_arcs, full):
    forward = [masks[0] & start]
    for x, allowed in zip(block.letters, masks[1:]):
        forward.append(project(forward[-1], arcs[x], full) & allowed)
    backward = [masks[-1]]
    for x, allowed in zip(reversed(block.letters[:-1]), reversed(masks[:-1]), strict=True):
        backward.append(project(backward[-1], back_arcs[x], full) & allowed)
    return [left & right for left, right in zip(forward, reversed(backward), strict=True)]


def clean_rectangles(pairs, n):
    """Remove conditions implied by a permutation or by a smaller rectangle."""
    candidates = sorted(pairs, key=lambda r: (r[0].bit_count() + r[1].bit_count(), r))
    minimal = []
    for u, v in candidates:
        if (u & v).bit_count() > 4 or u.bit_count() + v.bit_count() > n:
            continue
        if not any(u & left == left and v & right == right for left, right in minimal):
            minimal.append((u, v))
    return minimal


def hard_routes(packet, routes, local):
    """Overapproximate each complete solution by per-glyph path reachability."""
    n = packet["n"]
    full = (1 << n) - 1
    arcs = [row.copy() for row in local]
    reset = [full] * n
    for site, glyph in packet["names"]:
        reset[glyph] &= 1 << site
    history = []
    rectangles = []
    for _ in range(HARD_SWEEPS):
        incoming = [transpose(row, n) for row in arcs]
        next_arcs = [row.copy() for row in arcs]
        next_reset = reset.copy()
        pinned = [m for m in reset if m.bit_count() == 1]
        if len(pinned) != len(set(pinned)):
            return None, None, [], history, "colliding reset anchors"
        occupied = sum(pinned)
        for g, mask in enumerate(reset):
            if mask.bit_count() > 1:
                next_reset[g] &= ~occupied
        rectangles = [set() for _ in arcs]
        for block in routes:
            tracked = range(n) if block.reset else sorted(set(block.glyphs))
            for glyph in tracked:
                masks = glyph_masks(block, glyph, full)
                allowed = route_supports(block, masks, reset[glyph] if block.reset else full,
                                         arcs, incoming, full)
                if 0 in allowed:
                    return None, None, [], history, "no path between supplied reads"
                if block.reset:
                    next_reset[glyph] &= allowed[0]
                for x, u, v in zip(block.letters, allowed, allowed[1:]):
                    if u.bit_count() == 1:
                        next_arcs[x][u.bit_length() - 1] &= v
                    if v.bit_count() == 1:
                        for other in slots(full ^ u):
                            next_arcs[x][other] &= ~v
                    rectangles[x].add((after_advance(u, n), v))
        if 0 in next_reset or any(0 in row for row in next_arcs):
            return None, None, [], history, "empty reset or successor support"
        history.append(dict(row_arcs=[sum(m.bit_count() for m in row) for row in next_arcs],
                            reset_slots=[m.bit_count() for m in next_reset]))
        unchanged = next_arcs == arcs and next_reset == reset
        arcs, reset = next_arcs, next_reset
        if unchanged:
            break
    return arcs, reset, [clean_rectangles(row, n) for row in rectangles], history, None


def array_masks(bitmasks, n):
    return np.asarray([[bool(mask & (1 << pos)) for pos in range(n)] for mask in bitmasks])


def normalise(probs):
    return probs / np.maximum(probs.sum(axis=-1, keepdims=True), 1e-100)


def observations(block, n):
    evidence = np.ones((len(block.letters), n, n), dtype=bool)
    for frame, (glyph, site) in enumerate(zip(block.glyphs, block.reads, strict=True)):
        evidence[frame, :, site] = False
        evidence[frame, glyph, :] = False
        evidence[frame, glyph, site] = True
    return evidence


def soft_routes(routes, arcs, reset, n):
    """Pool soft path posteriors over all uses of each transition row."""
    prior = np.full((n, n), MOVE_RATE / (n - 1))
    prior[np.arange(n), (np.arange(n) - 1) % n] = 1 - MOVE_RATE
    local_prior = normalise(np.asarray([array_masks(row, n) for row in arcs]) * prior)
    probabilities = local_prior.copy()
    arrays = [observations(block, n) for block in routes]
    reset_prior = array_masks(reset, n)
    for _ in range(SOFT_SWEEPS):
        reset_messages = []
        backwards = []
        reset_log = np.zeros((n, n))
        for block, evidence in zip(routes, arrays, strict=True):
            backward = [None] * len(evidence)
            backward[-1] = normalise(evidence[-1].astype(float))
            for t in reversed(range(len(evidence) - 1)):
                backward[t] = normalise((backward[t + 1] @ probabilities[block.letters[t]].T)
                                        * evidence[t])
            backwards.append(backward)
            message = 0.5 * np.log(np.maximum(backward[0], 1e-50))
            reset_messages.append(message)
            if block.reset:
                reset_log += message
        counts = np.zeros_like(probabilities)
        uses = np.zeros(len(probabilities))
        for block, evidence, backward, message in zip(routes, arrays, backwards,
                                                       reset_messages, strict=True):
            if block.reset:
                start = reset_log - message
                prior_reset = np.exp(start - start.max(axis=1, keepdims=True)) * reset_prior
            else:
                prior_reset = np.ones((n, n))
            forward = normalise(prior_reset * evidence[0])
            for t, x in enumerate(block.letters[:-1]):
                after = forward @ probabilities[x]
                back = backward[t + 1]
                scale = np.maximum(np.sum(after * back, axis=1, keepdims=True), 1e-100)
                counts[x] += probabilities[x] * (forward.T @ (back / scale))
                uses[x] += 1
                forward = normalise(after * evidence[t + 1])
        probabilities = (1 - PRIOR_BLEND) * normalise(counts + PSEUDOCOUNT * local_prior)
        probabilities += PRIOR_BLEND * local_prior
    return counts, uses, prior


class NativeRanking:
    def __init__(self, scratch):
        library = scratch / "rp1912_rank.dylib"
        cpp = Path(__file__).with_name("rp1912_rank.cpp")
        subprocess.run(["clang++", "-O3", "-std=c++17", "-dynamiclib", str(cpp),
                        "-o", str(library)], check=True, timeout=60)
        self.library = library
        self.rank = ctypes.CDLL(str(library)).rp1912_rank
        self.rank.argtypes = [ctypes.c_int] * 3 + [ctypes.c_void_p] * 2 + [
            ctypes.c_int, ctypes.c_void_p, ctypes.c_void_p]
        self.rank.restype = ctypes.c_int

    def options(self, arcs, rectangles, weight, n, cap, width):
        permitted = np.roll(array_masks(arcs, n), -1, axis=0).astype(np.uint8)
        masks = np.asarray([(u & LOW64, u >> 64, v & LOW64, v >> 64) for u, v in rectangles],
                           dtype=np.uint64)
        weights = np.ascontiguousarray(weight, dtype=np.float64)
        output = np.empty((cap, n), dtype=np.int32)
        size = self.rank(n, cap, width, permitted.ctypes.data, weights.ctypes.data,
                         len(masks), masks.ctypes.data, output.ctypes.data)
        return output[:size].tolist()


def accepts(row, arcs, rectangles):
    n = len(row)
    return (all(arcs[(s + 1) % n] & (1 << d) for d, s in enumerate(row))
            and all(any(u & (1 << s) and v & (1 << d) for d, s in enumerate(row))
                    for u, v in rectangles))


def propose(packet, native, cap=ROW_CAP, guard=lambda: None):
    n = packet["n"]
    if not 4 <= n <= 128 or not 1 <= cap:
        raise ValueError("Unsupported W4 deck size or cap")
    routes = list(blocks(packet))
    local, fixed = local_arcs(packet, routes)
    arcs, reset, rectangles, history, contradiction = hard_routes(packet, routes, local)
    if arcs is None:
        arcs = local
        reset = [(1 << n) - 1] * n
        rectangles = [[] for _ in arcs]
    guard()
    counts, uses, prior = soft_routes(routes, arcs, reset, n)
    guard()
    scores = np.log1p(counts / (prior * (PSEUDOCOUNT + uses[:, None, None])))
    scores = np.roll(scores, -1, axis=1) - MOVE_PENALTY
    scores[:, np.arange(n), np.arange(n)] += MOVE_PENALTY
    menus, no_eligible = [], []
    for x, row in enumerate(arcs):
        guard()
        if x in fixed:
            options = [fixed[x]] if accepts(fixed[x], row, rectangles[x]) else []
        else:
            options = native.options(row, rectangles[x], scores[x], n, cap, width=4)
        if not options:
            no_eligible.append(x)
            if x in fixed:
                options = [fixed[x]] if accepts(fixed[x], local[x], []) else []
            else:
                options = native.options(local[x], [], scores[x], n, cap, width=4)
        menus.append(options)
    return menus, dict(
        blocks=len(routes), long_blocks=sum(len(b.letters) >= 3 for b in routes),
        detached_blocks=sum(not b.reset for b in routes),
        route_steps=int(uses.sum()), sweeps=history,
        rectangles=list(map(len, rectangles)), no_eligible_rows=no_eligible,
        necessary_relation_contradiction=contradiction,
    )
