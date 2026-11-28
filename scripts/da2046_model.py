"""Physical replay, literal score recounts, and the native deck scorer."""

from collections import Counter
import ctypes as ct
from itertools import accumulate, chain, combinations, pairwise

INTS = ct.POINTER(ct.c_int)
BYTES = ct.POINTER(ct.c_uint8)
COUNTERS = ct.POINTER(ct.c_uint64)


def native(path):
    dll = ct.CDLL(str(path))
    dll.da_create.argtypes = [ct.c_int] * 5 + [INTS] * 3
    dll.da_create.restype = ct.c_void_p
    dll.da_destroy.argtypes = [ct.c_void_p]
    dll.da_destroy.restype = None
    dll.da_score.argtypes = [ct.c_void_p, BYTES, ct.c_int, INTS]
    dll.da_score.restype = ct.c_int
    dll.da_stats.argtypes = [ct.c_void_p, COUNTERS]
    dll.da_stats.restype = None
    dll.da_search.argtypes = [ct.c_void_p, ct.c_int, ct.c_uint64, ct.c_double, ct.c_double,
                              BYTES, INTS, COUNTERS, ct.POINTER(ct.c_double)]
    dll.da_search.restype = ct.c_int
    return dll


class Scorer:
    def __init__(self, dll, rows, move, advance=1, readers=27, max_word=20):
        self.dll = dll
        self.n = n = len(move)
        self.deck_type = ct.c_uint8 * n
        offsets = [0, *accumulate(map(len, rows))]
        glyphs = list(chain.from_iterable(rows))
        if (not 2 <= n <= 83 or sorted(move) != list(range(n)) or not 1 <= advance < n
                or not 1 <= readers <= n or max_word < 1 or not rows or any(not row for row in rows)
                or not all(0 <= glyph < n for glyph in glyphs)):
            raise ValueError("Invalid forced-replay packet")
        arrays = [(ct.c_int * len(values))(*values) for values in (offsets, glyphs, move)]
        self.handle = dll.da_create(n, readers, len(rows), max_word, advance, *arrays)
        self.cached = False

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.dll.da_destroy(self.handle)

    def score(self, deck, mode=0):
        if mode == 2 and not self.cached:
            raise ValueError("No baseline deck cached")
        if mode == 1:
            self.cached = True
        site = ct.c_int()
        value = self.dll.da_score(self.handle, self.deck_type(*deck), mode, ct.byref(site))
        return value, site.value

    def stats(self):
        out = (ct.c_uint64 * 3)()
        self.dll.da_stats(self.handle, out)
        return dict(zip(("evaluations", "incremental_evaluations", "incremental_suffix_cells"), out))

    def search(self, seed, cpu_budget, deadline):
        deck, site = self.deck_type(), ct.c_int()
        out, cpu = (ct.c_uint64 * 3)(), ct.c_double()
        value = self.dll.da_search(self.handle, self.n, seed, cpu_budget, deadline, deck,
                                   ct.byref(site), out, ct.byref(cpu))
        if value < 0:
            raise RuntimeError(f"Deck search failed with scorer status {value}")
        return dict(score=value, separator=site.value, deck=list(deck), cpu_s=cpu.value,
                    **dict(zip(("proposals", "accepts", "starts"), out)), **self.stats())


def bank_options(move, readers, advance):
    n = len(move)
    for bank_tuple in combinations(range(n), readers):
        bank = set(bank_tuple)
        if any((p + 1) % n in bank for p in bank):
            continue
        for s in bank_tuple:
            if all((move[p] + advance) % n != s for p in bank):
                yield s, bank


def trace(rows, deck, move, separator, advance=1):
    paths = []
    for body in rows:
        state = list(deck)
        reads = []
        for g in body:
            p = state.index(g)
            reads.append(p)
            state = state[advance:] + state[:advance]
            if p == separator:
                state = [state[src] for src in move]
        paths.append(reads)
    return paths


