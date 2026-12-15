"""Public inputs, physical literal replay, independent rank and draw tables."""
import json
import random
import sys
import time
from collections import Counter
from functools import lru_cache
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
GEN = ROOT/'generated/work_W809'
OUT = ROOT/'results/work/W809'
sys.path.insert(0,str(HERE.parent/'W795'))
import model as prior
from model import C, L, W, old
import literal as direct
sys.path.insert(0,str(HERE))

assert Path(direct.__file__).resolve() == HERE.parent/'W795/literal.py'
assert Path(old.P.__file__).resolve() == HERE.parent/'W764/plants.py'
# W795 sets a path for its own optional input copies. Require repository originals.
W.WORK = GEN
for name, rel in W.REPO_PATHS.items():
    assert W.dpath(name) == ROOT/rel

def save(name, value):
    z=json.dumps(value,ensure_ascii=False,separators=(',',':'))+'\n'
    assert len(z.encode())<2**20
    (OUT/(name+'.json')).write_text(z)

def rng(tag):
    return random.Random('809/'+tag)

def packets():
    ws,D=prior.inputs()
    yield 'eye',ws,D
    r=rng('labels')
    for j in range(8):
        p=list(range(83)); r.shuffle(p)
        yield 'l'+str(j),[[w[0]]+[p[c] for c in w[1:]] for w in ws],D
    r=rng('heads')
    for j in range(8):
        p=list(range(74)); r.shuffle(p)
        yield 'd'+str(j),ws,{k:tuple(B[x] for x in p)+B[74:] for k,B in D.items()}

@lru_cache(None)
def originals():
    return {k[:-2]:v for k,v in prior.books().items() if k.endswith('/0')}

def turns(B, word):
    n=len(B)-1
    return [(B.index(g)+word[B.index(g)%len(word)])%n for g in range(n+1)]

@lru_cache(None)
def tape(i):
    dr=L.draws(L.NAMED[i][1],200)
    assert dr==[W.S0*pow(16807,k+1+(9,82,83)[i],W.P)%W.P for k in range(len(dr))]
    return dr

def trace(ws,B,f):
    ev,full=prior.ranks(ws,B,f)
    if ev is None:
        assert any(w[f]==(B[0] if f==1 else w[2]) for w in ws)
        return None
    data=sorted((B.index(g),y,t) for g,y,t in ev)
    back=set()
    for w in ws:
        prev=B[0] if f==1 else w[2]
        for t,h in enumerate(w[f:]):
            d=list(B)
            x=d.index(prev); d.pop(x)
            back.add((x,d.index(h),t))
            prev=h
    assert data==sorted(back)
    return data

def verify(ws,B,f,s,i,word,book):
    dr=tape(i)
    a=turns(B,word)
    for x,g in enumerate(B):
        assert a[g]==(x+word[x%len(word)])%82
    return [direct.verify(B,f,s,book,a,dr,w) for w in ws]

def literals():
    start=time.monotonic()
    rows=[]
    for name,ws,D in packets():
        hist=Counter(); full=[]; complete=deleted=0
        for i,f,s in C.SETTINGS:
            B=D[L.NAMED[i][0]]
            for label,book in originals().items():
                for j,key in enumerate(W.KEYWORDS):
                    w=W.keyvec(key)
                    assert w==tuple(ord(c)%82 for c in key)
                    checks=verify(ws,B,f,s,i,w,book)
                    for panel,(fail,txt) in zip(W.PANELS,checks):
                        hist[len(txt)]+=1
                        if fail is None:
                            complete+=1
                            print('READ',name,i,f,s,label,key,panel,repr(txt),flush=True)
                        elif fail[3]<0: deleted+=1
                    if name=='eye': full.append([i,f,s,label,j,[q[0] for q in checks]])
        print(name,hist,complete,deleted,flush=True)
        rows.append(dict(packet=name,hist=hist,complete=complete,deleted=deleted,first=full))
    save('literal',dict(fields='stop frame sampler book keyword nine_conflicts',conflict='t g glyph y m seen required',
        books=originals(),keys=W.KEYWORDS,elapsed=time.monotonic()-start,rows=rows))

if __name__=='__main__':
    literals()
