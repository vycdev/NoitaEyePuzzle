"""W717 library: keyword directories assigning generator rows to emitted cards.

Two independent decoders:
  physical()  -- Python list deck, stable extraction by pop/insert, gather by row (rows from fy()).
  positions() -- slot-by-card bytes, bytes.translate, rows from jump-ahead arithmetic (dest form).
Known key material only. Run with python -I from the work folder.
"""
import csv
import json
import re
import unicodedata
from functools import lru_cache
from pathlib import Path

HERE = Path(__file__).resolve().parent
# Work-folder copies under src/; in the repository (scripts/work/W717) fall back to the repository root.
SRC = HERE / 'src' if (HERE / 'src').exists() else HERE.parents[2]
P, S, G = 2147483647, 234899046, 16807
I = bytes(range(83))
NAMES = 'E1 W1 E2 W2 E3 W3 E4 W4 E5'.split()
JSON_NAMES = 'east1 west1 east2 west2 east3 west3 east4 west4 east5'.split()
LETTERS = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
BOOKS = {'ENlast': LETTERS + ' ', 'ENfirst': ' ' + LETTERS,
         'FIlast': LETTERS + 'ÅÄÖ ', 'FIfirst': ' ' + LETTERS + 'ÅÄÖ'}
# Rejoin windows (zero-based c, inclusive) where E1 and W1 agree after their fork at c25.
WINDOWS = ((29, 32), (37, 49))