def ties(rows):
    """List each nonrepresentative occurrence of a native ciphertext prefix."""
    first = {}
    for b, row in enumerate(rows):
        for t in range(len(row)):
            cell = b, t
            reference = first.setdefault(tuple(row[:t + 1]), cell)
            if reference != cell:
                yield reference, cell


def violations(paths, separator, max_word, opening):
    adjacencies = sum(a == b == separator for path in paths for a, b in pairwise(path))
    windows = sum(separator not in path[i:i + max_word + 1]
                  for path in paths for i in range(len(path) - max_word))
    mismatches = sum((paths[b][t] == separator) != (paths[q][k] == separator)
                     for ((b, t), (q, k)) in opening)
    return adjacencies + windows + mismatches


def reference(rows, deck, move, readers=27, max_word=20, advance=1, banks=None):
    """Recount every site with moving glyph arrays and an independent bank optimizer."""
    n = len(deck)
    opening = list(ties(rows))
    best = None
    for s in range(n):
        blocked = move.index((s - advance) % n)
        if blocked == s:
            continue
        paths = trace(rows, deck, move, s, advance)
        counts = Counter(chain.from_iterable(paths))
        if banks is None:
            dp = [{0: (0, ())}, {0: (0, ())}]
            for delta in range(2, n - 1):
                p = (s + delta) % n
                step = dp[-1].copy()
                if p != blocked:
                    for size, (weight, members) in dp[-2].items():
                        if size + 1 < readers and (size + 1 not in step or
                                                    weight + counts[p] > step[size + 1][0]):
                            step[size + 1] = weight + counts[p], (*members, p)
                dp = [dp[-1], step]
            if readers - 1 not in dp[-1]:
                continue
            weight, members = dp[-1][readers - 1]
            bank = sorted((*members, s))
            cost = sum(counts.values()) - counts[s] - weight
        else:
            if not banks[s]:
                continue
            cost, bank = min((sum(w for p, w in counts.items() if p not in bank), sorted(bank))
                             for bank in banks[s])
        value = cost + violations(paths, s, max_word, opening)
        if best is None or value < best[0]:
            best = value, s, bank, paths
    return (-1, -1, None, None) if best is None else best


def brute_legal(rows, deck, move, max_word, legal_banks):
    """A bank-first decoder enumerating legal keys without using the graded recount."""
    found = False
    for separator, bank in legal_banks:
        for row in rows:
            state = list(deck)
            age = -1
            for g in row:
                p = state.index(g)
                if p not in bank:
                    break
                state = state[1:] + state[:1]
                if p == separator:
                    if age == 0:
                        break
                    state = [state[src] for src in move]
                    age = 0
                else:
                    age = max(age, 0) + 1
                    if age > max_word:
                        break
            else:
                continue
            break
        else:
            found = True
    return found


def swap_cycles(deck, truth):
    place = {g: pos for pos, g in enumerate(truth)}
    cycles = []
    seen = set()
    for pos in range(len(deck)):
        if pos in seen:
            continue
        cycle = []
        while pos not in seen:
            cycle.append(pos)
            seen.add(pos)
            pos = place[deck[pos]]
        cycles.append(cycle)
    return cycles


def distance(deck, truth):
    return len(deck) - len(swap_cycles(deck, truth))


def neighbors(deck, truth, rng):
    pairs = [pair for cycle in swap_cycles(deck, truth) for pair in combinations(cycle, 2)]
    rng.shuffle(pairs)
    return pairs


def shell(truth, steps, rng):
    deck = list(truth)
    for _ in range(steps):
        group = {pos: j for j, cycle in enumerate(swap_cycles(deck, truth)) for pos in cycle}
        while True:
            a, b = rng.sample(range(len(deck)), 2)
            if group[a] != group[b]:
                deck[a], deck[b] = deck[b], deck[a]
                break
    assert distance(deck, truth) == steps
    return deck


def cascade(left, right, a, b):
    return sum((p == a) != (q == b)
               for row, other in zip(left, right, strict=True) for p, q in zip(row, other, strict=True))
