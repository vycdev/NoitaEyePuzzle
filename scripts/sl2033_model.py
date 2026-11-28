"""Opening-tree schedules and the native step 2033 replay-score interface."""

from collections import Counter
import ctypes as ct
from itertools import accumulate, chain, combinations, pairwise
from random import Random

INTS = ct.POINTER(ct.c_int)
BYTES = ct.POINTER(ct.c_uint8)


def set_bits(bits):
    while bits:
        lowest = bits & -bits
        yield lowest.bit_length() - 1
        bits ^= lowest


class Layout:
    def __init__(self, cipher, max_word=20):
        self.rows, self.max_word = cipher, max_word
        self.children, self.parent = [], []
        self.roots, self.paths = [], []
        trie = {}
        for body in cipher:
            parent = -1
            path = []
            for glyph in body:
                key = parent, glyph
                if key not in trie:
                    i = trie[key] = len(self.children)
                    self.children.append([])
                    self.parent.append(parent)
                    (self.roots if parent == -1 else self.children[parent]).append(i)
                parent = trie[key]
                path.append(parent)
            self.paths.append(path)
        self.size = len(trie)
        self.all = (1 << self.size) - 1
        self.at = [1 << j for j in range(self.size)]
        self.adjacent = tuple(sorted({(1 << a) | (1 << b)
                                      for path in self.paths for a, b in pairwise(path)}))
        self.runs = tuple(sorted({sum(1 << j for j in path[t:t + max_word + 1])
                                  for path in self.paths for t in range(len(path) - max_word)}))
        self.adjacent_at = [[] for _ in self.at]
        self.runs_at = [[] for _ in self.at]
        for masks, table in ((self.adjacent, self.adjacent_at), (self.runs, self.runs_at)):
            for mask in masks:
                for j in set_bits(mask):
                    table[j].append(mask)
        self._counts = None

    def pack(self, rows):
        fixed = {}
        for values, path in zip(rows, self.paths, strict=True):
            for v, j in zip(values, path, strict=True):
                if fixed.setdefault(j, bool(v)) != bool(v):
                    raise ValueError("inconsistent opening schedule")
        return sum(self.at[j] for j, flag in fixed.items() if flag)

    def unpack(self, bits):
        return [[int(bool(bits & self.at[j])) for j in path] for path in self.paths]

    def legal(self, bits):
        return all(bits & m != m for m in self.adjacent) and all(bits & m for m in self.runs)

    def edit(self, bits, moves):
        changed = bits
        for j in moves:
            changed ^= self.at[j]
        for j in moves:
            if changed & self.at[j]:
                if any(changed & m == m for m in self.adjacent_at[j]):
                    return None
            elif any(not changed & m for m in self.runs_at[j]):
                return None
        return changed

    def transitions(self, age):
        if age < self.max_word:
            yield 0, max(age, 0) + 1
        if age != 0:
            yield 1, 0

    def uniform(self, rng):
        """Exactly uniform over the assignments on the disjoint prefix trees."""
        if self._counts is None:
            self._counts = counts = [{} for _ in self.at]
            for j in reversed(range(self.size)):
                for age in range(-1, self.max_word + 1):
                    options = []
                    for flag, next_age in self.transitions(age):
                        weight = 1
                        for child in self.children[j]:
                            weight *= counts[child][next_age][0]
                        options.append((flag, next_age, weight))
                    counts[j][age] = sum(weight for _, _, weight in options), options
        bits = 0
        pending = [(j, -1) for j in self.roots]
        while pending:
            j, age = pending.pop()
            total, options = self._counts[j][age]
            draw = rng.randrange(total)
            for flag, next_age, weight in options:
                if draw < weight:
                    bits |= self.at[j] * flag
                    pending.extend((child, next_age) for child in self.children[j])
                    break
                draw -= weight
        return bits

    def shell(self, truth, distance, rng):
        """Monotone legal Hamming walks, with a fair choice of sign when both exist."""
        candidates = [list(set_bits(self.all ^ truth)), list(set_bits(truth))]
        for rejected in range(1000):
            bits = truth
            for _ in range(distance):
                for sign in (direction := rng.randrange(2), direction ^ 1):
                    pool = candidates[sign].copy()
                    while pool:
                        index = rng.randrange(len(pool))
                        j = pool[index]
                        pool[index] = pool[-1]
                        pool.pop()
                        if (bits ^ truth) & self.at[j]:
                            continue
                        changed = self.edit(bits, (j,))
                        if changed is not None:
                            bits = changed
                            break
                    else:
                        continue
                    break
                else:
                    break
            else:
                return bits, rejected
        raise ValueError(f"no sampled legal Hamming walk of length {distance}")

    def closer(self, bits, truth, rng):
        """Every legal flip or swap that strictly decreases decision Hamming distance."""
        wrong = list(set_bits(bits ^ truth))
        rng.shuffle(wrong)
        for j in wrong:
            if self.edit(bits, (j,)) is not None:
                yield (j,)
        adds, drops = ([j for j in wrong if bool(bits & self.at[j]) == value]
                       for value in (False, True))
        pairs = [(a, b) for a in adds for b in drops]
        rng.shuffle(pairs)
        for a, b in pairs:
            if self.edit(bits, (a, b)) is not None:
                yield a, b

    def proposal(self, bits, rng, kind):
        """Symmetric proposals on fixed decision and edge sets, with illegal draws rejected."""
        if kind == "flip":
            moves = (rng.randrange(self.size),)
        elif kind == "shift":
            moves = tuple(set_bits(rng.choice(self.adjacent)))
        elif kind == "swap":
            moves = tuple(rng.sample(range(self.size), 2))
        else:
            raise ValueError(kind)
        if len(moves) == 2 and bool(bits & self.at[moves[0]]) == bool(bits & self.at[moves[1]]):
            return None
        new_bits = self.edit(bits, moves)
        return None if new_bits is None else (moves, new_bits)


