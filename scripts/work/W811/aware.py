"""Counter-control. Choose among verified bit-compatible practice word replacements."""
from collections import defaultdict
from time import perf_counter
import sys
import json
import numpy as np
from shared import B, F, rng, gen, OUT
from choice import make, exact
from joint import conditional_bits, visible, EP, EQ, EC
from interiors import PAIRS, EDITED

N=1_000_000
BATCH=50_000
EVENTS=['H','H_R','H_G','H_G_R','H_G_R_K']


def choose(s,groups,locations):
    """Use a uniform random index among the eligible offsets in each bit assignment."""
    lab = ('aware',s.lang)
    bits=gen(*lab,'partitions').integers(2,size=(N,len(s.alpha)),dtype=np.int16)
    picks=np.full((2,N),-1,np.int32)
    counts=np.zeros((2,N),np.int32)
    g=gen(*lab,'offsets')
    code=None
    def select(order,k,hi,ok,arrays):
        nonlocal code
        if code is None:
            code=(bits[:,order[1:]]^bits[:,order[0],None])@(1<<np.arange(len(order)-1))
        take=np.where((code>>k)==hi)[0]
        lo=code[take]&((1<<k)-1)
        def select_bits(v):
            a=np.frombuffer(v.to_bytes(1<<(k-3),'little'),dtype=np.uint8)
            return (a[lo>>3]>>(lo&7))&1
        for j,vec in enumerate(arrays):
            n=sum(select_bits(v).astype(np.int32)<<r for r,v in enumerate(vec))
            counts[j,take]=n
            skip=g.integers(np.maximum(n,1))
            for plan,offsets in locations[j].items():
                accept=ok[plan[0]]
                for cl in plan[1:]:
                    accept &= ok[cl]
                use=select_bits(accept).astype(bool)
                hit=use&(skip>=0)&(skip<len(offsets))
                if hit.any():
                    picks[j,take[hit]]=np.asarray(offsets)[skip[hit]]
                skip[use]-=len(offsets)
            assert np.array_equal((skip<0),n>0)
    base=[len(p.windows) for p in s.windows]
    info=exact(groups,base,rng(*lab,'direct'),s,hook=select)
    previous=json.loads((OUT/('choice_'+s.lang+'.json')).read_text())['results']
    for k in ('n','possible','counts','both','products','bases','plans','capable'):
        assert info[k]==previous[k]
    assert np.array_equal(picks>=0,counts>0)
    valid=np.flatnonzero((picks>=0).all(0))
    acceptance=counts.prod(axis=0)/np.prod(base)
    totals=np.stack(((acceptance>0).reshape(-1,BATCH).mean(1),acceptance.reshape(-1,BATCH).mean(1)))
    checks=(totals.mean(1)-[info['joint'],info['average']])/(totals.std(1,ddof=1)/np.sqrt(len(totals.T)))
    assert np.max(np.abs(checks))<5
    return bits[valid],picks[:,valid],valid//BATCH,acceptance[valid],dict(counts=totals,checks=checks,
             support=totals.mean(1),se=totals.std(1,ddof=1)/np.sqrt(len(totals.T)))


def fill(s,panel,offsets,bits):
    """Group identical word requirements before drawing frequency-weighted legal variants."""
    g=gen('aware',s.lang,panel.end,'variants')
    left=np.empty((len(bits),panel.end-16),np.uint8)
    right=np.empty_like(left)
    changed={t-17 for c,k in panel.edits for t in range(c,c+k)}
    items=defaultdict(list)
    specification={}
    order=np.argsort(offsets,kind='stable')
    data,start,ct=np.unique(offsets[order],return_index=True,return_counts=True)
    for index,i,n in zip(data,start,ct):
        a=order[i:i+n]
        row,parts=panel.windows[index]
        left[a]=np.frombuffer(row,np.uint8)
        right[a]=left[a]
        p=0
        for word,(options,cdf) in zip(row[:-1].split(s.space),parts):
            edit=tuple(j for j in range(len(word)) if p+j in changed)
            if edit:
                key=(word,edit)
                if key not in specification:
                    seq=np.array([list(w) for w in options],np.int16)
                    legal=(seq[:,edit]!=np.array(list(word))[list(edit)]).all(1)
                    specification[key]=seq[legal],np.diff(cdf,prepend=0)[legal]
                items[key].append((a,p))
            p+=len(word)+1
    for (word,edit),blocks in items.items():
        seq,freq=specification[word,edit]
        code=1<<np.arange(len(edit))
        vals=np.concatenate([a for a,p in blocks])
        pos=np.repeat([p for a,p in blocks],[len(a) for a,p in blocks])
        w=np.array(list(word))
        for lo in range(0,len(vals),1000):
            ix=vals[lo:lo+1000]
            key=bits[ix][:,w[list(edit)]]@code
            masks=np.zeros((len(ix),len(seq)),np.int16)
            for j,col in enumerate(edit):
                masks |= bits[ix[:,None],seq[:,col]]<<j
            accum=((masks==key[:,None])*freq).cumsum(axis=1)
            assert (accum[:,-1]>0).all()
            r=g.integers(accum[:,-1])
            pick=(accum<=r[:,None]).sum(1)
            if lo==0:
                u=ix[0]
                weights=[int(v) if all(bits[u,z[j]]==bits[u,w[j]] for j in edit) else 0
                         for z,v in zip(seq,freq)]
                assert np.array_equal(np.cumsum(weights),accum[0])
            right[ix[:,None],pos[lo:lo+len(ix),None]+np.arange(len(word))]=seq[pick]
    assert np.array_equal((left!=right).all(0),[i in changed for i in range(left.shape[1])])
    for j in range(left.shape[1]):
        if j not in changed:
            assert (left[:,j]==right[:,j]).all()
        else:
            assert (bits[np.arange(len(bits)),left[:,j]]==bits[np.arange(len(bits)),right[:,j]]).all()
    return iter(zip(left,right))


