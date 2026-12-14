"""W713 input checks, W701 rank reading, and independent physical replay."""
import csv
import hashlib
import itertools
import json
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'results/work/W713'
TRI = ROOT / 'data/derived/trigrams.csv'
MSG = ROOT / 'data/derived/messages.json'
DEAL = ROOT / 'results/work/W671/deck.json'
LIB = ROOT / 'scripts/work/W701/w701lib.py'
# Stock python3 has no numpy. Only the stdlib portion up to the encoder is needed.
src = LIB.read_text().split('# ---------- forward encoder')[0]
scope = {}
exec(compile(src.replace('import numpy as np', ''), str(LIB), 'exec'), scope)
w = SimpleNamespace(**scope)
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
MACHINES = list(itertools.product(('D9', 'D'), ('F2', 'F3'), (0, 1)))


def save(name, obj):
    (OUT / name).write_text(json.dumps(obj, separators=(',', ':'), sort_keys=True) + '\n')


def decks():
    d, state, p = list(range(83)), 234899046, 2147483647
    draws, j, alt = [], [], []
    for i in reversed(range(1, 83)):
        state = state * 16807 % p
        draws.append(state)
        a, rem = divmod(state * i, p)
        a += 2 * rem > p
        j.append(a)
        alt.append(state * (i+1) // p)
        d[i], d[a] = d[a], d[i]
        if i == 74:
            d9 = d[:]
            assert state == 1465118639 and (d9, state) == w.shuffle(9)
    assert state == 278659395 and (d, state) == w.shuffle(82)
    r = list(range(83))
    for ix, a in enumerate(alt):
        i = 82-ix
        r[i], r[a] = r[a], r[i]
    assert d9[74:] == d[74:]
    assert json.loads(DEAL.read_text()) == dict(
        p=p, multiplier=16807, initial_state=234899046, i='82 down to 1', j=j,
        raw_draws=draws, deck=d, state_after_shuffle=state, c0_by_id=d[74:], match=True,
        random_inclusive_j=alt, inclusive_tail=r[74:],
        differing_draw_numbers=[i for i, (x, y) in enumerate(zip(j, alt), 1) if x != y])
    return {'D9': d9, 'D': d}


def opening(i, j):
    for group, k in [((0,1,2),24), ((6,7,8),20), ((4,6,7,8),9), (range(3,9),5)]:
        if i in group and j in group:
            return k
    return 2


def check_openings(packet, skip):
    for i, j in itertools.combinations(range(9), 2):
        k = opening(i, j)-skip
        assert packet[i][:k] == packet[j][:k] and packet[i][k] != packet[j][k]


def inputs():
    by_id = sorted(json.loads(MSG.read_text())['messages'].items(), key=lambda e:e[1]['engine_id'])
    assert [n for n,_ in by_id] == w.NAMES
    csv_msg = {n: [] for n in w.NAMES}
    with TRI.open() as f:
        for record in csv.DictReader(f):
            v = csv_msg[record['message']]
            assert int(record['index']) == len(v)
            val = int(record['digits_base5'], 5)
            assert val == int(record['value'])
            v.append(val)
    msgs = list(csv_msg.values())
    assert msgs == w.load_messages(MSG)
    for i, (_, obj) in enumerate(by_id):
        rows = obj['rows']
        digits = []
        for u, l in zip(rows[::2], rows[1::2]):
            for x in range(0, len(u), 3):
                digits.extend((u[x],u[x+1],l[x]))
                if x+2 < len(l):
                    digits.extend((l[x+2],l[x+1],u[x+2]))
        assert len(digits) == sum(map(len,rows))
        assert [25*a+5*b+c for a,b,c in zip(*[iter(digits)]*3)] == msgs[i]
    assert tuple(len(m)-1 for m in msgs) == LENGTHS
    assert [m[0] for m in msgs] == decks()['D'][74:]
    assert all(m[1:3] == [66,5] for m in msgs)
    check_openings([m[1:] for m in msgs],0)
    return msgs


def initial(base, frame):
    b = base[:]
    if frame == 'F2':
        i = b.index(5)
        b[0], b[i] = b[i], b[0]
    return b


def inverse(deck, body, u):
    """Card positions only, updated by a uniform shift after the hold."""
    pos = dict(zip(deck, range(len(deck))))
    top = deck[0]
    z = []
    m = len(deck)-1
    for t, c in enumerate(body):
        r = pos[c]
        if r == 0:
            return z, t
        z.append(r-1)
        pos[top], pos[c] = r, 0
        top = c
        if u:
            pos = {k: (v-1-r)%m + 1 if v else 0 for k,v in pos.items()}
    return z, None


def emit(deck, y, u):
    """Rotate a tail by changing the origin in fixed circular storage."""
    top, tail, off = deck[0], deck[1:], 0
    body = []
    for z in y:
        i = (off+z) % len(tail)
        top, tail[i] = tail[i], top
        body.append(top)
        if u:
            off += z+1
    return body


def packet(base, frame, u, msgs, check=True):
    ys, failures = [], []
    deck = initial(base, frame)
    start = 3 if frame == 'F2' else 1
    for i, msg in enumerate(msgs):
        d = w.start_deck(base, msg, frame)
        body = w.payload(msg, frame)
        assert deck == d and body == msg[start:]
        z, failure = w.y_stream(d, body, u)
        assert inverse(deck, msg[start:], u) == (z, failure)
        assert msg[:start]+emit(deck, z, u) == msg[:start+len(z)]
        if failure is not None:
            failures.append((failure, i))
        ys.append(z)
    if not failures and check:
        check_openings(ys, start-1)
    return ys, sorted(failures)


def file_hashes(paths):
    return {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
