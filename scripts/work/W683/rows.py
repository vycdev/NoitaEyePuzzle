"""W683. Rank extraction with inverse rows and a clock of shuffled blocks."""
import os
import hashlib
import itertools
import json
import sys
from functools import lru_cache
from pathlib import Path
from typing import NamedTuple

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'results/work/W683'
GEN = ROOT / 'generated/work_W683'
if os.environ.get('W683_CHECK')=='1':
    GEN = GEN / 'check'
    OUT = GEN / 'results'
sys.path.insert(0, str(ROOT / 'scripts'))
import corpus
from tier1_game_seeded_keyword_autokey import CANON82

S, P, A = 234899046, 2147483647, 16807
DEAL = (50,80,36,76,63,34,27,77,33)
NUM = tuple(range(83))
PANELS = 'E1 W1 E2 W2 E3 W3 E4 W4 E5'.split()
ABC = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
BOOKS = dict(ENfirst=' '+ABC, ENlast=ABC+' ', FIfirst=' '+ABC+'ÅÄÖ', FIlast=ABC+'ÅÄÖ ')
EN = 'THE WIND DIED DOWN AT DAWN AND WE COULD HEAR THE RIVER FROM OUR CAMP'
FI = 'KUN AURINKO NOUSI JÄRVEN YLLE ME LÄHDIMME YHDESSÄ KOTIIN PÄIN'
UPDATES = ('keep','move','swap','mix')


class Key(NamedTuple):
    stop: int
    base: str
    sampler: str
    order: str
    frame: str
    update: str

    def name(self):
        return '-'.join(map(str,self))

    @property
    def start(self):
        return 3 if self.frame == 'c3' else 1


def menu():
    for params in itertools.product((9,82), 'ND', 'RF', 'NDL'):
        for frame,op in itertools.product(('c1','sent','c3'), UPDATES):
            yield Key(*params, frame, op)
        yield Key(*params,'skip','mix')


def save(filename, obj):
    (OUT/filename).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n')


def receipt(path):
    data = path.read_bytes()
    return dict(path=str(path.relative_to(ROOT)), size=len(data),
                sha256=hashlib.sha256(data).hexdigest())


def json_data():
    rows = corpus.load()
    packet = []
    for name in corpus.NAMES:
        body = rows[name]['values']
        assert body == [t['value'] for t in corpus.triangles(rows[name]['rows'])]
        assert all(0 <= c < 83 for c in body) and body[1:3] == [66,5]
        packet.append(tuple(body))
    assert tuple(row[0] for row in packet) == DEAL
    assert sum(map(len,packet)) == 1036
    return tuple(packet)


def state(t):
    return S * pow(A,t,P) % P


@lru_cache(None)
def deck(stop):
    d = list(NUM)
    s = S
    for i in range(82,82-stop,-1):
        s = s*A % P
        j = (i*s+P//2)//P
        d[i],d[j] = d[j],d[i]
    assert s == state(stop) and tuple(d[74:]) == DEAL
    return tuple(d)


@lru_cache(65536)
def transport(t,sampler):
    """Where each of the 82 old positions goes. Undo swaps on final slot IDs."""
    # Draw number 81 occurs at i=1. Step back for decreasing draw numbers.
    s = state(t+81)
    inv = pow(A,-1,P)
    perm = list(range(82))
    for i in range(1,82):
        j = (s*i+P//2)//P if sampler=='R' else (s*(i+1))//P
        perm[i],perm[j] = perm[j],perm[i]
        s = s*inv % P
    assert s == state(t)
    return tuple(perm)


def inverse(seq):
    pos = [-1]*83
    for i,x in enumerate(seq):
        pos[x] = i
    return tuple(pos)


@lru_cache(65536)
def initial(stop,base,sampler,g,t):
    order = NUM if base=='N' else deck(stop)
    dest = transport(t,sampler)
    before = inverse(x for x in order if x!=g)
    return tuple(-1 if k<0 else dest[k] for k in before)


def decode(key,wire):
    d = deck(key.stop)
    t = key.stop
    rows = {}
    alloc = []
    def build(g):
        nonlocal t
        rows[g] = initial(key.stop,key.base,key.sampler,g,t)
        alloc.append((g,t))
        t += 81
    if key.order != 'L':
        for g in (NUM if key.order=='N' else d):
            build(g)
    ranks = []
    for c in range(key.start,len(wire)):
        if c==1 and key.frame in ('sent','skip'):
            ranks.append(inverse(d)[wire[1]])
            if key.update=='mix' and key.frame=='sent':
                t += 82
            continue
        g,x = wire[c-1:c+1]
        if g not in rows:
            build(g)
        row = rows[g]
        r = row[x]
        if r == -1:
            raise ValueError(('self-loop',c,g))
        ranks.append(r)
        if key.update=='mix':
            move = transport(t,key.sampler)
            rows[g] = tuple(-1 if k<0 else move[k] for k in row)
            t += 81
        elif key.update=='swap':
            rows[g] = tuple(81 if k==r else r if k==81 else k for k in row)
        elif key.update=='move':
            rows[g] = tuple(81 if k==r else k-int(k>r) for k in row)
        else:
            assert key.update=='keep'
    return bytes(ranks),tuple(alloc),t