class Prepared:
    def __init__(self,rows):
        self.rows=rows
    def draw(self,g,trace=None):
        a,b=next(self.rows)
        return a.tobytes(),b.tobytes()


def measure(x,b,g,audit):
    h=F['histories'](x,b,4)
    y=B.ranks(g,x,h)
    m,r,k=B.count(y).T
    assert (m==0).all() and (y[:,EP,EC]!=y[:,EQ,EC]).all()
    good=visible(y)
    if audit:
        B.audit_ranks(x[:100],h[:100],b[:100],y[:100],4)
        B.roundtrip(y[:100],3)
        for i,pack in enumerate(B.physical('D.SD',y[:100])):
            assert good[i]==all((pack[p][c]!=pack[q][c])==(c in EDITED[j])
                   for j,(p,q,l,end) in enumerate(PAIRS) for c in range(l,end+1))
    return np.stack((m==0,r<=1,good,good&(r<=1),good&(r<=1)&(k<=56)),axis=1)


def report(v):
    u=v.sum(0)
    p=u[:,0]/u[0,0]
    se=(v[:,:,0]-v[:,[0],0]*p).std(0,ddof=1)*np.sqrt(len(v))/u[0,0]
    ratios=p[4:]/p[3]
    ratio_se=(v[:,4:,0]-v[:,[3],0]*ratios).std(0,ddof=1)*np.sqrt(len(v))/u[3,0]
    return dict(mean=p,se=se,eff=u[:,0]**2/np.maximum(u[:,1],1e-100),
                given_G_and_H=ratios,given_se=ratio_se,batches=v[:,:,0])


def run(lang):
    t=perf_counter()
    maps=[]
    s,groups=make(lang,maps)
    b,picks,bins,weights,support=choose(s,groups,maps)
    print(lang,'chosen',len(b),round(perf_counter()-t,2),flush=True)
    s.windows=[Prepared(fill(s,p,k,b)) for p,k in zip(s.windows,picks)]
    print(lang,'filled',round(perf_counter()-t,2),flush=True)
    g=rng('aware',lang,'rest')
    bg=gen('aware',lang,'reassign')
    tg=[gen('aware',lang,i,'tables') for i in (0,1)]
    data=np.zeros((2,2,N//BATCH,6,2))
    for lo in range(0,len(b),500):
        sl=slice(lo,lo+500)
        u=b[sl]
        x=s.draws(g,len(u))
        v,w=conditional_bits(bg,x,len(s.alpha),4,lo==0)
        for j,(bits,mass) in enumerate(((u,np.ones(len(x))),(v,w))):
            a=measure(x,bits,tg[j],lo==0)*mass[:,None]
            a=np.column_stack((np.ones(len(x)),a))
            for i,vals in enumerate((a,a*weights[sl,None])):
                np.add.at(data[i,j,:,:,0],bins[sl],vals)
                np.add.at(data[i,j,:,:,1],bins[sl],vals**2)
    result={name:{kind:report(data[i,j]) for j,kind in enumerate(('protected','fresh'))}
            for i,name in enumerate(('free_base','fixed_base'))}
    print(lang,'done',round(perf_counter()-t,2),result['free_base']['protected']['mean'],flush=True)
    B.dump('aware_'+lang,dict(n=N,valid=len(b),support=support,events=['base']+EVENTS,
                            retries=s.stats,results=result,seconds=perf_counter()-t))


if __name__=='__main__':
    run(sys.argv[1])
