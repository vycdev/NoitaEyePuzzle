"""Public inputs and predeclared comparison packets. Run from repository root with -B."""
import itertools
import json
import random
import sys
import types
from functools import lru_cache
from operator import itemgetter
from pathlib import Path

HERE=Path(__file__).resolve().parent
WORK=HERE.parent
ROOT=WORK.parents[1]
OUT=ROOT/'results/work/W814'
TMP=ROOT/'generated/work_W814'
# Reuse W798's pure Python inputs only. Its final bindings open a W798-only library.
path=WORK/'W798/common.py'
A=types.ModuleType('inputs798')
A.__file__=str(path)
exec(compile(path.read_text().split('dll=C.CDLL(')[0],str(path),'exec'),vars(A))
sys.path.insert(0,str(WORK/'W791'))
import decision as W
import common as C
K=A.K
SEED=random.Random(814).getrandbits(128)
def rng(tag):
    return random.Random(f'814/{SEED}/{tag}')

def save(stem,data):
    raw=json.dumps(data,ensure_ascii=False,separators=(',',':')).encode()+b'\n'
    assert len(raw)<1<<20
    (OUT/(stem+'.json')).write_bytes(raw)

def load(stem):
    return json.loads((OUT/(stem+'.json')).read_text())

@lru_cache(None)
def deals():
    result=[]
    for name,b in A.I.decks().items():
        fresh,s=K.deal(A.I.STOPS[name])
        S,t=A.I.screen.fy(s)
        Q,u=A.I.screen.fy(t)
        assert fresh==list(b) and S==bytes(A.I.replay.shuffled(s))
        assert Q==bytes(A.I.replay.shuffled(s*pow(16807,82,K.P)%K.P))
        assert u==s*pow(K.G,164,K.P)%K.P and list(b[74:])==K.C0
        for g in (S,A.I.inv(S)):
            result.append((b,g,Q))
    assert len(set(m for b,m,q in result))==6
    return result

def eyes():
    rows,meta=A.messages()
    w,tree=C.load_eyes()
    assert rows==list(map(bytes,w))
    return rows,dict(meta,tree=tree)

def packets(rows):
    for arm,n in [('label',83),('head',74)]:
        for i in range(8):
            ident=f'{arm}{i}'
            p=rng(ident).sample(range(n),n)
            models=deals()
            obs=rows
            if n==83:
                obs=[r[:1]+bytes(p[g] for g in r[1:]) for r in rows]
            else:
                models=[(bytes(b[j] for j in p)+b[74:],s,q) for b,s,q in deals()]
            for b,s,q in models:
                assert list(b[74:])==K.C0 and set(b)==set(range(83))
            assert all(A.common(x[1:],y[1:])==A.common(u[1:],v[1:])
                       for (x,u),(y,v) in itertools.combinations(zip(rows,obs),2))
            yield ident,models,obs
    yield 'eye',deals(),rows

@lru_cache(None)
def order(lang,kw,odd):
    alpha=K.ALPHA[lang]
    text,marks=C.literal_parameters(lang,K.KEYWORDS[kw],odd)
    assert text==A.orders(len(alpha))[kw+1]
    return bytes(map(alpha.index,text)),bytes(marks)

@lru_cache(1024)
def moves(s,q,d):
    n=len(s)
    ends=[()]+[(q[r],q[(r+d)%n]) for r in range(n)]
    inv=bytes(W.inverse(s))
    pos=[inv]
    trans=[s]
    for x,y in ends[1:]:
        g=bytearray(s)
        g[x],g[y]=s[y],s[x]
        p=bytes(y if j==x else x if j==y else j for j in inv)
        assert all(g[j]==i for i,j in enumerate(p))
        pos.append(p)
        trans.append(bytes(g))
    return pos,trans,ends

def greedy(s,q,d,lang,kw,odd,start):
    indices,marks=order(lang,kw,odd)
    pos,trans,_=moves(s,q,d)
    slots=C.bank(q[start:]+q[:start],marks,range(1,len(q)+1),pos)
    if len(slots)<len(indices): return None
    r=[0]*len(indices)
    on=[0]*len(indices)
    for i,x,b in zip(indices,slots,marks):
        r[i]=x
        on[i]=b
        assert all(trans[(x+1)*b][j]!=x for j in slots)
    return r,on

def encode(b,s,q,d,r,on,text):
    tr=moves(s,q,d)[1]
    deck=b
    get=[itemgetter(*tr[(x+1)*k]) for x,k in zip(r,on)]
    out=bytearray()
    for c in text:
        out.append(deck[r[c]])
        deck=get[c](deck)
    assert not A.edits.has_double(out)
    return bytes(out)

def physical(rows,b,s,q,d,paths,switch,limit):
    bank={x for path in paths for x,_ in path}
    assert len(bank)<=limit and len(rows)==len(paths)
    bits={}
    for row,path in zip(rows,paths):
        deck=b
        assert len(row)==len(path)
        for g,(r,k) in zip(row,path):
            assert deck[r]==g and k in [0,1]
            if not switch: assert bits.setdefault(r,k)==k
            deck=[deck[j] for j in s]
            if k:
                x,y=q[r],q[(r+d)%len(q)]
                deck[x],deck[y]=deck[y],deck[x]
            assert all(deck[j]!=g for j in bank)
