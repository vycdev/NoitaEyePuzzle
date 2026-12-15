"""Supplied pairs, shared modular steps, and exact reader completion. Run from repo root."""
import ctypes as C
import functools
import itertools
import json
import math
import random
import sys
import types
from pathlib import Path
from typing import NamedTuple

BASE = Path(__file__).resolve().parents[3]
OUT = BASE/'results/work/W817'
TMP = BASE/'generated/work_W817'
WORK = BASE/'scripts/work'
sys.path[:0] = [str(WORK/w) for w in ('W714','W709','W767')]
import inputs as I
from search import Budget, Cap, pattern
import w709lib as K
import w767lib as edits

# W798's pure Python inputs only. No library initialization or W777 symlink setup.
file = WORK/'W798/common.py'
src = file.read_text()
common = types.ModuleType('common')
common.__file__ = str(file)
exec(compile(src[:src.index('dll=C.CDLL')],str(file),'exec'),vars(common))
cycles = common.bank_api.cycles
books = common.books
ROOT = random.Random(817).getrandbits(128)


def rng(tag):
    return random.Random(f'W817/{ROOT}/{tag}')


def save(name, value):
    raw = json.dumps(value, ensure_ascii=False, separators=(',',':')).encode()+b'\n'
    assert len(raw) < 1<<20
    (OUT/name).write_bytes(raw)


def menu():
    # W798 checked B and first gather S. Drop its exchange and keyword.
    spec = common.menu(27)
    for name in I.STOPS:
        b,s,_,_ = spec[name+'+.0']
        assert all(m.b==b and m.s==s for key,m in spec.items() if key.startswith(name+'+.'))
        yield name,b,s


class Rings:
    def __init__(self, b, s):
        self.b,self.s = b,s
        n = len(s)
        assert sorted(b)==sorted(s)==list(range(n))
        self.c = cycles(s)
        self.order = math.lcm(*map(len,self.c))
        self.pos = {b[j]:(i,t) for i,C in enumerate(self.c) for t,j in enumerate(C)}
        self.sizes = list(map(len,self.c))

    def fixed(self, wire):
        return [i for i,g in enumerate(wire) if self.s[self.b.index(g)]==self.b.index(g)]

    def draw(self, rand, a):
        # Exclude full cycles. Conditioning on a random list gives a uniform bank
        # and a uniform assignment, not a uniform draw over all legal keys.
        assert sum(m-1 for m in self.sizes)>=a
        while True:
            R=rand.sample(range(len(self.b)),a)
            if all(set(c)-set(R) for c in self.c):
                break
        D=[]
        for r in R:
            i,t=self.pos[self.b[r]]
            while True:
                k=rand.randrange(self.order)
                if self.c[i][(t-k)%self.sizes[i]] not in R:
                    D.append(k)
                    break
        return R,D

    def emit(self, text, key):
        R,D=key
        h=0
        out=[]
        for x in text:
            i,t=self.pos[self.b[R[x]]]
            out.append(self.b[self.c[i][(t+h)%self.sizes[i]]])
            h+=D[x]
        return bytes(out)


def power(s, k):
    acc=bytes(range(len(s)))
    while k:
        lut=s.ljust(256,b'\0')
        if k&1:
            acc=acc.translate(lut)
        s=s.translate(lut)
        k//=2
    return acc


def physical(m, text, key, safe=True):
    """Raise S by squaring and actually gather the full deck after printing."""
    r,d=key
    assert len(set(r))==len(r)==len(d) and all(0<=v<m.order for v in d)
    moves=[power(m.s,k) for k in d]
    if safe:
        assert all(mv.index(x) not in r for mv,x in zip(moves,r))
    deck=m.b
    row=[]
    for x in text:
        row.append(deck[r[x]])
        deck=moves[x].translate(deck.ljust(256,b'\0'))
    assert not safe or not edits.has_double(row)
    return bytes(row)


