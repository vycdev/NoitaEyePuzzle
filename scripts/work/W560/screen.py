"""Run from repository root with python3 -B scripts/work/W560/screen.py."""
import csv
import hashlib
import itertools as it
import json
import random
import sys
import time
from collections import Counter
from pathlib import Path

sys.path.insert(0, 'scripts')
import corpus

OUT = Path('results/work/W560')
NAMES = 'E1 W1 E2 W2 E3 W3 E4 W4 E5'.split()
LENGTHS = [98,102,117,101,136,123,118,119,113]
WORDS = ('PLEASE','JUST','TAKE','US','ALL','HOME')
ORDERS = (tuple(range(9)), (0,2,4,6,8,1,3,5,7))


def rng(arm, case):
    digest = hashlib.sha256(f'W560|{arm}|{case}'.encode()).digest()
    return random.Random(int.from_bytes(digest, 'big'))


def legal(body):
    return body[0] == 66 and all(a != b for a,b in zip(body,body[1:]))


def data():
    source = corpus.load()
    with open('data/derived/trigrams.csv') as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == sum(LENGTHS)+9
    bodies = []
    for name,n in zip(corpus.NAMES,LENGTHS):
        m = source[name]
        physical = m['rows']
        tri = corpus.triangles(physical)
        assert tri == m['trigrams']
        # Strip each 3-column parallelogram independently, including tails.
        digits = []
        for u,v in zip(physical[::2],physical[1::2]):
            while u or v:
                block = u[:2]+v[:1]+v[1:3][::-1]+u[2:3]
                assert len(block) in (3,6)
                digits.extend(block[j:j+3] for j in range(0,len(block),3))
                u,v = u[3:],v[3:]
        values = [int(''.join(map(str,d)),5) for d in digits]
        assert values == m['values'] == [x['value'] for x in tri]
        wire = [x for x in rows if x['message']==name]
        assert len(wire)==len(values)==n+1
        for t,r in zip(tri,wire):
            assert all(str(t[k])==r[k] for k in ('index','row_pair','type','value'))
            assert ''.join(map(str,t['digits'])) == r['digits_base5']
        assert legal(values[1:])
        bodies.append(tuple(values[1:]))
    assert len(set(it.chain(*bodies)))==83
    return bodies


def spans():
    for order in ORDERS:
        for route in (order,order[::-1]):
            for i in range(4):
                yield route[i:i+6]


def forms(order):
    for double in ('ALl','AL'):
        yield tuple(double if w=='ALL' else w for w in order)


def menu(order=WORDS):
    seen = set()
    for panels,edge,d,words in it.product(spans(),('start','end'),range(13),forms(order)):
        starts = tuple(1+d if edge=='start' else LENGTHS[p]-d-len(w)
                       for p,w in zip(panels,words))
        key = tuple(zip(panels,starts,words))
        if key not in seen:
            seen.add(key)
            yield (panels,edge,d,words,starts)


def extract(b,g):
    panels,_,_,words,starts = g
    return sum((b[p][s:s+len(w)] for p,s,w in zip(panels,starts,words)),())


def code(x):
    first = {}
    return tuple(first.setdefault(v,i) for i,v in enumerate(x))


def pairs(x):
    return {(i,j) for i,c in enumerate(x) for j in range(i+1,len(x)) if x[j]==c}


def mismatch(t,x):
    return pairs(t)^pairs(x)


def planted(gs):
    for case in range(24):
        r = rng('plant',case)
        g = gs[(case%16)*52+26*((case//2)%2)+24*((case//4)%2)+case%2]
        ps,_,_,ws,ss = g
        alphabet = r.sample([v for v in range(83) if v!=66],82)
        chart = dict(zip(sorted(set(''.join(ws))),alphabet))
        buffers = alphabet[len(chart):]
        packet = [[66]+[buffers[i%2] for i in range(n-1)] for n in LENGTHS]
        for p,w,s in zip(ps,ws,ss):
            packet[p][s:s+len(w)] = [chart[c] for c in w]
        for bad in (False,True):
            if bad:
                packet[ps[5]][ss[5]+3] = buffers[2]  # terminal E
            b = list(map(tuple,packet))
            assert all(map(legal,b))
            t,x = ''.join(ws),extract(b,g)
            assert bool(mismatch(t,x))==bad==(code(t)!=code(x))
            assert len(mismatch(t,x))==3*bad
            yield b,g,bad


def shuffle(b,case):
    r = rng('N1',case)
    out = []
    for body in b:
        x = list(body[1:])
        while True:
            r.shuffle(x)
            if legal([66]+x):
                out.append((66,*x))
                break
    return out


def describe(g):
    ps,e,d,ws,ss = g
    return ['-'.join(NAMES[p] for p in ps),e,d,ws[4],','.join(map(str,ss))]


def main():
    start = time.monotonic()
    gs = list(menu())
    assert len(list(planted(gs)))==48
    b = data()
    hist = Counter()
    best = None
    with (OUT/'placements.csv').open('w') as f:
        out = csv.writer(f,lineterminator='\n')
        out.writerow(['panels','edge','skip','form','body_starts','misses','first_i','first_j'])
        for g in gs:
            t,x = ''.join(g[3]),extract(b,g)
            m = mismatch(t,x)
            assert bool(m)==(code(t)!=code(x))
            out.writerow(describe(g)+[len(m),*min(m,default=('',''))])
            hist[len(m)]+=1
            if best is None or len(m)<best[0]:
                best = (len(m),describe(g),t,x,sorted(m))
    print(len(gs),best,hist,flush=True)
    ph,pm = Counter(),Counter()
    with (OUT/'orders.csv').open('w') as f:
        out = csv.writer(f,lineterminator='\n')
        out.writerow(['order','placements','hits','minimum','ties_at_minimum'])
        for order in it.permutations(WORDS):
            expected = {w:pairs(''.join(w)) for w in forms(order)}
            scores = Counter()
            for g in menu(order):
                x = extract(b,g)
                s = len(expected[g[3]]^pairs(x))
                assert (s==0)==(code(''.join(g[3]))==code(x))
                scores[s]+=1
            assert sum(scores.values())==len(gs)
            ph[scores[0]]+=1
            pm[min(scores)]+=1
            out.writerow([' '.join(order),len(gs),scores[0],min(scores),scores[min(scores)]])
    print(ph,pm,flush=True)
    expected = [code(''.join(g[3])) for g in gs]
    nh = Counter()
    for i in range(999):
        sample = shuffle(b,i)
        nh[sum(code(extract(sample,g))==e for g,e in zip(gs,expected))]+=1
    summary = dict(placements=len(gs),closest=best,distances=hist,order_hits=ph,
                   order_minima=pm,N1_hits=nh,elapsed=time.monotonic()-start)
    print(summary)
    (OUT/'primary.json').write_text(json.dumps(summary,indent=2)+'\n')


if __name__=='__main__':
    main()
