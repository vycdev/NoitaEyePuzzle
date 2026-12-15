"""Shared input checks and literal pair model. Run from repository root with -B."""
import csv
import hashlib
import json
import math
import os
from pathlib import Path
import random
import sys
import time
from functools import lru_cache
from itertools import product
from typing import NamedTuple
import numpy as np

HERE = Path(__file__).resolve().parent
assert __debug__ and HERE.parents[2] == Path.cwd()
G = Path('generated/work_W833')
R = Path('results/work/W833')
os.environ.update(W721_ROOT='.', W709_WORK=str(G))
sys.path[:0] = [str(HERE.parent/x) for x in ('W733','W735')]
import shared as S
import w735lib as Q

L = S.w21
DEALS = S.deals()
STOP = dict(Q.STOPS)
UNITS = tuple(i for i in range(82) if math.gcd(i,82)==1)
LANGS = ('EN','FI')
ALPHA = dict(zip(LANGS,S.w9.ALPHA.values(),strict=True))
KEYS = S.KEYS
LAWS = S.LAWS
LIMITS = (27,30,37)

def rng(tag):
    return random.Random(f'833/{tag}')

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def save(name,data):
    raw = json.dumps(data,ensure_ascii=False,indent=1,allow_nan=False).encode()+b'\n'
    assert len(raw) < 1<<20
    (R/name).write_bytes(raw)
    print(name,len(raw),flush=True)

class Cell(NamedTuple):
    stop: str
    rule: tuple
    flip: int
    @property
    def h(self):
        return L.start_of(*self.rule)
    @property
    def tag(self):
        return '-'.join([self.stop,*self.rule,'IW'[1-self.flip]])
    @property
    def deck(self):
        return DEALS['D9' if self.stop=='s9' else 'D']

CELLS = [Cell(*t) for t in product(STOP,L.YRULES,range(2))]
assert len(CELLS)==36

@lru_cache(None)
def clocks(stop):
    # W735's ordinary path and a separate jump-ahead draw list.
    a=Q.shuffles(STOP[stop],160)
    b=Q.shuffles_independent(STOP[stop],160)
    assert np.array_equal(a,b) and np.all(np.sort(a,axis=1)==np.arange(82))
    inv=Q.inv_rows(a)
    assert np.array_equal(inv,b.argsort(axis=1))
    return a.tolist(),inv.tolist()

def mask(cell,z):
    q=clocks(cell.stop)[cell.flip]
    return [q[t][v] for t,v in enumerate(z)]

def wire(cell,B,z,fields):
    return S.wire(B,cell.rule,mask(cell,z),fields)

def physical(cell,B,msg):
    # Direct physical lists with positions found by linear search. Retain
    # a relabelled c2 for both the barred card and reset swap.
    h=cell.h
    top=B[0] if h==1 else msg[2]
    cards=B[:]
    machine=cell.rule[0]=='M'
    if machine and h==3:
        i=cards.index(top)
        cards[0],cards[i]=top,cards[0]
    q=clocks(cell.stop)[cell.flip]
    z=[]
    for t,c in enumerate(msg[h:]):
        if c==top:
            return z,t
        if machine:
            r=cards.index(c)
            assert cards[0]==top and r>0
            cards[0],cards[r]=c,top
            if cell.rule[1].endswith('U1'):
                cards=[c]+cards[1+r:]+cards[1:1+r]
            y=r-1
        else:
            y=B.index(c)-(B.index(c)>B.index(top))
        z.append(q[t].index(y))
        top=c
    return z,None

def trace(cell,B,msgs):
    inv=clocks(cell.stop)[1-cell.flip]
    zs=[]; bars=[]
    for p,msg in enumerate(msgs):
        ref,err=physical(cell,B,msg)
        if err is not None:
            bars.append((p,err))
            assert err==0 and cell.h==1 and msg[1]==B[0]
            continue
        y,e=L.y_streams(B,[msg],cell.rule)
        assert e==[None]
        if cell.h==1 or msg[2]==5:
            assert y[0]==S.inverse(B,cell.rule,msg)
        z=[inv[t][v] for t,v in enumerate(y[0])]
        assert z==ref and wire(cell,B,z,msg[:cell.h])==msg
        zs.append(z)
    return (None if bars else zs),bars