def native(path):
    dll = ct.CDLL(str(path))
    dll.sl_create.argtypes = [ct.c_int] * 4 + [INTS] * 4 + [ct.c_double]
    dll.sl_create.restype = ct.c_void_p
    dll.sl_destroy.argtypes = [ct.c_void_p]
    dll.sl_destroy.restype = None
    dll.sl_score.argtypes = [ct.c_void_p, BYTES, INTS, ct.c_int]
    dll.sl_score.restype = ct.c_int
    dll.sl_witness.argtypes = [ct.c_void_p, INTS, INTS, INTS]
    dll.sl_witness.restype = ct.c_int
    dll.sl_stats.argtypes = [ct.c_void_p, ct.POINTER(ct.c_uint64)]
    dll.sl_stats.restype = None
    return dll


class Scorer:
    def __init__(self, dll, layout, move, readers, deadline):
        self.dll, self.layout = dll, layout
        self.move = move
        self.cards, self.readers = len(move), readers
        rows = layout.rows
        flat = list(chain.from_iterable(rows))
        if (not 2 <= len(move) <= 83 or sorted(move) != list(range(len(move))) or
                not 1 <= readers <= len(move) or not rows or any(not row for row in rows) or
                not all(0 <= g < len(move) for g in flat) or len(flat) >= 65536):
            raise ValueError("invalid replay packet")
        ids = list(chain.from_iterable(layout.paths))
        offsets = [0, *accumulate(map(len, rows))]
        inputs = [(ct.c_int * len(values))(*values) for values in (offsets, flat, ids, move)]
        self.handle = dll.sl_create(self.cards, readers, len(rows), layout.size, *inputs, deadline)
        if not self.handle:
            raise MemoryError("native scorer")
        self.edits = (ct.c_int * 2)()
        self.value = None

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.dll.sl_destroy(self.handle)
        self.handle = None

    def _run(self, bits, n):
        self.value = self.dll.sl_score(self.handle, bits, self.edits if n else None, n)
        if self.value < 0:
            raise TimeoutError("native score or exact-fit deadline")
        return self.value

    def load(self, bits):
        self.bits = bits
        values = (ct.c_uint8 * self.layout.size)(
            *(int(bool(bits & mask)) for mask in self.layout.at))
        return self._run(values, 0)

    def flip(self, moves):
        assert 0 < len(moves) <= len(self.edits) and len(moves) == len(set(moves))
        for k, j in enumerate(moves):
            self.edits[k] = j
            self.bits ^= self.layout.at[j]
        return self._run(None, len(moves))

    def witness(self):
        deck, bank, sep = (ct.c_int * self.cards)(), (ct.c_int * self.readers)(), ct.c_int()
        if self.dll.sl_witness(self.handle, deck, bank, ct.byref(sep)):
            return list(deck), list(bank), sep.value
        return None

    def stats(self):
        raw = (ct.c_uint64 * 2)()
        self.dll.sl_stats(self.handle, raw)
        return dict(exact_probes=raw[0], exact_nodes=raw[1])


