"""Fresh reverse-word sampler and exact all-different importance law for continuous bases."""
from bisect import bisect_right
from fractions import Fraction
from itertools import accumulate
import json
import math
from time import perf_counter
import sys
import numpy as np
from shared import B, F, OUT, gen, rng
from practice import Source
from joint import EP, EQ, EC
from interiors import PAIRS, EDITED
from natural import source as continuous


class Filtered:
    def __init__(self,window):
        self.items=[]
        weights=[]
        candidates = {c-17+j for c,w in window.edits for j in range(w)}
        for left,cols in window.windows:
            if any(left[i]==window.space[0] for i in candidates):
                continue
            mass=Fraction(1)
            parts=[]
            off=0
            for word,(options,cdf) in zip(left[:-1].split(window.space),cols):
                good = [i for i,w in enumerate(options) if all((t!=u)==(off+j in candidates)
                                                              for j,(t,u) in enumerate(zip(word,w)))]
                if not good:
                    break
                cumulative = list(accumulate(cdf[i]-(cdf[i-1] if i else 0) for i in good))
                mass *= Fraction(cumulative[-1],cdf[-1])
                parts.append(([options[i]+window.space for i in good],cumulative))
                off+=len(word)+1
            else:
                self.items.append((left,parts))
                weights.append(mass)
        self.mass=sum(weights)/len(window.windows)
        den=math.lcm(*(w.denominator for w in weights))
        self.cdf=list(accumulate(int(w*den) for w in weights))
        assert Fraction(self.cdf[-1],den*len(window.windows))==self.mass

    def draw(self,g,trace=None):
        left,items=self.items[bisect_right(self.cdf,g.randrange(self.cdf[-1]))]
        right=b''.join(a[bisect_right(b,g.randrange(b[-1]))] for a,b in items)
        return left,right


class Backward:
    def __init__(self,path,strict):
        self.lex=lex=path.lex
        self.end=path.end+1
        self.incoming={}
        self.cum={}
        self.pre={17:1}
        changes={c+j for c,w in path.edits for j in range(w)}
        diff=changes if strict else {i for c,w in path.edits for i in (c,c+w-1)}
        for j in range(19,self.end+1):
            if j-1 in changes:
                continue
            ways=[]
            weights=[]
            for n in sorted(lex.lengths):
                i=j-n-1
                if i not in self.pre:
                    continue
                same=tuple(t-i for t in range(i,j-1) if t not in changes)
                different=tuple(t-i for t in range(i,j-1) if t in diff)
                row=lex.table(n,same,different)
                if row is not None:
                    ways.append((i,row))
                    weights.append(row.mass*self.pre[i])
            if ways:
                self.incoming[j]=ways
                self.cum[j]=list(accumulate(weights))
                self.pre[j]=sum(weights)
        self.mass=self.pre[self.end]

    def draw(self,g,trace=None):
        # One ticket for the entire path. Remainder selects the predecessor path.
        j=self.end
        ticket=g.randrange(self.mass)
        a,b=[],[]
        while j>17:
            k=bisect_right(self.cum[j],ticket)
            i,row=self.incoming[j][k]
            if k:
                ticket-=self.cum[j][k-1]
            slot,ticket=divmod(ticket,self.pre[i])
            pos=bisect_right(row.cum,slot)
            a.append(self.lex.words[row.a[pos]])
            b.append(self.lex.words[row.b[pos]])
            j=i
        assert ticket==0
        return b''.join(reversed(a)),b''.join(reversed(b))


def build(lang,arm):
    if arm=='natural':
        s,_=continuous(lang)
        s.windows=list(map(Filtered,s.windows))
        check=json.loads((OUT/('choice_'+lang+'.json')).read_text())['results']['capable']
        assert check==[len(p.items) for p in s.windows]
        mass=math.prod(p.mass for p in s.windows)
        return s,float(mass),[float(p.mass) for p in s.windows]
    s=Source(lang,'inside')
    s.windows=[Backward(p,arm=='strict') for p in s.windows]
    z=math.prod(p.mass for p in s.windows)
    weights=json.loads((OUT/f'interior_{lang}.json').read_text())['laws']['inside']['weights']
    assert z==(weights[0] if arm=='strict' else sum(weights))
    return s,z/sum(weights),[]


