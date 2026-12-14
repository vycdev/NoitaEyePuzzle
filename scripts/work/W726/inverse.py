"""Nonlinear four-panel controls with known inverse proof lengths."""
import random
import time
import string
import re
import unicodedata
from collections import Counter
from itertools import product
from inputs726 import w, checked, decks, start, forward, dump
from closure import Trace
from check726 import Replay


def sample(rng,book,alphabet,dd,rule,mode,d,n):
    z = start(rule)
    first,offset = 14,7
    end = first+d+n
    npos = end+offset+1
    frame = [[a,66,5][:z] for a in dd[74:78]]
    pt = []
    for i in range(4):
        j = rng.randrange(len(book)-npos)
        p = [alphabet.index(x) for x in book[j:j+npos]]
        p[1:4] = [3,4,i]
        pt.append(p)
    for i in [0,2]:
        pt[i+1][first+offset:end+offset+1] = pt[i][first:end+1]
    k = [rng.randrange(82) for _ in range(npos if mode=='T' else 1)]
    table = {}
    def row(prefix):
        h = tuple(prefix[-d:])
        if h not in table:
            table[h] = rng.sample(range(82),len(alphabet))
        return table[h]
    if z==1:
        target = checked(dd,rule,[[dd[74],66,5]])[0]
        for c in [1,2]:
            rr = row(pt[0][z:c])
            v = (target[c-1]-k[(c-z)%len(k)])%82
            x = pt[0][c]
            if v in rr:
                rr[rr.index(v)] = rr[x]
            rr[x] = v
    y = [[(row(p[z:c])[p[c]]+k[(c-z)%len(k)])%82 for c in range(z,npos)] for p in pt]
    assert all(len(rr)==len(set(rr)) for rr in table.values())
    assert any(len({(v-u)%82 for u,v in zip(rr,rr[1:])})>1 for rr in table.values())
    for i,r in enumerate(y):
        decoded = []
        for t,x in enumerate(r):
            decoded.append(row(decoded).index((x-k[t%len(k)])%82))
        assert decoded==pt[i][z:]
    anchors = [((0,j),(1,j+offset)) for j in [*range(first,first+d),end]]
    links = [((2,j),(3,j+offset)) for j in range(first,end+1)]
    for error in [0,1,2,41]:
        wire = [r[:] for r in y]
        wire[1][end+offset-z] = (wire[1][end+offset-z]+error)%82
        msg = forward(dd,rule,wire,frame)
        assert all(m[1:3]==[66,5] for m in msg)
        assert checked(dd,rule,msg)==wire
        tr = Trace(wire,z)
        ref = Replay(wire,z)
        full = anchors+links
        r,i,v,_,ties,_ = tr.solve(tr.bind(full),d,mode)
        bad,j,b,other = ref.solve(list(reversed(full)),d,mode)
        assert bad==[p for p in [2,41] if error%p]
        assert bool(error)==bool(r) and i==j==n+1 and v==b==n,(rule,mode,d,n,error,r,i,j,v,b)
        assert r or ties==other
        if mode=='T':
            assert not tr.solve(tr.bind(anchors),d,mode)[0]
            assert not ref.solve(anchors,d,mode)[0]
        yield error


def main():
    rng = random.Random(726)
    t0 = time.monotonic()
    counts = Counter()
    for lang,file,chars in [('EN',w.KAL_EN,''),('FI',w.KAL_FI,'ÅÄÖ')]:
        alphabet = string.ascii_uppercase+chars
        book = unicodedata.normalize('NFC',open(file,encoding='utf8').read()).upper()
        book = re.sub('[^'+alphabet+']+',' ',book).strip()
        for dd,rule,mode,d,n in product(decks().values(),w.YRULES,'CT',range(1,5),(1,5,21,64)):
            for e in sample(rng,book,alphabet+' ',dd,rule,mode,d,n):
                counts[f'{lang}_{mode}_{e}'] += 1
        print(lang,round(time.monotonic()-t0,2),flush=True)
    dump('inverse.json',dict(cases=counts,seconds=round(time.monotonic()-t0,3)))


if __name__=='__main__':
    main()
