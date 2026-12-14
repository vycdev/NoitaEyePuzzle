"""W758 shared helpers: data, deal replay, matched stops, pure-Python reference encoder and graph.

Run with python -B from anywhere; data copies live in ../data (exported from origin/main).
"""
import csv
import json
import unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent
_REPO = HERE.parents[2]
if (_REPO / 'data/derived/messages.json').exists():  # placed at scripts/work/W758 in the repository
    _FILES = {'messages.json': _REPO / 'data/derived/messages.json', 'trigrams.csv': _REPO / 'data/derived/trigrams.csv',
              'deck.json': _REPO / 'results/work/W671/deck.json',
              'kalevala_english_pg5186.txt': _REPO / 'data/reference_texts/kalevala_english_pg5186.txt',
              'kalevala_finnish_pg7000.txt': _REPO / 'data/reference_texts/kalevala_finnish_pg7000.txt'}
    OUT = _REPO / 'results/work/W758'
    WORK = _REPO / 'generated/work_W758'
else:  # agent work folder with exported copies in ../data
    _FILES = {k: HERE.parent / 'data' / k for k in ('messages.json', 'trigrams.csv', 'deck.json',
                                                     'kalevala_english_pg5186.txt', 'kalevala_finnish_pg7000.txt')}
    OUT = HERE.parent / 'results'
    WORK = HERE.parent
OUT.mkdir(parents=True, exist_ok=True)
WORK.mkdir(parents=True, exist_ok=True)
P = 2147483647
S0 = 234899046
G = 16807
NAMES = ['east1', 'west1', 'east2', 'west2', 'east3', 'west3', 'east4', 'west4', 'east5']
SHORT = ['E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5']
STOPS = {9: 1465118639, 82: 278659395, 83: 1914101305}
C0 = [50, 80, 36, 76, 63, 34, 27, 77, 33]


def rows_json():
    msg = json.loads(_FILES['messages.json'].read_bytes())['messages']
    return [list(msg[n]['values']) for n in NAMES]


def rows_csv():
    data = {n: [] for n in NAMES}
    with _FILES['trigrams.csv'].open(newline='') as f:
        for rec in csv.DictReader(f):
            v = data[rec['message']]
            assert len(v) == int(rec['index'])
            a, b, c = (int(ch) for ch in rec['digits_base5'])
            val = 25 * a + 5 * b + c
            assert val == int(rec['value']) and 0 <= val < 83
            v.append(val)
    return [data[n] for n in NAMES]


def panels():
    a, b = rows_json(), rows_csv()
    assert a == b, 'json/csv mismatch'
    assert sum(map(len, a)) == 1036
    assert [r[0] for r in a] == C0
    assert all(r[1:3] == [66, 5] for r in a)
    assert all(x != y for r in a for x, y in zip(r, r[1:])), 'adjacent double'
    for grp, k in ((a[:3], 24), (a[6:], 20)):
        assert len({tuple(r[1:1 + k]) for r in grp}) == 1
        assert len({r[1 + k] for r in grp}) > 1
    return a


def deal():
    """Replay W671 from identity; return {stop: (deck list, state)} and check c0 and W671's receipt."""
    ref = json.loads(_FILES['deck.json'].read_bytes())
    d = list(range(83))
    s = S0
    out = {}
    raw = []
    for n, i in enumerate(range(82, 0, -1), 1):
        s = s * G % P
        raw.append(s)
        j = (i * s + P // 2) // P
        d[i], d[j] = d[j], d[i]
        if n in (9, 82):
            out[n] = (list(d), s)
    assert d[74:] == C0 and d == ref['deck'] and raw == ref['raw_draws']
    assert out[9][1] == STOPS[9] and out[82][1] == STOPS[82]
    s83 = STOPS[82] * G % P
    assert s83 == STOPS[83]
    out[83] = (list(out[82][0]), s83)
    return out


def advance(s, k):
    return s * pow(G, k, P) % P


def draw(m, s, law):
    if law == 'R':
        return ((m - 1) * s + P // 2) // P
    return m * s // P


def event(B, s, x, law):
    """Swap-pop from fresh B until card x is drawn. Return (post state, skipped cards in order)."""
    cards = list(B)
    skipped = []
    while True:
        s = s * G % P
        m = len(cards)
        j = draw(m, s, law)
        c = cards[j]
        if c == x:
            return s, skipped
        skipped.append(c)
        cards[j] = cards[-1]
        cards.pop()


def encode_request(B, s, pool, bar, law):
    """Forward encoder: draw until a member of pool other than bar. Return (glyph, post state)."""
    cards = list(B)
    while cards:
        s = s * G % P
        m = len(cards)
        j = draw(m, s, law)
        c = cards[j]
        if c in pool and c != bar:
            return c, s
        cards[j] = cards[-1]
        cards.pop()
    return None, s


def graph(B, s0, law, pans, n=83):
    """Union conflict graph (list of int bitmasks) and per-label best event skip mask (overlap selection).
    pans: list of (initial bar or -1, glyph list)."""
    adj = [0] * n
    best = [(-1, None)] * n  # (size, mask) ; ties keep earliest (panel,pos)
    for (bar, gl) in pans:
        s = s0
        for x in gl:
            s, sk = event(B, s, x, law)
            mask = 0
            for y in sk:
                if y != bar:
                    mask |= 1 << y
            adj[x] |= mask
            sz = bin(mask).count('1')
            if sz > best[x][0]:
                best[x] = (sz, mask)
            bar = x
    for x in range(n):
        m = adj[x]
        while m:
            b = m & -m
            y = b.bit_length() - 1
            adj[y] |= 1 << x
            m ^= b
    return adj, [b[1] if b[1] is not None else 0 for b in best]


def fnv(words):
    h = 0xcbf29ce484222325
    for w in words:
        for k in range(8):
            h ^= (w >> (8 * k)) & 0xff
            h = (h * 0x100000001b3) & 0xffffffffffffffff
    return h


def fingerprint(masks):
    words = []
    for m in masks:
        words.append(m & 0xffffffffffffffff)
        words.append(m >> 64)
    return fnv(words)


def clean(text, alphabet):
    t = unicodedata.normalize('NFC', text).upper()
    out, sp = [], False
    for ch in t:
        if ch in alphabet and ch != ' ':
            out.append(ch)
            sp = False
        elif not sp:
            out.append(' ')
            sp = True
    return ''.join(out).strip()


EN27 = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ '
FI30 = 'ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ '


def book(lang):
    if lang == 'EN':
        return clean(_FILES['kalevala_english_pg5186.txt'].read_text(encoding='utf-8'), EN27), EN27
    return clean(_FILES['kalevala_finnish_pg7000.txt'].read_text(encoding='utf-8'), FI30), FI30


def frame_panels(rows, frame):
    """frame 1: payload from c1, no bar; frame 3: payload from c3, bar 5."""
    if frame == 1:
        return [(-1, r[1:]) for r in rows]
    return [(5, r[3:]) for r in rows]


if __name__ == '__main__':
    r = panels()
    d = deal()
    print('panels ok', [len(x) for x in r], sum(len(x) - 1 for x in r), sum(len(x) - 3 for x in r))
    for k, (deck, s) in d.items():
        print(k, s, deck[74:])
