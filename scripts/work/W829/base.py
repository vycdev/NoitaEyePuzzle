"""Shared W829 setup and physical replay. Use python3 -B."""
import itertools
import json
import math
import os
import random
import subprocess
import sys
import time
import types
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
GEN=ROOT/'generated/work_W829'
OUT=ROOT/'results/work/W829'
# W721 imports numpy for linear algebra unused here. Only its pure Python
# file readers, shuffles and deletion reader are called by W795.
os.environ['W721_ROOT']=str(ROOT)
path=HERE.parent/'W721/w721lib.py'
lib=types.ModuleType('w721lib')
lib.__file__=str(path)
exec(compile(path.read_text().replace('import numpy as np',''),str(path),'exec'),lib.__dict__)
sys.modules['w721lib']=lib
sys.path.insert(0,str(HERE.parent/'W795'))
import model as M
from model import books, fixed, form, W, L
import practice as prior
assert prior.__file__==str(HERE.parent/'W795/practice.py')
assert all(W.dpath(name)==ROOT/rel for name,rel in W.REPO_PATHS.items())

def save(name, value):
    data=json.dumps(value,separators=(',',':'),ensure_ascii=False)+'\n'
    assert len(data.encode())<2**20
    (OUT/(name+'.json')).write_text(data)

def rng(tag):
    return random.Random('829/'+tag)

def packets():
    ws,D=M.inputs()
    yield 'eye',ws,D
    r=rng('labels')
    for i in range(8):
        p=list(range(83));r.shuffle(p)
        yield 'l'+str(i),[[w[0]]+[p[x] for x in w[1:]] for w in ws],D
    r=rng('heads')
    for i in range(8):
        p=list(range(74));r.shuffle(p)
        yield 'd'+str(i),ws,{k:tuple(B[j] for j in p)+B[74:] for k,B in D.items()}

def patterns():
    reps={}
    for label,book in books().items():
        reps.setdefault(form(book),[]).append(label)
    return {labels[0]:labels for labels in reps.values()}

def traces(ws,B):
    a,full=M.ranks(ws,B,1)
    b,second=M.ranks(ws,B,3)
    assert b is not None
    if a is not None:
        assert len(a)==len(b)+2
        assert [(g,y,t-2) for g,y,t in a if t>=2]==b
        for t in (0,1):
            assert len([e for e in a if e[2]==t])==1
    # Second route in message order, including all duplicates.
    return a,b,[x for seq in second for x in seq]

def stream(i,kind):
    a,s=fixed(i)
    if kind=='s':return s
    if kind=='s-1':return [x-1 for x in s]
    assert kind in W.KEYWORDS
    return [x+ord(kind[t%len(kind)]) for t,x in enumerate(s)]

def verify(B,f,book,a,N,w):
    # W795 literal.verify adapted to remainders, with direct circular distances
    # versus physically rotating the list, counting copies and emitting cards.
    g=B[0] if f==1 else w[2]
    rebuilt=w[:f];result=[]
    fail=None
    for t,x in enumerate(w[f:]):
        if g==x:
            assert t==0
            fail=[t,g,x,-1,-1,-1,-1]
            break
        y=B.index(x)-int(B.index(g)<B.index(x))
        b=(a[g]+y)%82
        c=book[b]
        pool=[j for j,z in enumerate(book) if z==c]
        o=sum(0<(b-j)%82<=y for j in pool)
        q=N[t]%len(pool)
        d=list(B);d.remove(g)
        rotated=book[a[g]:]+book[:a[g]]
        r=d.index(x);l=rotated[r]
        choices=[j for j,bch in enumerate(rotated) if bch==l]
        pick=divmod(N[t],len(choices))[1]
        assert (r,l,choices.index(r),len(choices),pick)==(y,c,o,len(pool),q)
        if q!=o:
            assert d[choices[pick]]!=x
            fail=[t,g,x,y,len(pool),o,q]
            break
        rebuilt.append(d[choices[pick]])
        result.append(c);g=x
    assert rebuilt==w[:f+len(result)]
    if fail is None:assert rebuilt==w
    return fail,''.join(result)