def brute_schedules(layout, move, readers):
    """Independent physical deck/bank enumeration, with no score or paths."""
    from itertools import permutations

    n = len(move)
    banks = [(set(occupied), s)
             for occupied in combinations(range(n), readers)
             if all((p + 1) % n not in occupied for p in occupied)
             for s in occupied if (s - 1) % n not in [move[p] for p in occupied]]
    legal = set()
    for deck in permutations(range(n)):
        for occupied, sep in banks:
            flags = []
            for row in layout.rows:
                state = list(deck)
                trace = []
                previous = False
                run = 0
                for glyph in row:
                    site = state.index(glyph)
                    space = site == sep
                    if site not in occupied or (space and previous):
                        break
                    run = 0 if space else run + 1
                    if run > layout.max_word:
                        break
                    previous = space
                    trace.append(space)
                    state = state[1:] + state[:1]
                    if space:
                        state = [state[p] for p in move]
                else:
                    flags.append(trace)
                    continue
                break
            if len(flags) == len(layout.rows):
                legal.add(layout.pack(flags))
    from math import factorial
    return legal, len(banks) * factorial(n)


def grade_reference(layout, bits, move, legal):
    """Literal path composition and Counter maxima. Legal comes from brute force."""
    if legal:
        return 0
    paths = []
    n = len(move)
    for row, flags in zip(layout.rows, layout.unpack(bits), strict=True):
        origins = list(range(n))
        for glyph, space in zip(row, flags, strict=True):
            paths.append((glyph, space, origins))
            shifted = origins[1:] + origins[:1]
            origins = [shifted[p] for p in move] if space else shifted
    result = []
    for s in range(n):
        bad_site = move.index((s - 1) % n)
        yes = Counter((g, origin[s]) for g, space, origin in paths if space)
        no = Counter((g, o) for g, space, origin in paths if not space
                     for o in {origin[s], origin[bad_site]})
        column = sum(max((yes[g, o] for g in range(n)), default=0) for o in range(n))
        row = sum(max(0, max(yes[g, o] - no[g, o] for o in range(n))) for g in range(n))
        result.append(max(1, 2 * (2 * yes.total() - column - row)))
    return min(result)


def wrong_moves(move, seed):
    rng = Random(seed)
    active = [i for i, p in enumerate(move) if i != p]
    assert len(active) == 16
    n = len(move)
    while True:
        support = rng.sample(range(n), 16)
        shuffled = rng.sample(support, len(support))
        if all(p != q for p, q in zip(support, shuffled, strict=True)):
            random_move = list(range(n))
            for p, q in zip(support, shuffled, strict=True):
                random_move[p] = q
            if random_move != move:
                break
    while True:
        subset = rng.sample(active, 4)
        similar = move.copy()
        for p, q in zip(subset, subset[1:] + subset[:1], strict=True):
            similar[p] = move[q]
        if all(similar[p] != p for p in active):
            assert sum(similar[p] == move[p] for p in active) == 12
            return random_move, similar
