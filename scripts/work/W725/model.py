"""Public inputs, physical-list encoder and fixed programs. Run with python3 -B."""
import hashlib
import itertools as it
import json
from pathlib import Path
import sys
from typing import NamedTuple

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = ROOT / 'results/work/W725'
TMP = ROOT / 'generated/work_W725'
sys.path.insert(0, str(HERE.parent / 'W709'))
from w709lib import KEYWORDS, ALPHA, NAMES, PANELS, C0, draw_round, deal, normalize_text
sys.path.insert(0, str(HERE.parent / 'W714'))
import inputs as w714
sys.path.insert(0, str(HERE))

STOPS = {'D9': 9, 'D': 82, 'D1': 83}
COPY = (*range(29, 33), *range(37, 50))
SEED = 725
CAP = 2_000_000


def save(name, value):
    OUT.mkdir(exist_ok=True, parents=True)
    data = json.dumps(value, ensure_ascii=False, separators=(',', ':')).encode()+b'\n'
    assert len(data) < 1<<20
    (OUT/name).write_bytes(data)


def sha(data):
    return hashlib.sha256(data).hexdigest()


class Cell(NamedTuple):
    stop: str
    direction: str
    start: int
    width: int
    B: bytes
    rows: tuple  # actual gathers (inverse for scatter)

    @property
    def name(self):
        return f'{self.stop}-{self.direction}-c{self.start}-m{self.width}'

    def previous(self):
        return self.B[0] if self.start == 1 else 5

    def frame(self, i):
        return bytes([self.B[-9+i], 66, 5][:self.start])


def cells(widths=range(1,5)):
    decks = w714.decks()
    seen = set()
    for stop, n in STOPS.items():
        b, s = deal(min(n, 82))
        if n == 83:
            s, j = draw_round(s, 1)
            assert j == 0
        assert bytes(b) == decks[stop] and b[74:] == C0
        assert s == {9:1465118639, 82:278659395, 83:1914101305}[n]
        p = []
        for _ in range(2):
            row = list(range(82))
            for k in range(81, 0, -1):
                s, j = draw_round(s, k+1)
                row[k], row[j] = row[j], row[k]
            p.append(bytes(row))
        for d, ref in w714.moves(stop).items():
            rows = tuple(p) if d == 'g' else tuple(map(w714.inv,p))
            assert rows == tuple(bytes(k-1 for k in q[1:]) for q in ref)
            for f,m in it.product((1,3),widths):
                key = bytes(b), f, m, tuple(sorted(rows))
                assert key not in seen and rows[0] != rows[1]
                seen.add(key)
                yield Cell(stop, d, f, m, bytes(b), rows)


def wires():
    raw = json.loads((ROOT/'data/derived/messages.json').read_bytes())['messages']
    seqs = [bytes(raw[n]['values']) for n in NAMES]
    assert [s[0] for s in seqs] == C0 and all(s[1:3]==b'\x42\x05' for s in seqs)
    assert sum(map(len,seqs))==1036 and all(a!=b for s in seqs for a,b in zip(s,s[1:]))
    for i,j in it.combinations(range(9),2):
        lcp = next(k-1 for k in range(1,len(seqs[i])) if seqs[i][k]!=seqs[j][k])
        assert lcp == (24 if j<3 else 2 if i<3 else 20 if i>=6 else
                       9 if i in (4,) and j>=6 else 5), (i,j,lcp)
    assert [k for k in range(25,50) if seqs[0][k]==seqs[1][k]] == list(COPY)
    return seqs


def books():
    for lang, name in enumerate(('english_pg5186','finnish_pg7000')):
        raw = (ROOT/f'data/reference_texts/kalevala_{name}.txt').read_bytes()
        yield lang, normalize_text(raw.decode(), ALPHA[lang]), sha(raw)


def literal(lang, word, a):
    alpha = ALPHA[lang]
    order = ''.join(dict.fromkeys(c for c in word+alpha if c in alpha))
    return {c:((a+82*x//len(alpha))%82, int(c in word)) for x,c in enumerate(order)}


def physical(cell, previous, history):
    row = bytes(k for k in cell.B if k!=previous)
    for bit in history:
        row = bytes(row[i] for i in cell.rows[bit])
    return row


def encode(cell, panel, text, key):
    prev, bits = cell.previous(), ()
    out = bytearray(cell.frame(panel))
    for ch in text:
        r, b = key[ch]
        prev = physical(cell,prev,bits)[r]
        out.append(prev)
        bits = (*bits,b)[-cell.width:]
    return bytes(out)


def slots(cell, wire):
    """Stable deletion, independent of the hidden history."""
    prev = cell.previous()
    out = bytearray()
    for glyph in wire[cell.start:]:
        out.append([c for c in cell.B if c!=prev].index(glyph))
        prev = glyph
    return bytes(out)


def tables(cell):
    """History ids have a leading 1 before the existing bits."""
    n = len(cell.B)-1
    maps = [b'', bytes(range(n))]
    for j in range(2,2<<cell.width):
        maps.append(bytes(maps[j//2][i] for i in cell.rows[j%2]))
    return tuple(bytes(row.index(k) for k in range(len(row))) for row in maps)
