"""Independent arithmetic, physical lists and direct rejection. No W675 imports."""
import csv
import json
from pathlib import Path

P = 2**31 - 1
S = 234899046
ROOT = Path(__file__).resolve().parents[3]


def step(x):
    a, b = divmod(x, 127773)
    z = 16807*b - 2836*a
    return z + P if z <= 0 else z


def swap_tape(x, stride):
    tape = []
    for i in range(82, 82-stride, -1):
        x = step(x)
        j, r = divmod(i*x, P)
        tape.append((i, j + int(2*r > P)))
    return tape, x


def apply(tape, deck=range(83)):
    a = list(deck)
    for i, j in tape:
        a[i], a[j] = a[j], a[i]
    return bytes(a)


def deal(x=S, check=False):
    swaps, h = swap_tape(x, 82)
    d, d9 = apply(swaps), apply(swaps[:9])
    assert d[74:] == d9[74:]
    if check:
        raw = []
        u = x
        alt = []
        for i, j in swaps:
            u = step(u)
            raw.append(u)
            alt.append((i, (i+1)*u//P))
        doc = json.loads((ROOT/'results/work/W671/deck.json').read_text())
        data = dict(p=P, multiplier=16807, initial_state=x, raw_draws=raw,
                    i='82 down to 1', j=[j for _, j in swaps], deck=list(d),
                    state_after_shuffle=h, c0_by_id=list(d[74:]), match=True,
                    random_inclusive_j=[j for _, j in alt], inclusive_tail=list(apply(alt)[74:]),
                    differing_draw_numbers=[k+1 for k, (a, b) in enumerate(zip(swaps,alt)) if a!=b])
        assert data == doc and h == 278659395 and x == S
    return {'D9': d9, 'D': d}


def corpus():
    names = [name+str(i) for i in range(1,6) for name in ('east','west')][:9]
    by_name = {s: [] for s in names}
    with (ROOT/'data/derived/trigrams.csv').open() as f:
        for r in csv.DictReader(f):
            v = by_name[r['message']]
            assert int(r['index']) == len(v)
            val = int(r['digits_base5'], 5)
            assert val == int(r['value'])
            v.append(val)
    obj = json.loads((ROOT/'data/derived/messages.json').read_text())['messages']
    for k,name in enumerate(names):
        assert obj[name]['engine_id'] == k
        rows = obj[name]['rows']
        rec = []
        for u,v in zip(rows[::2],rows[1::2]):
            # Strings also work when rows are stored as lists of digits.
            for j in range(0,len(u),3):
                rec.append(25*int(u[j])+5*int(u[j+1])+int(v[j]))
                if j+2 < len(v):
                    rec.append(25*int(v[j+2])+5*int(v[j+1])+int(u[j+2]))
        assert rec == by_name[name] == obj[name]['values']
        assert 3*len(rec) == sum(map(len,rows))
    return list(map(bytes,by_name.values()))


def forward(seed, stride, invert, size, limit=10000):
    """Stop *at* acceptance, report indexes of kept rows and all tops."""
    selected, rows, tops = [], [], []
    while len(rows) < size and len(tops) < limit:
        tape, seed = swap_tape(seed, stride)
        q = apply(reversed(tape) if invert else tape)
        tops.append(q[0])
        if q[0] == 0 or any(r[0] == q[0] for r in rows):
            continue
        selected.append(len(tops))
        rows.append(q)
    return seed, selected, rows, tops


def all_starts(tops, sizes):
    """Try EVERY cut in chronological order, accepting only first occurrences."""
    out = {a: [] for a in sizes}
    for i in range(len(tops)):
        taken = {0}
        for j in range(i,len(tops)):
            r = tops[j]
            if r in taken:
                continue
            taken.add(r)
            if j == len(tops)-1 and len(taken)-1 in out:
                out[len(taken)-1].append(len(tops)-i)
    return {a: v[::-1] for a,v in out.items()}


def history(terminal, stride, length):
    """Independent forward roll from the farthest cut. Share common suffixes."""
    x = terminal * pow(pow(16807, length*stride, P), P-2, P) % P
    starts, q, inv = [], [], []
    for _ in range(length):
        starts.append(x)
        tape, x = swap_tape(x, stride)
        q.append(apply(tape))
        inv.append(apply(reversed(tape)))
    assert x == terminal
    return starts, q, inv


def decode(deck, rows, body):
    """Ask each row for its emission. No inverse positions."""
    plain = []
    for c in body:
        choices = [i for i,q in enumerate(rows) if deck[q[0]] == c]
        if not choices:
            return bytes(plain), deck.index(c)
        i, = choices
        plain.append(i)
        deck = [deck[j] for j in rows[i]]
        assert deck[0] == c
    return bytes(plain), None


def encrypt(deck, rows, pt):
    # Move every old card to its destination by scatter, then observe new top.
    dest = [tuple(q.index(a) for a in range(len(q))) for q in rows]
    wire = bytearray()
    for i in pt:
        nxt = [None]*len(deck)
        for x,y in enumerate(dest[i]):
            nxt[y] = deck[x]
        wire.append(nxt[0])
        deck = nxt
    return bytes(wire)
