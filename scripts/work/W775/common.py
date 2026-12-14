"""Input, interval semantics, and checks for W775. No text inference."""
from pathlib import Path
from collections import defaultdict, Counter
from fractions import Fraction
import sys, random, json, time, itertools

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'W764'))
import w764lib as L
from w764lib import W
# W764 adds W709 to sys.path. Prefer this work item for same-named modules.
sys.path.insert(0,str(HERE))
OUT = HERE.parents[2] / 'results/work/W775'
GEN = HERE.parents[2] / 'generated/work_W775'
A_LIST = (27,30,37)
SETTINGS = list(itertools.product(range(3),(1,3),'RF'))

def save(name, value):
    (OUT / (name+'.json')).write_text(json.dumps(value, separators=(',',':'))+'\n')

def packets():
    ws = L.wires()
    assert all(w[1:3]==[66,5] for w in ws)
    for i,k in ((0,24),(6,20)):
        assert len({tuple(w[1:k+1]) for w in ws[i:i+3]})==1
    deck=L.decks()
    rng=random.Random(775)
    yield 'eye',ws,deck
    for i in range(8):
        r=list(range(83)); rng.shuffle(r)
        yield 'labels'+str(i), [[w[0]]+[r[x] for x in w[1:]] for w in ws],deck
    for i in range(8):
        v=list(range(74)); rng.shuffle(v)
        d={k:tuple(B[j] for j in v)+B[74:] for k,B in deck.items()}
        yield 'deck'+str(i),ws,d

def trace(ws,B,frame):
    """Deduplicate (predecessor, deleted rank, clock), not just glyph pairs."""
    pos={x:i for i,x in enumerate(B)}
    ev=set()
    for w in ws:
        g=B[0] if frame==1 else w[2]
        for t,x in enumerate(w[frame:]):
            if x==g:
                return None
            y=pos[x]-(pos[g]<pos[x])
            assert y==[h for h in B if h!=g].index(x)
            ev.add((g,y,t))
            g=x
    return sorted(ev)

def events(ev,turn,n=82):
    cons=defaultdict(set)
    for g,y,t in ev:
        cons[(turn[g]+y)%n].add((y,t))
    return {e:sorted(v) for e,v in cons.items()}

def slot(B):
    return [B.index(x)%(len(B)-1) for x in range(len(B))]

def bins(m,o,s):
    if s=='F':
        return Fraction(o,m),Fraction(o+1,m)
    if m==1:
        return Fraction(0),Fraction(1)
    return max(0,Fraction(2*o-1,2*m-2)),min(1,Fraction(2*o+1,2*m-2))

def order_check(cons,book):
    """DFS on explicit edges vs Kahn via all pairs of sorted counts."""
    n=len(book)
    E=set(); H=set()
    for b,v in cons.items():
        cuts=[(b-c)%n for c in range(n) if c!=b and book[b]==book[c]]
        for k in cuts:
            E.update((i,j) for y,i in v if y<k for z,j in v if z>=k)
        ct=[(sum(book[(b-i)%n]==book[b] for i in range(1,y+1)),t) for y,t in v]
        H.update((i,j) for l,i in ct for r,j in ct if l<r)
    assert E==H
    adj=defaultdict(list)
    for i,j in E:
        adj[i].append(j)
    seen=set(); path=set()
    def dfs(v):
        if v in path: return False
        if v in seen: return True
        path.add(v); seen.add(v)
        if not all(dfs(w) for w in adj[v]): return False
        path.remove(v)
        return True
    ok=all(dfs(i) for i in list(adj))
    while H:
        sources={i for i,j in H}-{j for i,j in H}
        if not sources: break
        H={(i,j) for i,j in H if i not in sources}
    assert ok==(not H)
    return ok,len(E)

def validate(ev,turn,book,s,dr=None):
    """Physical copy order, then exact bin intersection, then integer emission."""
    n=len(book)
    pools=L.make_pools(book)
    lim=defaultdict(lambda:(0,1))
    for g,y,t in ev:
        a=turn[g]
        b=(a+y)%n
        pool=pools[book[b]]
        o=sorted(pool,key=lambda z:(z-a)%n).index(b)
        l,h=bins(len(pool),o,s)
        i,j=lim[t]
        lim[t]=max(i,l),min(j,h)
        if lim[t][0]>=lim[t][1]: return False
    tape={t:(Fraction(dr[t],L.P) if dr is not None else Fraction(i+j)/2) for t,(i,j) in lim.items()}
    for g,y,t in ev:
        a=turn[g]; pool=pools[book[(a+y)%n]]
        u=tape[t]; m=len(pool)
        o=int(m*u if s=='F' else (m-1)*u+Fraction(1,2))
        if sorted((z-a)%n for z in pool)[o]!=y: return False
    return True
