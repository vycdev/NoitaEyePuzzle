"""W691 implementation B, written separately from w691lib: the stream is computed by affine jumps from the seed
(draw k never depends on draw k-1 in code), permutations are applied as scatter maps built from recorded swap lists,
and the cipher runs FORWARD from plaintext ranks with an explicit physical deck. No call into w691lib."""

M32 = 1 << 32
LA, LC = 214013, 2531011
N = 83

# jump table: T[b] = affine map (a, c) for 2^b steps, x -> a*x + c mod 2^32
_T = [(LA, LC)]
for _ in range(40):
    a, c = _T[-1]
    _T.append((a * a % M32, (a * c + c) % M32))


def state_after(seed, k):
    """LCG state after k steps from seed, by affine jump."""
    x = seed % M32
    b = 0
    while k:
        if k & 1:
            a, c = _T[b]
            x = (a * x + c) % M32
        k >>= 1
        b += 1
    return x


class JumpStream:
    def __init__(self, seed):
        self.seed = seed
        self.k = 0

    def draw_mod(self, m):
        self.k += 1
        return ((state_after(self.seed, self.k) >> 16) & 0x7FFF) % m


def swap_list(n, stream, kind):
    """Record the (i, j) swaps the loop would make on a list of length n."""
    steps = []
    for _ in range(2 if kind.endswith("2") else 1):
        idx = range(n - 1, 0, -1) if kind.startswith("desc") else range(1, n)
        for i in idx:
            steps.append((i, stream.draw_mod(i + 1)))
    return steps


def permuted(src, steps):
    """Result of applying the recorded swaps to src, computed as a scatter of source slots to destinations."""
    n = len(src)
    where = list(range(n))            # where[k] = current slot of the item that started at slot k
    holder = list(range(n))           # holder[slot] = original index currently in slot
    for i, j in steps:
        a, b = holder[i], holder[j]
        holder[i], holder[j] = b, a
        where[a], where[b] = j, i
    out = [None] * n
    for k in range(n):
        out[where[k]] = src[k]
    return out


def bank(machine, kind, seed):
    st = JumpStream(seed)
    if machine == "gak":
        tail = permuted(list(range(1, N)), swap_list(N - 1, st, kind))
        return [0] + tail
    if machine == "pos":
        rows = []
        for r in range(N):
            rest = [a for a in range(N) if a != r]
            rows.append([r] + permuted(rest, swap_list(N - 1, st, kind)))
        return rows
    if machine == "site":
        order = permuted(list(range(1, N)), swap_list(N - 1, st, kind))
        qs = [list(range(N))]
        for s in order:
            q = permuted(list(range(N)), swap_list(N, st, kind))
            q = [s] + [q[0] if v == s else v for v in q[1:]] if q[0] != s else q
            qs.append(q)
        return qs
    return None


def gather_as_scatter(deck, row):
    """new[k] = deck[row[k]], done physically by sending each old slot to its destination."""
    dest = [None] * N
    for k, src in enumerate(row):
        dest[src] = k
    new = [None] * N
    for old_slot, card in enumerate(deck):
        new[dest[old_slot]] = card
    return new


def encrypt_panel(machine, kind, bk, deck0, ranks, seed):
    deck = list(deck0)
    out = []
    st = JumpStream(seed) if machine == "gakfresh" else None
    if machine == "site":
        site_of = [q[0] for q in bk]
    for x in ranks:
        if machine == "site":
            slot = site_of[x]
            out.append(deck[slot])
            deck = gather_as_scatter(deck, bk[x])
        else:
            out.append(deck[x])
            if machine == "pos":
                deck = gather_as_scatter(deck, bk[x])
            else:
                t = list(range(N))
                t[0], t[x] = t[x], t[0]
                tail = bk if machine == "gak" else [0] + permuted(list(range(1, N)), swap_list(N - 1, st, kind))
                deck = gather_as_scatter(deck, [t[q] for q in tail])
        assert deck[0] == out[-1]
    return out


def deal(stop):
    """Independent PM deal with Schrage steps and remainder-comparison rounding."""
    p = 2147483647
    s = 234899046
    d = list(range(N))
    for i in range(82, 82 - stop, -1):
        hi, lo = divmod(s, 127773)
        s = 16807 * lo - 2836 * hi
        if s <= 0:
            s += p
        q, rem = divmod(i * s, p)
        j = q + (1 if 2 * rem >= p else 0)
        d[i], d[j] = d[j], d[i]
    return d, s