def packets(kind):
    msgs=S.w9.load_wires()
    assert msgs==L.load_messages()==L.load_trigrams()
    assert all(m[1:3]==[66,5] for m in msgs)
    for group,n in [(msgs[:3],24),(msgs[-3:],20)]:
        assert len({tuple(m[1:1+n]) for m in group})==1
        assert len({m[n+1] for m in group})==3
    assert all(B[74:]==[m[0] for m in msgs] for B in DEALS.values())
    if kind=='eyes':
        yield 'eyes',msgs,list(range(74)),None
    else:
        for i in range(8):
            perm=rng(f'labels/{i}').sample(range(83),83)
            labelled=[[m[0]]+[perm[c] for c in m[1:]] for m in msgs]
            yield f'labels{i}',labelled,list(range(74)),perm
        for i in range(8):
            order=rng(f'heads/{i}').sample(range(74),74)
            yield f'heads{i}',msgs,order,None

def matrices(key):
    a,b,c,d,e,f=[ord(key[i%len(key)]) for i in range(6)]
    return ((1+a*b)%82,a%82,b%82,1),tuple(i%82 for i in (c,d,e,f)),(0,0)

def chart(law,key):
    alpha=ALPHA[law[:2]]
    return dict(zip(S.keyed(alpha,key),LAWS[law],strict=True))

def det(M):
    a,b,c,d=M
    return a*d-b*c

def invert(M,m=82):
    a,b,c,d=M
    k=pow(det(M),-1,m)
    return tuple((v*k)%m for v in (d,-b,-c,a))

def forward(x,M,N,offset,m=82):
    a,b,c,d=invert(M,m)
    e,f,g,h=N
    u=v=0
    z=[]
    for i in range(0,len(x)-1,2):
        r=x[i]-e*u-f*v-offset[0]
        s=x[i+1]-g*u-h*v-offset[1]
        u,v=(a*r+b*s)%m,(c*r+d*s)%m
        z.extend((u,v))
    if len(x)%2: z.append(x[-1])
    return z

def decode(z,M,N,offset,m=82):
    a,b,c,d=M
    e,f,g,h=N
    u=v=0
    x=[]
    for i in range(0,len(z)-1,2):
        p,q=z[i:i+2]
        x.extend(((a*p+b*q+e*u+f*v+offset[0])%m,
                  (c*p+d*q+g*u+h*v+offset[1])%m))
        u,v=p,q
    if len(z)%2: x.append(z[-1])
    return x

def literal(z,key):
    # Independent shear composition, then undo the two shears in reverse.
    a,b,c,d,e,f=map(ord,(key*6)[:6])
    x=[]
    j=k=0
    for p,q in zip(z[::2],z[1::2]):
        t=(q+b*p)%82
        x.extend(((p+a*t+c*j+d*k)%82,(t+e*j+f*k)%82))
        j,k=p,q
    if len(z)%2: x.append(z[-1])
    u=v=0
    for i in range(0,len(x)-1,2):
        t=x[i+1]-e*u-f*v
        p=(x[i]-c*u-d*v-a*t)%82
        u,v=p,(t-b*p)%82
        assert [u,v]==z[i:i+2]
    return x

def events(zs):
    arr=[]
    for z in zs:
        u=v=0
        for i in range(0,len(z)-1,2):
            p,q=z[i:i+2]
            arr.append([p,q,u,v])
            u,v=p,q
    return arr

def endpoints(zs):
    return [z[-1] for z in zs if len(z)%2]

def timed(start):
    return dict(wall_s=round(time.perf_counter()-start,4),cpu_s=round(time.process_time(),4))
