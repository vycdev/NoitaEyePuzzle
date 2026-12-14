"""Public inputs, controls and reproducible W714 settings. Run from repository root with -B."""
import hashlib
import json
import random
import re
import sys
import unicodedata
from pathlib import Path
from typing import NamedTuple

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'results/work/W714'
TMP = ROOT / 'generated/work_W714'
sys.path.insert(0, str(ROOT / 'scripts/work/W675'))
import screen
import replay
import legal
# The older modules prepend their paths. Keep W714 drivers first for local imports.
sys.path.insert(0, str(Path(__file__).resolve().parent))

P, G, S = 2147483647, 16807, 234899046
STOPS = {'D9': 9, 'D': 82, 'D1': 83}
BOOKS = {'EN': 'english_pg5186', 'FI': 'finnish_pg7000'}
SEED = 714


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def save(name, value):
    OUT.mkdir(parents=True,exist_ok=True)
    raw = json.dumps(value, ensure_ascii=False, indent=1).encode() + b'\n'
    assert len(raw) < 1 << 20
    (OUT / (name + '.json')).write_bytes(raw)


def inv(seq):
    return bytes(seq.index(j) for j in range(len(seq)))


def decks():
    rec = json.loads((ROOT / 'results/work/W671/deck.json').read_text())
    assert (rec['initial_state'], rec['p'], rec['multiplier']) == (S, P, G)
    d, s = list(range(83)), S
    base = {}
    for i in range(82, -1, -1):
        s = s * G % P
        j = (s*i + P//2)//P
        d[i], d[j] = d[j], d[i]
        if i:
            assert rec['raw_draws'][82-i] == s and rec['j'][82-i] == j
        if i in (74, 1, 0):
            assert rec['c0_by_id'] == d[74:]
            name = {74: 'D9', 1: 'D', 0: 'D1'}[i]
            assert s == {74: 1465118639, 1: 278659395, 0: 1914101305}[i]
            assert s == S * pow(G, STOPS[name], P) % P
            if i == 74:
                # Replay only the first nine swaps, in reverse order on inverse slots.
                a = list(range(83))
                for k in range(74,83):
                    state = S * pow(G,83-k,P) % P
                    m = round(k*state/P)
                    a[k], a[m] = a[m], a[k]
                assert bytes(d) == inv(a)
            if i == 1:
                assert s == rec['state_after_shuffle']
                assert d == rec['deck'] == replay.D and bytes(d) == screen.D
            base[name] = bytes(d)
    return base


def moves(name):
    """Pairs of tail gathers, in the two conventions."""
    n = STOPS[name]
    stream = legal.Draws('continue', None)
    stream.value = S * pow(G, n, P) % P
    rows = []
    for t in range(2):
        x = stream.shuffle(range(1,83))
        state = S * pow(G,n + 81*t,P) % P
        assert list(x) == replay.shuffled(state,list(range(1,83)))
        assert stream.used == 81*(t+1) and stream.value == state * pow(G,81,P) % P
        rows.append(bytes([0]) + x)
    return {'g':tuple(rows), 's':tuple(map(inv,rows))}


def packets(count=199):
    rng = random.Random(SEED)
    for rep in range(count+1):
        pri = list(range(74))
        if rep:
            rng.shuffle(pri)
        yield rep, pri


class Cell(NamedTuple):
    name: str
    frame: int
    deck: bytes
    q: tuple


def cells(pri=None):
    seen = set()
    for name,b in decks().items():
        if pri is not None:
            indices = [i for i in pri if b[i] not in (5,66)]
            x = bytearray(b)
            for i,j in zip(sorted(indices),indices):
                x[i] = b[j]
            assert x[74:] == b[74:] and all(x.index(c)==b.index(c) for c in (5,66))
            b = bytes(x)
        for orient,pair in moves(name).items():
            for frame in (1,3):
                d = b if frame == 1 else screen.swap(b,0,b.index(5))
                key = frame,d,tuple(sorted(pair))
                assert key not in seen and pair[0]!=pair[1]
                seen.add(key)
                yield Cell(f'{name}-{orient}-{frame}',frame,d,pair)


def books():
    for lang,book in BOOKS.items():
        raw = (ROOT / f'data/reference_texts/kalevala_{book}.txt').read_bytes()
        alphabet = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ' + ('ÅÄÖ' if lang=='FI' else '') + ' '
        u = unicodedata.normalize('NFC',raw.decode()).upper()
        text = re.sub('[^' + alphabet[:-1] + ']+',' ',u).strip()
        source = bytes(map(alphabet.index,text))
        starts = [i for i in range(len(source)-63) if i==0 or text[i-1]==' ']
        assert all(text[i]!=' ' for i in starts)
        assert starts == [m.start() for m in re.finditer(r'\S+',text) if m.start()+64<=len(text)]
        yield lang,source,starts,dict(raw_sha=sha(raw), normalized_sha=sha(text.encode()),
                                       length=len(text), starts=len(starts), last=starts[-1],
                                       restricted_last=starts[511])


def panels():
    rows,js = screen.messages()
    other,csv = replay.inputs()
    assert rows == list(map(bytes,other))
    assert len(rows)==9 and bytes(row[0] for row in rows) == decks()['D9'][74:]
    for ids,n in (([0,1,2],24),([6,7,8],20),([0,6],2)):
        assert len({rows[i][1:n+1] for i in ids}) == 1
        assert len({rows[i][n+1] for i in ids}) == len(ids)
    assert all(r[1:3]==bytes([66,5]) for r in rows)
    return (rows[0],rows[6]),dict(messages_sha=js, trigrams_sha=csv)


def wires(rows,cell):
    return tuple(r[cell.frame:cell.frame+64] for r in rows)