def evaluate(x,n,bg,tg,audit):
    # Min propagation over both directions, using vertex counts rather than successful merges.
    u=np.arange(len(x))[:,None]
    a=x[:,EP,EC]
    b=x[:,EQ,EC]
    verts=np.arange(n,dtype=np.int16)
    group=np.tile(verts,(len(x),1))
    for _ in range(n):
        low=np.minimum(group[u,a],group[u,b])
        old=group.copy()
        np.minimum.at(group,(u,a),low)
        np.minimum.at(group,(u,b),low)
        if np.array_equal(old,group):
            break
    assert np.array_equal(group[u,a],group[u,b])
    w=np.exp2(-(verts!=group).sum(1).astype(float))
    bits=bg.integers(2,size=group.shape,dtype=np.int16)[u,group]
    h=B.C['hist'](x,'Hb4',1,bits,n)
    y=F['injections'](tg,x,h)
    assert (y[:,B.CP,B.CC]==y[:,B.CQ,B.CC]).all()
    diff=(a!=b).all(1)
    assert np.array_equal((y[:,EP,EC]!=y[:,EQ,EC]).all(1),diff)
    # Direct per-panel slot scans. For equal ranks z, the output lies at z or z+1.
    hit=np.ones(len(x),bool)
    for j,(p,q,l,end) in enumerate(PAIRS):
        loc1=loc2=np.zeros(len(y),np.int16)
        for t in range(1,end+1):
            loc1=y[:,p,t]+(loc1<=y[:,p,t])
            loc2=y[:,q,t]+(loc2<=y[:,q,t])
            if t>=l:
                hit &= (loc1!=loc2)==(t in EDITED[j])
    r=B.count(y)[:,1]<=1
    inp=x*32+h
    forced=B.count(inp)[:,1]<=1
    assert (forced|~r).all()
    if audit:
        B.audit_ranks(x[:100],h[:100],bits[:100],y[:100],4)
        B.roundtrip(y[:100],5)
        for i,pack in enumerate(B.physical('D.SD',y[:100])):
            assert bool(hit[i])==all((pack[p][c]!=pack[q][c])==(c in EDITED[j])
                                  for j,(p,q,l,end) in enumerate(PAIRS) for c in range(l,end+1))
    v=np.stack((np.ones(len(r),bool),diff,forced&diff,r&diff,hit&diff,hit&diff&r))
    return np.stack((v@w,v@(w*w),v.sum(1)),1)


def run(lang,n,pilot):
    times={}
    for arm in (('natural','inside','strict') if lang=='EN' else ('natural',)):
        t=perf_counter()
        s,mass,individual=build(lang,arm)
        start=perf_counter()
        labels=('rare','pilot' if pilot else 'study',arm,lang)
        g=rng(*labels,'text')
        bg,tg=gen(*labels,'bits'),gen(*labels,'ranks')
        draws=n if arm=='natural' or pilot else n//2
        batches=2 if pilot else 20
        assert draws%(batches*500)==0
        totals=np.zeros((batches,6,3))
        for i in range(0,draws,500):
            x=s.draws(g,500)
            v=evaluate(x,len(s.alpha),bg,tg,i==0)
            if arm!='inside':
                assert v[1,2]==500
            totals[i*batches//draws]+=v
            if (i+500)%500000==0:
                print(lang,arm,i+500,round(perf_counter()-start,1),flush=True)
        times[arm]=perf_counter()-start
        print(lang,arm,'done',draws,round(times[arm],3),flush=True)
        if not pilot:
            counts=totals.sum(0)
            v=totals[:,:,0]*mass*batches/draws
            B.dump('rare_'+arm+'_'+lang,dict(n=draws,draw_seconds=times[arm],seconds=perf_counter()-t,
                events=['H','H_D','H_D_F','H_D_R','H_D_G','H_D_G_R'],mass=mass,sides=individual,retries=s.stats,
                mean=v.mean(0),se=v.std(0,ddof=1)/np.sqrt(batches),observed=counts[:,2],
                eff=counts[:,0]**2/np.maximum(counts[:,1],1e-100),batches=v))
    if pilot:
        B.dump('pilot_rare_'+lang,dict(n=n,timing=times))


if __name__=='__main__':
    pilot=sys.argv[2]=='pilot'
    run(sys.argv[1],10000 if pilot else int(sys.argv[2]),pilot)
