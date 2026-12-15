"""Direct fixed-base check on practice texts. Only supported bases enter the proposal."""
from time import perf_counter
import sys
import json
import numpy as np
from natural import source
from shared import B, F, rng, gen, OUT
from practice import grid
from interiors import PAIRS, EDITED
from joint import EP, EQ, EC


class Filter:
    def __init__(self,window):
        self.items=[]
        self.chosen=None
        change={c-17+j for c,k in window.edits for j in range(k)}
        for left,cols in window.windows:
            if any(left[i]==window.space[0] for i in change):
                continue
            p=0
            pieces=[]
            for word,(options,weights) in zip(left[:-1].split(window.space),cols):
                if any(p+i in change for i in range(len(word))):
                    keep=[]
                    for idx,other in enumerate(options):
                        if all((x!=y)==(p+i in change) for i,(x,y) in enumerate(zip(word,other))):
                            pairs=tuple((1<<x)|(1<<y) for x,y in zip(word,other) if x!=y)
                            k=weights[idx]-(weights[idx-1] if idx else 0)
                            keep.append((pairs,k,other))
                    if not keep:
                        break
                    pieces.append((p,tuple(keep)))
                p+=len(word)+1
            else:
                self.items.append((left,pieces))
        self.base=len(window.windows)

    def set(self,candidate,key,g):
        left,parts=candidate
        right=bytearray(left)
        for start,row in parts:
            pool=[]
            total=0
            for edges,n,w in row:
                if all((key&v).bit_count()!=1 for v in edges):
                    total+=n
                    pool.append((total,w))
            r=g.randrange(total)
            word=next(w for cut,w in pool if cut>r)
            right[start:start+len(word)]=word
        self.chosen=left,bytes(right)

    def draw(self,g,trace=None):
        return self.chosen


def possible(key,conditions):
    for row in conditions:
        for edges,n,w in row:
            for v in edges:
                if (key&v).bit_count()==1:
                    break
            else:
                break
        else:
            return False
    return True


def physical(rows,bits,tg):
    x=grid(rows,bits.shape[1]-1)
    h=B.C['hist'](x,'Hb4',1,bits,bits.shape[1])
    y=F['injections'](tg,x,h)
    m,r,k=B.count(y).T
    assert (m==0).all() and (y[:,EP,EC]!=y[:,EQ,EC]).all()
    good=[]
    for a in y:
        match=True
        for j,(p,q,l,end) in enumerate(PAIRS):
            u,v=[B.W.enc_sd(B.D,a[i,1:end+1].tolist(),1,[B.E[i][0]]) for i in (p,q)]
            if any((u[c]!=v[c])!=(c in EDITED[j]) for c in range(l,end+1)):
                match=False
                break
        good.append(match)
    return np.array([len(rows),(r<=1).sum(),sum(good),((r<=1)&good).sum()])


def run(lang,n,pilot):
    t=perf_counter()
    s,_=source(lang)
    a,b=s.windows=list(map(Filter,s.windows))
    exact=json.loads((OUT/('choice_'+lang+'.json')).read_text())['results']
    assert [len(a.items),len(b.items)]==exact['capable']
    factor=len(a.items)*len(b.items)/(a.base*b.base)
    label=('direct','pilot' if pilot else 'study',lang)
    g,cg,source_rng=(rng(*label,role) for role in ('offset','word','splice'))
    tg=gen(*label,'tables')
    size=len(s.alpha)
    check=[ [tuple(sorted((opts for p,opts in parts),key=len)) for left,parts in win.items] for win in (a,b)]
    batches=2 if pilot else 20
    counts=np.zeros((batches,4),int)
    start=perf_counter()
    for i in range(batches):
        keys=[]
        rows=[]
        for _ in range((i+1)*n//batches-i*n//batches):
            j=g.randrange(len(a.items))
            k=g.randrange(len(b.items))
            key=g.getrandbits(size)
            if not possible(key,check[1][k]) or not possible(key,check[0][j]):
                continue
            a.set(a.items[j],key,cg)
            b.set(b.items[k],key,cg)
            keys.append(key)
            rows.append(s.packet(source_rng))
        for lo in range(0,len(keys),500):
            v=np.array(keys[lo:lo+500])
            bits=((v[:,None]>>np.arange(size))&1).astype(np.int16)
            counts[i]+=physical(rows[lo:lo+500],bits,tg)
    elapsed=perf_counter()-start
    print(lang,n,round(elapsed,3),flush=True)
    data=dict(n=n,draw_seconds=elapsed,seconds=perf_counter()-t,factor=factor)
    if not pilot:
        prev=json.loads((OUT/('aware_'+lang+'.json')).read_text())['results']['fixed_base']['protected']
        c=counts.sum(0)
        estimate=np.r_[factor*c[0]/n,c[1:]/c[0]]
        se=np.r_[factor*counts[:,0].std(ddof=1)*np.sqrt(batches)/n,
                 (counts[:,1:]-counts[:,[0]]*estimate[None,1:]).std(0,ddof=1)*np.sqrt(batches)/c[0]]
        target=np.r_[exact['average'],prev['mean'][2:5]]
        check=(estimate-target)/np.hypot(se,np.r_[0.,prev['se'][2:5]])
        print(lang,c,estimate,check,flush=True)
        data.update(estimates=estimate,se=se,counts=counts,reference=target,check=check,retries=s.stats)
    B.dump(('pilot_direct_' if pilot else 'direct_')+lang,data)


if __name__=='__main__':
    pilot=sys.argv[2]=='pilot'
    run(sys.argv[1],10000 if pilot else int(sys.argv[2]),pilot)