def replay(ev,turn,book,provided=None):
    """Combine the constraints by enumerating the next increment of the period.
    Then replay the exact rank list with this single nonnegative clock integer."""
    n=len(book)
    assert all(0<=a<n for a in turn)
    period=defaultdict(lambda:1)
    N=defaultdict(int)
    steps=[]
    for g,y,t in ev:
        a=turn[g]
        positions=[h for h in range(n) if book[(a+h)%n]==book[(a+y)%n]]
        m=len(positions)
        if provided is None:
            v=N[t];p=period[t]
            while v<N[t]+p*m and positions[v%m]!=y:v+=p
            assert positions[v%m]==y
            N[t]=v;period[t]=math.lcm(m,p)
            assert 0<=v<period[t]
        else:
            N[t]=provided[t]
        steps.append((positions,t,y))
    assert all(seq[N[t]%len(seq)]==y for seq,t,y in steps)
    return N

class Route:
    fields='status nodes depth first_row first_partner_or_clock cpu'
    def __init__(self,name,relaxed=False):
        self.relaxed=relaxed
        self.name=name
        self.proc=subprocess.Popen([GEN/'solve',name]+(['parity'] if relaxed else []),stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
        self.cpu=0.
    def close(self):
        self.proc.stdin.close()
        assert self.proc.wait()==0
    def trial(self,ev,book,k=83,limit=1,turn=None,mode=0,also=None,masks=None):
        T=max(t for g,y,t in ev)+1
        lines=[f'{len(book)} {k} {T} {len(ev)} {int(turn is not None)} {mode} {limit}',
            ' '.join(map(str,form(book)))]
        lines.extend('%d %d %d'%tuple(e) for e in ev)
        assert self.relaxed==(masks is not None)
        if masks is not None:
            assert len(masks)==11
            lines.append(' '.join(map(str,masks)))
        if turn is not None:
            assert len(turn)==k
            lines.append(' '.join(map(str,turn)))
        self.proc.stdin.write('\n'.join(lines)+'\n')
        self.proc.stdin.flush()
        out=self.proc.stdout.readline().split()
        assert len(out)>=6,out
        row=[out[0]]+list(map(int,out[1:5]))+[float(out[5])]
        self.cpu+=row[-1]
        if out[0]=='yes':
            a=list(map(int,out[6:]))
            assert len(a)==k
            if turn is not None:assert all(x<0 or a[g]==x for g,x in enumerate(turn))
            def check(events):
                if masks is None:replay(events,a,book)
                else:parity_replay(events,a,book,masks)
            check(ev)
            if also is not None:check(also)
        else:
            assert len(out)==6 and out[0] in ('no','cap')
        return row

def sample(arm,lang,i,r,length=200):
    # Cycle W795 practice stop and frame conventions. Rotate the book chart
    # through all three types within each stop.
    idx=i%3
    f=(1,3)[i//3%2]
    B=W.decks()[L.NAMED[idx][0]]
    chart=W.CHARTS[(i%3+i//3)%3]
    label=W.LANGS[lang]+'/'+chart+'/'+str(r.randrange(9))
    kind=('s','s-1')[i//6%2] if arm=='literal' else W.KEYWORDS[i%8] if arm=='keyword' else 'free'
    a=fixed(idx)[0] if arm=='literal' else [r.randrange(82) for _ in B]
    N=stream(idx,kind) if arm!='free' else [r.getrandbits(96) for _ in range(length)]
    return idx,B,f,kind,label,a,N

@lru_cache(60)
def forward(book):
    out=[]
    for a in range(82):
        pools=defaultdict(list)
        for h,c in enumerate(book[a:]+book[:a]):pools[c].append(h)
        out.append(pools)
    return out

@lru_cache(4)
def lists(B):
    return [[x for x in B if x!=g] for g in range(83)]

def encode(B,f,book,a,N,letters):
    g=B[0] if f==1 else 5
    xs=[];pool=forward(book);D=lists(B)
    for t,c in enumerate(letters):
        v=pool[a[g]][c]
        g=D[g][v[N[t]%len(v)]]
        xs.append(g)
    return xs

def parity_replay(ev,a,book,masks):
    choices={};phase={};steps=[]
    for g,y,t in ev:
        b=book[a[g]:]+book[:a[g]]
        seq=[j for j,c in enumerate(b) if c==b[y]]
        j=seq.index(y);m=len(seq)
        assert j==choices.setdefault((t,m),j)
        if masks[m]!=-1:
            bit=(masks[m]>>j)&1
            assert bit==phase.setdefault(t,bit)
        steps.append((seq,y,t,m))
    assert all(seq[choices[t,m]]==y for seq,y,t,m in steps)
    if masks[0]>0:
        replay([e for e,(_,_,_,m) in zip(ev,steps) if m!=masks[0]],a,book)
