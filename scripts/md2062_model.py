"""Move edits, exact native neighborhoods, and an independent physical recount."""

from collections import Counter
import ctypes as ct
from itertools import accumulate, chain, combinations
import time


def cpu():
    return time.clock_gettime(time.CLOCK_PROCESS_CPUTIME_ID)


def support(move):
    return [slot for slot, source in enumerate(move) if slot != source]


def swap(deck, a, b):
    trial = deck[:]
    trial[a], trial[b] = trial[b], trial[a]
    return trial


def left(move, a, b):
    return swap(move, move.index(a), move.index(b))


def distance(first, second):
    inverse = {source: slot for slot, source in enumerate(second)}
    links = [inverse[source] for source in first]
    seen = set()
    cycles = 0
    for slot in range(len(links)):
        if slot in seen:
            continue
        cycles += 1
        while slot not in seen:
            seen.add(slot)
            slot = links[slot]
    return len(links) - cycles


def literal(glyphs, deck, move, space, readers=27, word=20, brute=False):
    """Physical decks and exact bank choice, including negative scores for illegal moves."""
    n = len(deck)
    excluded = move.index((space - 1) % n)
    if excluded == space:
        return -1, [], []
    paths = []
    counts = Counter()
    grammar = 0
    for body in glyphs:
        state = deck[:]
        path = []
        for glyph in body:
            pos = state.index(glyph)
            path.append(pos)
            state = state[1:] + state[:1]
            if pos == space:
                state = [state[p] for p in move]
        paths.append(path)
        counts.update(path)
        grammar += sum(a == b == space for a, b in zip(path, path[1:]))
        grammar += sum(space not in path[i:i + word + 1] for i in range(len(path) - word))
    slots = [(space + i) % n for i in range(2, n - 1)]
    if brute:
        banks = [(sum(counts[p] for p in sites), sites) for sites in combinations(slots, readers - 1)
                 if excluded not in sites and all((p + 1) % n not in sites for p in sites)]
        best = max(banks, default=None)
    else:
        older = current = {0: (0, ())}
        for slot in slots:
            next_row = current.copy()
            if slot != excluded:
                for used, (weight, sites) in older.items():
                    candidate = weight + counts[slot]
                    if used < readers - 1 and candidate > next_row.get(used + 1, (-1, ()))[0]:
                        next_row[used + 1] = candidate, (*sites, slot)
            older, current = current, next_row
        best = current.get(readers - 1)
    if best is None:
        return -1, [], paths
    weight, sites = best
    return counts.total() - counts[space] - weight + grammar, [*sites, space], paths


def load_native(path):
    dll = ct.CDLL(str(path))
    ints = ct.POINTER(ct.c_int)
    bytes_ = ct.POINTER(ct.c_uint8)
    dll.md_create.argtypes = [ct.c_int] * 5 + [ints, ints]
    dll.md_create.restype = ct.c_void_p
    dll.md_destroy.argtypes = [ct.c_void_p]
    dll.md_destroy.restype = None
    dll.md_score.argtypes = [ct.c_void_p, bytes_, ints]
    dll.md_score.restype = ct.c_int
    dll.md_sweep.argtypes = [ct.c_void_p, bytes_, ints, ct.c_int, ct.c_double, ct.c_double, ints]
    dll.md_sweep.restype = ct.c_int
    return dll


class Native:
    def __init__(self, dll, glyphs, n, space, readers=27, word=20):
        self.dll = dll
        self.deck_array = ct.c_uint8 * n
        self.move_array = ct.c_int * n
        self.pairs = list(combinations(range(n), 2))
        bounds = [0, *accumulate(map(len, glyphs))]
        glyphs = list(chain.from_iterable(glyphs))
        self.handle = dll.md_create(n, readers, len(bounds) - 1, word, space,
                                    (ct.c_int * len(bounds))(*bounds), (ct.c_int * len(glyphs))(*glyphs))

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.dll.md_destroy(self.handle)

    def score(self, deck, move):
        return self.dll.md_score(self.handle, self.deck_array(*deck), self.move_array(*move))

    def sweep(self, deck, move, joint, cpu_end, awake_end):
        values = (ct.c_int * (len(self.pairs) * (1 + joint)))()
        count = self.dll.md_sweep(self.handle, self.deck_array(*deck), self.move_array(*move),
                                  joint, cpu_end, awake_end, values)
        return values[:count]


def descend(native, deck, move, joint, cpu_end, awake_end):
    """Complete each sweep before accepting a strict improvement."""
    value = native.score(deck, move)
    initial = value
    path = []
    evaluations = 0
    size = len(native.pairs)
    stop = "score-zero"
    terminal = None
    while value != 0:
        scores = native.sweep(deck, move, joint, cpu_end, awake_end)
        evaluations += len(scores)
        if len(scores) != size * (1 + joint):
            stop = "time-cap"
            break
        best = min((s for s in scores if s >= 0), default=-1)
        if best == -1 or (value >= 0 and best >= value):
            stop = "local-minimum"
            terminal = dict(lowest_neighbor=best, equal_neighbors=scores.count(value),
                            invalid_neighbors=scores.count(-1))
            break
        candidates = []
        for index, score in enumerate(scores):
            if score != best:
                continue
            a, b = native.pairs[index % size]
            trial_move = left(move, a, b) if index < size else move
            candidates.append((len(support(trial_move)), index, trial_move))
        moved, index, move = min(candidates)
        operation = "move" if index < size else "deck"
        a, b = native.pairs[index % size]
        if operation == "deck":
            deck = swap(deck, a, b)
        value = native.score(deck, move)
        assert value == best
        path.append(dict(edit=operation, pair=[a, b], index=index, score=value, support=moved))
    return dict(initial_score=initial, final_score=value, stop=stop, evaluations=evaluations,
                path=path, terminal=terminal, deck=deck, move=move)