# ---------------------------------------------------------------- generator (engine 1)
def fy(s, source):
    a = bytearray(source)
    for i in range(len(a) - 1, 0, -1):
        s = s * G % P
        j = (i * s + P // 2) // P
        a[i], a[j] = a[j], a[i]
    return bytes(a), s


@lru_cache(None)
def materials(stop):
    """B after `stop` swaps of the identity, and the 83 gather rows (slot 0 fixed)."""
    deck, s = bytearray(I), S
    for i in range(82, 82 - stop, -1):
        s = s * G % P
        j = (i * s + P // 2) // P
        deck[i], deck[j] = deck[j], deck[i]
    rows = []
    for _ in range(83):
        tail, s = fy(s, I[1:])
        rows.append(b'\0' + tail)
    return bytes(deck), tuple(rows), s


# ---------------------------------------------------------------- generator (engine 2)
def state(t):
    return S * pow(G, t, P) % P


def draw(t, i):
    q, rem = divmod(i * state(t), P)
    return q + (2 * rem > P)


def inverse(v):
    out = bytearray(len(v))
    for j, x in enumerate(v):
        out[x] = j
    return bytes(out)


@lru_cache(None)
def materials2(stop):
    """Slot-of-card for B, and for each row the destination slot of a slot under a gather."""
    pos = list(I)
    for t in range(stop, 0, -1):
        i = 83 - t
        j = draw(t, i)
        pos[i], pos[j] = pos[j], pos[i]
    dest = []
    for h in range(83):
        d = list(I)
        for t in range(81, 0, -1):
            i = 82 - t
            j = 1 + draw(stop + 81 * h + t, i)
            d[i + 1], d[j] = d[j], d[i + 1]
        dest.append(bytes(d))
    return bytes(pos), tuple(dest)


# ---------------------------------------------------------------- messages
def messages():
    obj = json.loads((SRC / 'data/derived/messages.json').read_text(encoding='utf-8'))['messages']
    return [bytes(obj[n]['values']) for n in JSON_NAMES]


def messages_from_digits():
    packet = {}
    with (SRC / 'data/derived/trigrams.csv').open(newline='') as f:
        for rec in csv.DictReader(f):
            v = packet.setdefault(rec['message'], [])
            assert int(rec['index']) == len(v)
            a, b, c = map(int, rec['digits_base5'])
            v.append((a * 5 + b) * 5 + c)
    return [bytes(packet[side + str(i)]) for i in range(1, 6)
            for side in ('east', 'west') if i < 5 or side == 'east']


# ---------------------------------------------------------------- keywords and directories
def normalized(literal):
    return ' '.join(unicodedata.normalize('NFC', unicodedata.normalize('NFC', literal).upper()).split())


def literal_keywords():
    seen = {}
    with (SRC / 'results/tier1_lore_prefix_cuts_20261015/LITERAL_BOOKS.jsonl').open(encoding='utf-8') as f:
        for line in f:
            rec = json.loads(line)
            for field in ('word', 'seed_spelling'):
                k = normalized(rec[field])
                if k and k not in seen:
                    seen[k] = rec['id'] + ':' + field
    return seen


def columnar(keyword):
    return bytes(sorted(range(83), key=lambda i: (keyword[i % len(keyword)], i)))


def numericmix(keyword):
    seed = list(dict.fromkeys(ord(c) % 83 for c in keyword))
    return bytes(seed + [c for c in range(83) if c not in seed])


def from_blocks(blocks):
    """blocks[j] = rank of key position j (ties allowed)."""
    L = len(blocks)
    return bytes(sorted(range(83), key=lambda i: (blocks[i % L], i)))


def ordered_partitions(L):
    """All surjections 0..L-1 -> 0..k-1 (ordered set partitions), as tuples of block ranks."""
    from itertools import permutations
    rgs = []

    def rec(prefix, m):
        if len(prefix) == L:
            rgs.append(tuple(prefix))
            return
        for b in range(m + 2):
            rec(prefix + [b], max(m, b))
    rec([0], 0)
    out = []
    for r in rgs:
        k = max(r) + 1
        for perm in permutations(range(k)):
            out.append(tuple(perm[b] for b in r))
    return out


def card_to_row(perm, assign, base):
    """perm: row i -> P[i]. assign 'label': card P[i]; 'deck': card base[P[i]]."""
    out = bytearray(83)
    for i, x in enumerate(perm):
        card = x if assign == 'label' else base[x]
        out[card] = i
    assert sorted(out) == list(range(83))
    return bytes(out)


def is_affine(perm):
    d = (perm[1] - perm[0]) % 83
    return d != 0 and all((perm[(i + 1) % 83] - perm[i]) % 83 == d for i in range(83))


# ---------------------------------------------------------------- decoders
def start_deck(base, start):
    deck = bytearray(base)
    if start == 3:
        r = deck.index(5)
        deck[0], deck[r] = deck[r], deck[0]
    return deck


def physical(stop, orient, start, dirmap, wire, encrypt=False):
    """Engine 1. wire = full message (c0 first). Returns (ranks or glyphs, final deck, top_index or None)."""
    base, rows, _ = materials(stop)
    deck = list(start_deck(base, start))
    out = []
    events = wire[start:] if not encrypt else wire
    for t, e in enumerate(events):
        if encrypt:
            r = e
            if r == 0:
                return bytes(out), bytes(deck), t
            g = deck[r]
        else:
            g = e
            r = deck.index(g)
            if r == 0:
                return bytes(out), bytes(deck), start + t
        out.append(g if encrypt else r)
        deck.insert(0, deck.pop(r))
        q = rows[dirmap[g]]
        if orient == 'gather':
            deck = [deck[j] for j in q]
        else:
            new = [0] * 83
            for i, j in enumerate(q):
                new[j] = deck[i]
            deck = new
        assert deck[0] == g
    return bytes(out), bytes(deck), None


@lru_cache(None)
def _shift(r):
    return bytes(0 if x == r else x + (x < r) for x in range(83)) + bytes(173)


@lru_cache(None)
def _moves(stop, orient):
    _, dest = materials2(stop)
    # gather by q: card at slot q[i] goes to i -> new slot = dest[old]; scatter: new slot = q[old] = inverse(dest)[old]
    if orient == 'gather':
        return tuple(d + bytes(173) for d in dest)
    return tuple(inverse(d) + bytes(173) for d in dest)


def positions(stop, orient, start, dirmap, wire, encrypt=False):
    """Engine 2 (independent). Returns (ranks or glyphs, slot-by-card, top_index or None)."""
    pos, _ = materials2(stop)
    if start == 3:
        r5 = pos[5]
        top = pos.index(0)
        pos = bytearray(pos)
        pos[5], pos[top] = 0, r5
        pos = bytes(pos)
    moves = _moves(stop, orient)
    out = bytearray()
    events = wire[start:] if not encrypt else wire
    for t, e in enumerate(events):
        if encrypt:
            r = e
            if r == 0:
                return bytes(out), pos, t
            g = pos.index(r)
        else:
            g = e
            r = pos[g]
            if r == 0:
                return bytes(out), pos, start + t
        out.append(g if encrypt else r)
        pos = pos.translate(_shift(r)).translate(moves[dirmap[g]])
        assert pos[g] == 0
    return bytes(out), pos, None


# ---------------------------------------------------------------- texts
def kalevala():
    out = {}
    for code, path in (('EN', 'english_pg5186'), ('FI', 'finnish_pg7000')):
        raw = (SRC / ('data/reference_texts/kalevala_' + path + '.txt')).read_text(encoding='utf-8')
        letters = BOOKS[code + 'last'][:-1]
        clean = re.sub('[^' + letters + ']+', ' ', unicodedata.normalize('NFC', raw).upper())
        out[code] = clean[len(clean) // 5:-len(clean) // 5]
    return out


def runs_le(ranks, n):
    runs, start = [], 0
    for t, r in enumerate(ranks):
        if r > n:
            runs.append((start, t))
            start = t + 1
    runs.append((start, len(ranks)))
    return runs
