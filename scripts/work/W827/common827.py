"""Shared public input and decision bindings. Run with python3 -B from repo root."""
import ctypes as ct
import itertools as it
import json
from pathlib import Path
import random
import sys
import time
from functools import lru_cache

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
TMP=ROOT/'generated/work_W827'
OUT=ROOT/'results/work/W827'
sys.path.insert(0,str(HERE.parent/'W814'))
import setup814 as W
# Redirect only W814's library path, before its sparse binding is imported.
W.TMP=TMP
sys.path.insert(0,str(HERE.parent/'W814'))
import sparse as old
def rng(tag):
    return random.Random(f'W827/{tag}')

def save(stem,record):
    raw=json.dumps(record,separators=(',',':'),ensure_ascii=False).encode()+b'\n'
    assert len(raw)<1<<20
    (OUT/(stem+'.json')).write_bytes(raw)

def load(stem):
    return json.loads((OUT/(stem+'.json')).read_text())

def packets():
    rows,meta=W.eyes()
    return W.packets(rows)

def pack(obs):
    assert 0<len(obs)<=9 and max(map(len,obs))<=142
    return b''.join(bytes([len(w)])+bytes(w).ljust(142,b'\0') for w in obs)

P,I,D,L=ct.c_char_p,ct.c_int,ct.c_double,ct.c_longlong
chron=ct.CDLL(str(TMP/'chron.dylib')).chronological
chron.argtypes=[I,I,P,P,P,P,I,I,I,D,ct.POINTER(L)]
chron.restype=I
def check(b,s,q,obs,k,limit=37,cap=500000,seconds=60):
    counters=(L*4)()
    code=chron(len(b),len(obs),b,s,q,pack(obs),k,limit,cap,seconds,counters)
    return [code,*counters]

def tiny(n,T,limit,ks):
    """Enumerate the complete output universe from reader sequences and legal moves."""
    b=bytes(range(n))
    pairs=list(it.product(map(bytes,it.product(b,repeat=T)),repeat=2))
    paths=[(w,set(b''.join(w))) for w in pairs if len(set(b''.join(w)))<=limit]
    for s,q in it.product(map(bytes,it.permutations(b)),repeat=2):
        cost={}
        for y in it.product(b,repeat=n):
            active=sum(i!=j for i,j in zip(q,y))
            if active>max(ks): continue
            safe=set()
            for r in b:
                deck=[i for i in s]
                deck[q[r]],deck[y[r]]=deck[y[r]],deck[q[r]]
                safe.add((r,deck.index(r)))
            for path,bank in paths:
                if any(r in bank and l in bank for r,l in safe): continue
                out=[]
                for word in path:
                    deck=b
                    labels=bytearray()
                    for r in word:
                        labels.append(deck[r])
                        deck=[deck[j] for j in s]
                        deck[y[r]],deck[q[r]]=deck[q[r]],deck[y[r]]
                        assert deck.index(labels[-1]) not in bank
                    out.append(bytes(labels))
                cost[tuple(out)]=min(active,cost.get(tuple(out),n+1))
        for obs in pairs:
            for k in ks: yield b,s,q,obs,k,limit,int(cost.get(obs,n+1)<=k)

FIELDS='nodes splits hit_steps audit_steps empty no_hit forced pairs excess longest events indirect width witness_marks depth hit_options singleton'.split()
@lru_cache(None)
def binding():
    fn=ct.CDLL(str(TMP/'repair.dylib')).repair
    fn.argtypes=[I,I,P,P,P,P,I,I,I,I,P,D,ct.POINTER(L)]
    fn.restype=I
    return fn
def solve(b,s,q,obs,k=5,limit=37,cap=5000000,horizon=12,guide=None,seconds=60):
    counters=(L*len(FIELDS))()
    start=time.process_time()
    code=binding()(len(b),len(obs),b,s,q,pack(obs),k,limit,cap,horizon,guide,seconds,counters)
    return dict(code=code,cpu=time.process_time()-start,**dict(zip(FIELDS,counters)))
