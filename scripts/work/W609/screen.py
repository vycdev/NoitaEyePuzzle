"""Fixed W609 control packets and literal screen. Run from repository root."""
import hashlib
import itertools
import json
import random
import sys
import time
from pathlib import Path
sys.path.insert(0, 'scripts/work/W605')
from trial import A, books, eyes, score, LENGTHS

OUT = Path('results/work/W609')
CUT = (9,10,16,23,24,25)
MENU = list(itertools.product('RS', ('before','after'), (1,-1)))


def rng(arm, i):
    return random.Random(int.from_bytes(hashlib.sha256(f'W609|{arm}|{i}'.encode()).digest(),'big'))


def cuts():
    seen = {CUT}
    for i in range(1,100):
        r = rng('cuts',i)
        while True:
            k = tuple(sorted(r.sample(range(25),5)))+(25,)
            if k not in seen:
                seen.add(k)
                yield k
                break


def shuffle(packet, i, keep=0, arm='N'):
    r = rng(arm,i)
    out = []
    for row in packet:
        while True:
            z = row[keep:]
            r.shuffle(z)
            x = row[:keep]+z
            if all(a!=b for a,b in zip([66]+x,x)):
                out.append(x)
                break
    return out


def decode(y,k,m):
    route,when,sign = m
    w = [(v-sign*k[t%6])%83 for t,v in enumerate(y)] if when=='after' else y
    start = [0]+[v+1 for v in k[:-1]]
    order = range(5,-1,-1) if route=='R' else sorted(range(6),key=lambda j:k[j]-start[j])
    x = []
    for a in range(0,len(y),26):
        b = w[a:a+26]
        parts = [[] for _ in k]
        p = 0
        for j in order:
            n = max(0,min(len(b),k[j]+1)-start[j])
            parts[j] = b[p:p+n][::-1]
            p += n
        assert p==len(b)
        x.extend(itertools.chain.from_iterable(parts))
    return [(v-sign*k[t%6])%83 for t,v in enumerate(x)] if when=='before' else x


def coords(n,k,route):
    if route=='R':
        return [t for a in range(0,n,26) for t in reversed(range(a,min(a+26,n)))]
    # Sort individual slots by full piece length, endpoint and descending position.
    keys = []
    prev = -1
    for end in k:
        keys.extend((end-prev,end,-i) for i in range(prev+1,end+1))
        prev = end
    return sorted(range(n),key=lambda i:(i//26,keys[i%26]))


def forward(x,k,m):
    route,when,sign = m
    return [(x[src]+sign*k[(src if when=='before' else t)%6])%83
            for t,src in enumerate(coords(len(x),k,route))]


def plants():
    counts = dict(tails=0,ranks=0,verse=0,edits=0)
    assert len(set(A))==83 and A[:30]=='ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ '
    for m in MENU:
        for i in range(26):
            x = list(range(52+i))
            assert decode(forward(x,CUT,m),CUT,m)==x
            counts['tails']+=1
        for v in range(83):
            x = [v]*104
            assert decode(forward(x,CUT,m),CUT,m)==x
            counts['ranks']+=1
    for lang,verses in books():
        for m in MENU:
            for n,s in zip(LENGTHS,verses):
                x = list(map(A.index,s[:n-1]))
                assert len(x)==n-1
                y = forward(x,CUT,m)
                assert decode(y,CUT,m)==x
                counts['verse']+=1
                for t,u in enumerate(coords(n-1,CUT,m[0])):
                    z,w = y.copy(),x.copy()
                    z[t] = (y[t]+1)%83
                    w[u] = (x[u]+1)%83
                    assert decode(z,CUT,m)==w and forward(w,CUT,m)==z
                    counts['edits']+=1
    return counts


def screen(packet,k,physical=None):
    rows = []
    for m in MENU:
        text = []
        for j,y in enumerate(packet):
            x = decode(y,k,m)
            check = forward(x,k,m)
            assert check==y
            if physical:
                raw,chart = physical
                assert [raw[j][0],66]+[chart[v] for v in check]==raw[j]
            text.append(''.join(A[v] for v in x))
        rows.append([score(text),score(text,'[A-Za-zÅÄÖ ]+'),text])
    return rows


def main():
    start = time.perf_counter()
    controls = plants()
    raw,chart,p = eyes()
    assert chart==list(range(83))
    result = dict(controls=controls,menu=MENU,frames=[r[0] for r in raw],lengths=list(map(len,p)),
                  actual=screen(p,CUT,(raw,chart)))
    for arm,seq in [('N',((CUT,shuffle(p,i)) for i in range(1,100))),
                    ('cuts',((k,p) for k in cuts()))]:
        scores,best = [],[[-1],[-1]]
        for i,(k,q) in enumerate(seq,1):
            rows = screen(q,k)
            scores.append([k,[r[:2] for r in rows]])
            for j,row in enumerate(rows):
                for h in range(2):
                    if row[h]>best[h][0]:
                        best[h] = [row[h],i,j,row[2]]
        result[arm] = dict(scores=scores,best=best)
        print(arm,[(b[:3],sum(max(r[h] for r in rows)>=max(r[h] for r in result['actual'])
                               for _,rows in scores)) for h,b in enumerate(best)])
    print(controls,time.perf_counter()-start)
    (OUT/'screen.json').write_text(json.dumps(result,ensure_ascii=False,separators=(',',':'))+'\n')
    seen = set()
    for name,rows in [('actual',result['actual']),('N',result['N']['best']),('cuts',result['cuts']['best'])]:
        for i,r in enumerate(rows):
            if tuple(r[-1]) not in seen:
                print(name,i,r[:-1],*r[-1],sep='\n')
                seen.add(tuple(r[-1]))


if __name__=='__main__':
    main()
