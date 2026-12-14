"""Two independent decoders. In the first, deck[slot] is a label.
In the second, pos[label] is a slot and all updates are scatters.
"""
from operator import itemgetter
from inputs703 import EN, FI, RANGES, RANKS, reset

SPREAD = frozenset(RANKS)
SELECTORS = ('rank', 'zero', 'clock')


def gather_scan(panels, deck, start, swap, ops, selector, length):
    """Emit every forced rank needed for packet support OR any literal test."""
    used = set()
    stop = None
    traces, errors = [], []
    for i, panel in enumerate(panels):
        cards = reset(deck, panel[start-1], swap)
        trace = bytearray()
        bad = [None, None, None]
        for t, c in enumerate(panel[start:]):
            r = cards.index(c)
            trace.append(r)
            if bad[0] is None and not 1 <= r <= 27:
                bad[0] = (t, r)
            if bad[1] is None and not 1 <= r <= 30:
                bad[1] = (t, r)
            if bad[2] is None and r not in SPREAD:
                bad[2] = (t, r)
            if stop is None:
                if r:
                    used.add(r)
                if not r or len(used) > 37:
                    stop = (i, t, r, len(used))
            if stop and all(bad):
                break
            row = r if selector == 'rank' else 0 if selector == 'zero' else t % length % 83
            a = list(cards)
            a[0], a[r] = a[r], a[0]
            cards = (c,) + ops[row](a)
        errors.append(tuple(e or (len(trace), 255) for e in bad))
        traces.append(bytes(trace))
    return traces, errors, stop or (255, 255, 255, len(used))


def scatter_scan(panels, deck, start, swap, tables, selector, length):
    """Track all positions with translation tables. Compute first faults afterwards."""
    mask, failure = 0, None
    prefixes, errors = [], []
    sets = [set(range(1, 28)), set(range(1, 31)), {1 + 81*j//29 for j in range(30)}]
    legal = [sum(1 << m for m, slots in enumerate(sets) if j in slots) for j in range(83)]
    for i, msg in enumerate(panels):
        pos = bytearray(map(deck.index, range(83)))
        held = deck[0]
        if swap:
            prev = msg[start-1]
            pos[held], pos[prev] = pos[prev], 0
            held = prev
        live = 7
        out = bytearray()
        tick = 0
        for c in msg[start:]:
            x = pos[c]
            live &= legal[x]
            if failure is None:
                mask |= (1 << x) & ~1
                n = bin(mask).count('1')
                if x == 0 or n == 38:
                    failure = (i, len(out), x, n)
            out.append(x)
            if failure is not None and not live:
                break
            # old held card goes to x, the read card is now held.
            pos[held], pos[c] = x, 0
            held = c
            k = {'zero': 0, 'clock': tick - 83*(tick//83), 'rank': x}[selector]
            pos = pos.translate(tables[k])
            tick += 1
            if tick == length:
                tick = 0
        errors.append(tuple(next(((t, r) for t, r in enumerate(out) if r not in slots),
                                 (len(out), 255)) for slots in sets))
        prefixes.append(bytes(out))
    return prefixes, errors, failure or (255, 255, 255, bin(mask).count('1'))


def forward(frame, deck, swap, dest, selector, length, ranks):
    """Physical list encryption by scattering each tail card to its new slot."""
    d = list(deck)
    if swap:
        j = deck.index(frame[-1])
        d[j], d[0] = d[0], frame[-1]
    ciphertext = list(frame)
    for t, r in enumerate(ranks):
        assert 1 <= r <= 82
        ciphertext.append(d[r])
        row = {'zero': 0, 'clock': t % length % 83, 'rank': r}[selector]
        nxt = [None]*83
        nxt[0] = d[r]
        for src, dst in enumerate(dest[row], 1):
            nxt[dst] = d[src if src != r else 0]
        d = nxt
    return tuple(ciphertext)


def prepare(gather, dest):
    return tuple(itemgetter(*row) for row in gather), tuple(
        bytes((0,) + row) + bytes(range(83, 256)) for row in dest)


def decode(two, deck, start, swap, prepared, selector, length):
    a = gather_scan(two[0], deck, start, swap, prepared[0], selector, length)
    b = scatter_scan(two[1], deck, start, swap, prepared[1], selector, length)
    assert a == b, (start, swap, selector, length, a, b)
    return a


def naming(w, alpha, mixed):
    """Separate keyword-first order using sorted first-occurrence indices."""
    return ''.join(sorted(alpha, key=(w + alpha).index)) if mixed else alpha


def render(trace, order, idx):
    return ''.join(order[RANGES[idx].index(r)] for r in trace)


def encrypt_text(text, w, mixed, idx, *args):
    order = naming(w, (EN, FI, FI)[idx], mixed)
    return forward(*args, [RANGES[idx][order.index(c)] for c in text])