def prime_powers(n):
    p=2
    while n>1:
        q=1
        while n%p==0:
            q*=p
            n//=p
        if q>1:
            yield q
        p+=1


def dot(u,v):
    return sum(a*b for a,b in zip(u,v))


class Space:
    """An affine set in (Z/q)^a. The generators need not be independent."""
    def __init__(self, a, q):
        self.q=q
        self.z=[0]*a
        self.G=[[int(i==j) for j in range(a)] for i in range(a)]

    def restrict(self, w, v, m):
        # w.d=v (mod m) where m is the p-part seen by this equation.
        if m==1:
            return True
        b=(v-dot(w,self.z))%m
        t=[dot(w,g)%m for g in self.G]
        h=math.gcd(m,*t)
        if b%h:
            return False
        if h==m:
            return True
        # A prime power guarantees one coefficient attains the gcd.
        k=next(i for i,x in enumerate(t) if math.gcd(x,m)==h)
        u=pow(t[k]//h,-1,m//h)
        pivot=[(x*u)%self.q for x in self.G[k]]
        def add(g,b):
            return [(x+b*y)%self.q for x,y in zip(g,pivot)]
        if b:
            self.z=add(self.z,b//h)
        for i,x in enumerate(t):
            if i!=k and x:
                self.G[i]=add(self.G[i],-x//h)
        # Keep every lift of that pivot, even when m < q.
        lift=[x*(m//h)%self.q for x in pivot]
        if any(lift):
            self.G[k]=lift
        else:
            del self.G[k]
        return True

    def copy(self):
        v=Space.__new__(Space)
        v.q,v.z,v.G=self.q,self.z,self.G.copy()
        return v


class System:
    def __init__(self,a,order):
        self.a,self.order=a,order
        self.factors=[Space(a,q) for q in prime_powers(order)]

    def copy(self):
        s=System.__new__(System)
        s.a,s.order=self.a,self.order
        s.factors=[f.copy() for f in self.factors]
        return s

    def add(self,w,v,m):
        assert self.order%m==0
        return all(f.restrict(w,v,math.gcd(m,f.q)) for f in self.factors)

    def image(self,w,c,m):
        # The integer values c+w.d form one residue class modulo a divisor of m.
        z,g=0,1
        for f in self.factors:
            k=math.gcd(m,f.q)
            if k>1:
                h=math.gcd(k,*(dot(w,r) for r in f.G))
                if h>1:
                    z+=((dot(w,f.z)-z)*pow(g,-1,h)%h)*g
                    g*=h
        return range((c+z)%g,m,g)

    def point(self):
        d=[0]*self.a
        for f in self.factors:
            u=self.order//f.q
            scale=u*pow(u,-1,f.q)
            d=[(x+scale*y)%self.order for x,y in zip(d,f.z)]
        return d


def equations(m,a,texts,wires):
    """Eliminate readers via first occurrences over both resets."""
    sys=System(a,m.order)
    anchors={}
    for text,wire in zip(texts,wires):
        assert len(text)==len(wire)
        w=[0]*a
        for x,g in zip(text,wire):
            i,t=m.pos[g]
            if x in anchors:
                j,u,p=anchors[x]
                if i!=j:
                    return 'cycle',None,None
                if not sys.add([v-b for v,b in zip(w,p)],t-u,m.sizes[i]):
                    return 'linear',None,None
            else:
                anchors[x]=(i,t,w.copy())
            w[x]+=1
    return 'ok',sys,anchors


def complete(m,sys,anchors,safe):
    """Enumerate images of the reader and destination forms, not whole step tables."""
    a=sys.a
    cap=sum(m.sizes)-safe*len(m.c)
    if a>cap:
        return None
    forms={}
    for x,(i,t,p) in anchors.items():
        w=[-v for v in p]
        forms[x,False]=(i,t,w)
        if safe:
            e=w.copy()
            e[x]-=1
            forms[x,True]=(i,t,e)

    def solve(s,rest,R,F):
        if not rest:
            D=s.point()
            holes=set(F)
            for c in m.c:
                if safe and not holes.intersection(c):
                    holes.add(next(r for r in c if r not in R.values()))
            free=iter(r for r in range(len(m.b)) if r not in holes and r not in R.values())
            readers=[]
            for x in range(a):
                if x in R:
                    readers.append(R[x])
                else:
                    r=next(free)
                    readers.append(r)
                    if safe:
                        i,t=m.pos[m.b[r]]
                        gap=next(u for u,j in enumerate(m.c[i]) if j in holes)
                        D[x]=(t-gap)%m.sizes[i]
            return readers,D
        best=None
        for key in rest:
            x,dest=key
            i,t,w=forms[key]
            c=m.c[i]
            # Exact projections are progressions. Reject bank collisions before branching.
            vals=[v for v in s.image(w,t,len(c))
                  if c[v] not in R.values() and (dest or c[v] not in F)]
            if not vals:
                return None
            if best is None or len(vals)<len(best[1]):
                best=(key,vals)
                if len(vals)==1:
                    break
        (x,dest),vals=best
        i,t,w=forms[x,dest]
        c=m.c[i]
        for v in vals:
            r=c[v]
            new=s.copy()
            assert new.add(w,v-t,len(c))
            if dest:
                rr,ff=R,F|{r}
            else:
                rr,ff={**R,x:r},F
            if safe and (sum(max(1,len(ff.intersection(l))) for l in m.c)>len(m.b)-a
                         or all(z in rr.values() for z in c)):
                continue
            key=solve(new,[k for k in rest if k!=(x,dest)],rr,ff)
            if key is not None:
                return key
        return None
    return solve(sys,list(forms),{},set())


def decide(m,a,texts,wires):
    status,s,anc=equations(m,a,texts,wires)
    if status!='ok':
        return status
    for safe in (False,True):
        key=complete(m,s,anc,safe)
        if key is None:
            return 'safety' if safe else 'distinct'
        assert all(physical(m,t,key,safe)==w for t,w in zip(texts,wires))
    return 'safe'


def lib():
    f=C.CDLL(str(TMP/'filter.dylib'))
    p,i=C.c_char_p,C.c_int
    ints=C.POINTER(i)
    f.gaps.argtypes=[p,i,C.c_void_p]
    f.gaps.restype=None
    f.local.argtypes=[i,i,i,p,p,p,p,p,ints,i,i,ints,i]
    f.local.restype=None
    f.joint.argtypes=[i,i,p,p,p,p,i,i,i]
    f.joint.restype=i
    return f


dll=lib()


@functools.lru_cache(maxsize=4)
def gaps(book):
    out=C.create_string_buffer(len(book))
    dll.gaps(book,len(book),out)
    return out.raw


def local(route,m,a,wire,book,starts,length,target=-1):
    assert length<=len(wire) and (not starts or (min(starts)>=0 and max(starts)+length<=len(book)))
    arr=C.c_int*len(starts)
    res=arr()
    dll.local(route,a,len(m.b),m.b,m.s,wire,book,gaps(book),arr(*starts),len(starts),length,res,target)
    return res[:]


def joint(m,a,texts,wires,target=-1):
    assert len(texts)==len(wires)==2 and list(map(len,texts))==list(map(len,wires))
    return dll.joint(a,len(m.b),m.b,m.s,b''.join(wires),b''.join(texts),sum(map(len,texts)),len(texts[0]),target)


def joins(m,a,book,wires,lists,n=64,limit=2_000_000):
    budget=Budget(joins=limit)
    counts=dict(cycle=0,linear=0,distinct=0,safety=0,safe=0)
    for i,j in itertools.product(*lists):
        budget.join()
        texts=book[i:i+n],book[j:j+n]
        status=decide(m,a,texts,wires)
        code=joint(m,a,texts,wires)
        assert bool(code)==(status in ('cycle','linear'))
        counts[status]+=1
    assert sum(counts.values())==budget.joins
    return counts
