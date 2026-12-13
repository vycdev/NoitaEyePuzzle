"""Run from repository root with python3 -B."""
import sys, time, hashlib, random, json, itertools
from pathlib import Path
from collections import Counter
sys.path[1:1]=['scripts/work/W536','scripts']
import replay, screen
OUT=Path('results/work/W628')
TMP=Path('generated/work_W628')
names=screen.NAMES

def inputs():
    body=replay.physical()[0]
    assert body==screen.load()[0] and all(s[0]==66 for s in body)
    return body

def seed(arm,i):
    return random.Random(int.from_bytes(hashlib.sha256(f'W628|{arm}|{i}'.encode()).digest(),'big'))

def bits(m):
    while m:
        u=m&-m
        yield u.bit_length()-1
        m-=u

def size(m):
    return bin(m).count('1')

def graph(xs):
    g={}
    peaks=[]
    for s in xs:
        span={v:(s.index(v),len(s)-1-s[::-1].index(v)) for v in set(s)}
        for v,(a,b) in span.items():
            g[v]=g.get(v,0)|sum(1<<w for w,(c,d) in span.items() if w!=v and a<=d and c<=b)
        loads=[sum(a<=t<=b for a,b in span.values()) for t in range(len(s))]
        peaks.append([max(loads),loads.index(max(loads))])
    return g,peaks

def events(xs,slots=None):
    g={}
    peaks=[]
    for s in xs:
        left=Counter(s)
        live={}
        peak=[0,None]
        for t,v in enumerate(s):
            if v not in live:
                g.setdefault(v,0)
                c=slots[v] if slots is not None else next(i for i in range(len(live)+1) if i not in live.values())
                assert c not in live.values()
                for w in live:
                    g[v]|=1<<w
                    g[w]|=1<<v
                live[v]=c
            if len(live)>peak[0]:
                peak=[len(live),t]
            left[v]-=1
            if not left[v]:
                del live[v]
        assert not live
        peaks.append(peak)
    return g,peaks

def clique(g):
    best=[]
    def visit(path,m):
        nonlocal best
        order=[]
        original=m
        k=0
        while m:
            k+=1
            available=m
            while available:
                b=available&-available
                v=b.bit_length()-1
                order.append((v,k))
                m^=b
                available&=m&~g[v]
        for v,k in reversed(order):
            original^=1<<v
            if len(path)+k<=len(best):return
            q=original&g[v]
            if q: visit(path+[v],q)
            else: best=path+[v]

    visit([],sum(1<<v for v in g))
    return best

def greedy(g,q,rng):
    slots={v:i for i,v in enumerate(q)}
    colors=[1<<v for v in q]
    rem=sum(1<<v for v in g if v not in slots)
    sat={v:sum(1<<i for i,c in enumerate(colors) if g[v]&c) for v in bits(rem)}
    while rem:
        v=max(bits(rem),key=lambda v:(size(sat[v]),size(g[v]&rem)+rng.random()*6))
        avail=[i for i,c in enumerate(colors) if not g[v]&c]
        if not avail: colors.append(0)
        i=rng.choice(avail) if avail else len(colors)-1
        colors[i]|=1<<v
        rem^=1<<v
        slots[v]=i
        for w in bits(rem&g[v]):
            sat[w]|=1<<i
    return [list(bits(c)) for c in colors]

def verify(xs,q,groups):
    slots={v:i for i,c in enumerate(groups) for v in c}
    g,p=events(xs,slots)
    assert len(slots)==sum(map(len,groups))==len(g)
    assert all(g[v]>>w&1 for v,w in itertools.combinations(q,2))
    assert (g,p)==graph(xs)

def cases(x):
    for frame,t in [('body',0),('payload',1)]:
        for i,name in enumerate(['all']+names):
            yield frame+'_'+name,[s[t:] for j,s in enumerate(x) if j+1!=i]
