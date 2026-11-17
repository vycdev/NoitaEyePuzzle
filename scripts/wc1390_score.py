"""Frozen character scores, boundary beam, and R2 selection."""
from functools import lru_cache

from wc1390_packet import packed, tables
import numpy as np

BASE = 27
SPACE = 26
BEAM = 1024
MAX_ADDED = 48
MAX_TESTED = 20
DOMINANCE = 0.05
FLOOR = -2.46
OFFSETS = [sum(BASE**j for j in range(1, k)) for k in range(6)]


@lru_cache
def table(language, order):
    return np.memmap(tables()[language, order], dtype="<f8", mode="r")


def code_of(items):
    code = 0
    for x in items:
        code = code * BASE + x
    return code


def score_lines(language, lines, crib, order):
    tab = table(language, order)
    total = 0.0
    count = 0
    for row, known in zip(lines, crib, strict=True):
        code = 0
        for t, (letter, observed) in enumerate(zip(row, known, strict=True)):
            code = (BASE * code + letter) % BASE**order
            if observed < 0:
                total += float(tab[OFFSETS[min(order, t + 1)] + code])
                count += 1
    return total / max(1, count)


def ending_count(prefix):
    return 1 if not prefix or prefix[-1] == SPACE else 2


def completion(prefix, body):
    left = ending_count(prefix)
    for end in range(len(prefix), len(body)):
        if body[end] == SPACE:
            left -= 1
            if left == 0:
                return bytes(body[len(prefix):end+1])
    return None


def beam(prefix, language, available):
    """Keep the best partial strings by depth and remaining spaces."""
    tab = table(language, 5)
    remaining_spaces = ending_count(prefix)
    active = {remaining_spaces: [(0.0, b"", code_of(prefix[-4:]))]}
    finished = []
    for depth in range(1, min(available, MAX_ADDED) + 1):
        offset = OFFSETS[min(5, len(prefix) + depth)]
        expanded = {left: [] for left in active}
        for left, states in active.items():
            if not states:
                continue
            codes = np.asarray([row[2] for row in states], dtype=np.int64)
            scores = np.asarray([row[0] for row in states])[:, None]
            scores = scores + tab[offset + BASE * codes[:, None] + np.arange(BASE)]
            # Each stratum contributes at most BEAM surviving continuations.
            letters = scores[:, :SPACE].ravel()
            top = np.argsort(-letters, kind="stable")[:BEAM]
            for index in top:
                parent, x = divmod(int(index), SPACE)
                _, suffix, code = states[parent]
                expanded[left].append((float(letters[index]), suffix + bytes([x]),
                                       (code * BASE + x) % BASE**4))
            for i, (_, suffix, code) in enumerate(states):
                if (suffix or prefix) and (suffix or prefix)[-1] != SPACE:
                    ended = suffix + bytes([SPACE])
                    total = float(scores[i, SPACE])
                    if left == 1:
                        finished.append((ended, total / depth))
                    else:
                        expanded.setdefault(left - 1, []).append(
                            (total, ended, (code * BASE + SPACE) % BASE**4))
        active = {left: sorted(rows, key=lambda x: (-x[0], x[1]))[:BEAM]
                  for left, rows in expanded.items()}
    return sorted(finished, key=lambda row: (-row[1], row[0]))


def select_r2(witnesses, packet):
    """R2 uses stable S order, top-20 modal text and the frozen four-gram floor."""
    if not witnesses:
        return None, {}
    ranked = sorted(witnesses, key=lambda w: -w["S_unknown_mean"])[:20]
    entries = []
    for witness in ranked:
        lines = witness["plaintext"]
        s = score_lines(packet.language, lines, packet.crib, 5)
        assert abs(s - witness["S_unknown_mean"]) < 1e-10
        entries.append(np.frombuffer(packed(lines), dtype=np.uint8))
    texts = np.array(entries)
    modes = []
    for column in texts.T:
        counts = np.bincount(column, minlength=BASE)
        modes.append(next(x for x in column if counts[x] == counts.max()))
    index = int(np.argmin(np.count_nonzero(texts != modes, axis=1)))
    max_distance = int(np.count_nonzero(texts != texts[index], axis=1).max())
    chosen = ranked[index]
    old4 = score_lines(packet.language, chosen["plaintext"], packet.crib, 4)
    meta = {"top_k": len(ranked), "max_distance": max_distance,
            "score_s": chosen["S_unknown_mean"], "old4": old4}
    if max_distance > 0.02 * texts.shape[1] or old4 < FLOOR:
        return None, meta
    return chosen, meta
