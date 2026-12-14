"""W751 public inputs and separate reconstructions. Run at repository root."""
import hashlib
import itertools
import json
from pathlib import Path
import random
import re
import sys
import time
import unicodedata

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/'W728'))
import packing as p
import independent as ind
# The imported helpers prepend their directories. Resolve local checks first.
sys.path.insert(0,str(HERE))

OUT = Path('results/work/W751')
TMP = Path('generated/work_W751')
BOOKS = [Path(p.w.KAL_EN), Path(p.w.KAL_FI)]
CELLS = list(itertools.product(('D9','D','D1'), (1,3), (False,True)))
assert CELLS == p.CELLS
CAP = 2_000_000


def save(name, value):
    path = OUT / (name + '.json')
    data = json.dumps(value, separators=(',', ':'), ensure_ascii=False)+'\n'
    assert len(data.encode()) < 2**20
    path.write_text(data)


def books_b():
    texts = []
    for path, legal in zip(BOOKS, ('A-Z', 'A-PR-WYÅÄÖ')):
        raw = unicodedata.normalize("NFC", path.read_text()).upper()
        texts.append(re.sub(f'[^{legal}]+', ' ', raw).strip())
    return texts


def keywords(lang, route):
    key = p.alphabet if route == 'a' else ind.key
    return [key(lang, x) for x in p.KEYS]


def indices(text, route, width=120):
    if route == 'a':
        return np.array([j for j in range(len(text)-width+1) if j==0 or text[j-1]==' '])
    return np.array([m.start() for m in re.finditer(r'(?<!\S)\S', text) if m.start()+width<=len(text)])


def eye_a():
    wires, decks, maps = p.inputs()
    out = []
    for stop, start, inv in CELLS:
        ranks = p.ranks(decks[stop], start, wires)
        q = p.inverse(maps[stop][int(inv)])
        out.append([p.apply(r, q) for r in ranks])
    return out


def eye_b():
    wires = p.w.load_trigrams()
    ref = json.loads(Path('results/work/W671/deck.json').read_text())
    out = []
    for stop, start, inv in CELLS:
        count = dict(D9=9, D=82, D1=83)[stop]
        b, draws = ind.shuffle(83, 234899046, count)
        assert draws[-1][0] == p.STOPS[stop]
        assert [x[0] for x in draws[:82]] == ref['raw_draws'][:count]
        assert [x[1] for x in draws[:82]] == ref['j'][:count]
        assert b[74:] == [w[0] for w in wires]
        perm, _ = ind.shuffle(82, draws[-1][0], 81)
        packet = []
        for wire in wires:
            slots = ind.read_slots(b, start, wire)
            code = [perm[s] if inv else perm.index(s) for s in slots]
            replay = [perm.index(c) if inv else perm[c] for c in code]
            assert ind.write_slots(b, wire[:start], replay) == wire
            packet.append(code)
        out.append(packet)
    return out


def observed(packet, blocks=30, i=0, j=6):
    n = 3*blocks
    assert min(len(packet[i]),len(packet[j]))>=n
    return np.array([packet[i][:n],packet[j][:n]],dtype=np.int16)


def trit_table(size):
    return np.array([p.trits(j,size,False) for j in range(3**size)],dtype=np.uint8)


T3, T4 = trit_table(3), trit_table(4)


def difference(codes, v):
    d = T4[np.where(codes == 81, v, codes)].reshape(2,-1,12)
    return ((d[0] + 3 - d[1])%3).T.copy()


def diff_b(codes,v):
    rows = []
    for c in codes.tolist():
        digits = []
        for i in range(0,len(c),3):
            block = sum((v if a==81 else a)*w for a,w in zip(c[i:i+3],(6561,81,1)))
            digits.append(ind.split(block,3,12,False))
        rows.append(digits)
    return np.array((np.array(rows[0])-rows[1])%3,dtype=np.uint8).T.copy()


def audit():
    a, b = eye_a(), eye_b()
    assert a == b and books_b()==p.books()
    details = []
    for lang, book in enumerate(books_b()):
        ix = indices(book,'a')
        assert np.array_equal(ix,indices(book,'b'))
        assert keywords(lang,'a') == keywords(lang,'b')
        details.append(dict(chars=len(book),starts=len(ix),charts=len(set(keywords(lang,'a'))),
                            hash=hashlib.sha256(book.encode()).hexdigest()))
    for pkt in a:
        c = observed(pkt)
        for v in range(81):
            assert np.array_equal(difference(c,v),diff_b(c,v))
    paths = BOOKS + [Path(p.w.MSG_PATH), Path(p.w.TRI_PATH), Path('results/work/W671/deck.json')]
    save('inputs', dict(books=details, lengths=list(map(len,p.w.load_messages())),
        pins=p.manifest(paths), cells=CELLS, spare_positions=[
        [np.flatnonzero(r==81).tolist() for r in observed(pkt)] for pkt in a],
        packet_sha256=hashlib.sha256(json.dumps(a).encode()).hexdigest()))
    print(details)


if __name__ == '__main__':
    audit()
