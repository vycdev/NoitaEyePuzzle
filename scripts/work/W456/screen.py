"""Run from repository root with python3 -B. No dependencies."""
import csv
import json
from pathlib import Path
from random import Random
from math import sqrt
from time import perf_counter

OUT = Path('results/work/W456')
DATA = Path('data/derived')
D = range(2, 9)
NAMES = ['east1','west1','east2','west2','east3','west3','east4','west4','east5']


def load():
    with (DATA/'trigrams.csv').open() as f:
        rows = list(csv.DictReader(f))
    panels, seams = [], []
    for name in NAMES:
        body = [r for r in rows if r['message']==name]
        assert [int(r['index']) for r in body] == list(range(len(body)))
        panels.append([int(r['value']) for r in body[1:]])
        seams.append([i for i,r in enumerate(body[1:]) if r['row_pair']!=body[i]['row_pair']])
    assert sum(map(len,panels))==1027 and sum(map(len,seams))==34
    assert all(min(s)>=24 for s in seams)
    return panels,seams


def bitrows(n, edges):
    # Bits index path endpoints relative to suffix start.
    marks = sum(1 << (i-24) for i in edges)
    v = marks
    result = []
    for d in D:
        v |= marks << (d-1)
        result.append(v & ((1<<n)-(1<<d)))
    return result


def events(body):
    last = {}
    bits = [0]*9
    for i,x in enumerate(body[24:]):
        d = i-last.get(x,-100)
        if d<=8:
            bits[d] |= 1<<i
        last[x]=i
    assert not bits[1]
    return bits[2:]


def pop(x):
    return bin(x).count('1')


def assemble(rows,lengths):
    return [(sum((r[j]<<offset for r,offset in zip(rows,lengths)),0)) for j in range(7)]


def score(n,c,k,x):
    if c==0 or c==n:
        return None
    if not k or k==n:
        return 0.
    return (n*x-k*c)*sqrt((n-1)/(k*(n-k)*c*(n-c)))


def peak(values):
    return max(v for v in values if v is not None)


def advantage(z):
    return max(z[0])>0 and all(max(z[0][:w-2])>peak(r) for w,r in zip((6,7),z[1:]))


class Design:
    def __init__(self,panels,seams):
        self.ns = ns = [len(b)-24 for b in panels]
        self.N = [sum(ns)-9*d for d in D]
        self.offset = [sum(ns[:i]) for i in range(9)]
        self.rot = [[bitrows(n,[24+(s-24+h)%n for s in ss]) for h in range(n)]
                    for n,ss in zip(ns,seams)]
        self.layouts = [assemble([r[0] for r in self.rot],self.offset)]
        for w in (6,7):
            self.layouts.append(assemble([bitrows(n,range(24+(-24)%w,n+24,w))
                                          for n in ns],self.offset))
        self.C = list(map(pop,self.layouts[0]))

    def measure(self,bodies):
        hits = assemble([events(b) for b in bodies],self.offset)
        K = list(map(pop,hits))
        return [[score(n,pop(m),k,pop(m&h)) for n,m,k,h in zip(self.N,mask,K,hits)]
                for mask in self.layouts]

    def shifts(self,bodies,rng,count):
        hits = [events(b) for b in bodies]
        K = list(map(pop,assemble(hits,self.offset)))
        table = [[[(pop(m),pop(m&h)) for m,h in zip(row,hit)] for row in r]
                 for r,hit in zip(self.rot,hits)]
        for _ in range(count):
            selected = [rng.choice(t) for t in table]
            C,X = zip(*[(sum(c),sum(x)) for c,x in (zip(*col) for col in zip(*selected))])
            yield [score(*args) for args in zip(self.N,C,K,X)]

    def shuffles(self,bodies,rng,count):
        for _ in range(count):
            hits = assemble([events(shuffle(b,rng)) for b in bodies],self.offset)
            yield [score(n,c,pop(h),pop(h&m)) for n,c,h,m in
                   zip(self.N,self.C,hits,self.layouts[0])]


def shuffle(body,rng):
    a=body[24:]
    while True:
        rng.shuffle(a)
        if a[0]!=body[23] and all(x!=y for x,y in zip(a,a[1:])):
            return body[:24]+a


def plant(panels,seams,rng,reset):
    while True:
        result=[]
        for panel,ss in zip(panels,seams):
            b=[]
            start=0
            for i in range(len(panel)):
                if reset and i in ss:
                    start=i
                forbidden=b[max(min(start,i-1),i-8):]
                x=rng.randrange(83)
                while x in forbidden:
                    x=rng.randrange(83)
                b.append(x)
            result.append(b)
        if len(set().union(*result))==83:
            return result


def test(design,bodies,r1,r2):
    z=design.measure(bodies)
    top=max(z[0])
    refs=[design.shifts(bodies,r1,999),design.shuffles(bodies,r2,399)]
    tails=[sum(max(v)>=top-1e-12 for v in ref) for ref in refs]
    p=[(t+1)/n for t,n in zip(tails,(1000,400))]
    return dict(z=z,top=top,advantage=advantage(z),ties_or_higher=tails,p=p,
                call=advantage(z) and max(p)<=.05)


def main():
    start=perf_counter()
    panels,seams=load()
    design=Design(panels,seams)
    rng=Random(45603)
    ref=Random(45604)
    pairs=[]
    for i in range(24):
        pair=[test(design,plant(panels,seams,rng,reset),ref,ref) for reset in (True,False)]
        pairs.append(pair)
    eye=test(design,panels,Random(45601),Random(45602))
    info=dict(correct=sum(a['call'] and not b['call'] for a,b in pairs),
              eye=eye,seams=seams,seconds=perf_counter()-start)
    print(info)
    (OUT/'screen.json').write_text(json.dumps(dict(**info,pairs=pairs),indent=1)+'\n')


if __name__=='__main__':
    main()
