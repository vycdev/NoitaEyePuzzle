"""Integrate pair probabilities over offsets by passing single-letter marginals
and joints with future fork letters. No access to new synthetic menus."""
from design import *
from plants import lengths,w
from prior import spec,runes
from math import log,sqrt
from decimal import Decimal

L=27
def block_info(j):
    _,d,sibs=spec[j]
    return [25*j+i for i in range(d,25)],sorted({rep(25*p+d) for p in sibs})

blocks,parents=zip(*(block_info(j) for j in range(9)))
fork_cells=set(sum(parents,[]))
assert all(len(p)<=2 and (len(p)!=2 or p[1]==blocks[j-1][0]) for j,p in enumerate(parents))
assert sum(blocks,[])==nodes

def hist(x,y,weights=None):
    return np.bincount(x*L+y,weights,minlength=L*L).reshape(L,L)

def transition(freq,second=False):
    # First letter conditional on one or two forbidden names.
    m=np.broadcast_to(freq,(L,L,L) if second else (L,L)).copy()
    i=np.arange(L)
    if second:
        m[i,:,i]=0
        m[:,i,i]=0
    else:m[i,i]=0
    return m/m.sum(-1,keepdims=True)

def compute(text,questions=(),precise=False):
    def asprob(v):
        return np.array(v.tolist(),dtype=object)*Decimal(1) if precise else v
    def weighted(x,y):
        if not precise:return hist(x,y,weights)
        # Reconstruct joint from the integer counts in each initial.
        keys,n=np.unique((x*L+y)*L+c,return_counts=True)
        ans=np.zeros((L,L),object)
        for tag,num in zip(keys.tolist(),n.tolist()):
            cell,letter=divmod(tag,L)
            ans.flat[cell]+=unit[letter]*num
        return ans
    def event(mask):
        if not precise:return weights[mask].sum()
        return np.bincount(c[mask],minlength=L).astype(object)@unit
    binary=bool(len(questions))
    # One value vector per feature. In binary mode 1 denotes error.
    cols={}
    starts={}
    mu={}
    links={} # links[z,f] = joint of observed feature z and parent letter f
    prob={}
    min_accept=1.
    letters=np.array([w.LETTERS.index(c) for c in text])
    for j,block in enumerate(blocks):
        width,d,_=spec[j]
        size=len(text)-width+1
        data={u:letters[u%25:u%25+size] for u in block}
        c=data[block[0]]
        counts=np.bincount(c,minlength=L)
        freq=asprob(counts)/size
        par=parents[j]
        old=list(cols)
        if not binary:
            new=data
        else:
            new={u:data[u] for u in block if u in fork_cells}
            for k in questions:
                x,y=pairs[k]
                if x in data:
                    assert y in data
                    new[(-1,int(k))]=(data[x]==data[y]).astype(int)
        # Distributions of each feature conditional on this first letter.
        emission={z:asprob(hist(c,val)[:,:2 if isinstance(z,tuple) else L])/np.maximum(counts,1)[:,None] for z,val in new.items()}
        joint={}
        if not par:
            first=freq
        else:
            min_accept=min(min_accept,1-sum(sorted(freq)[-len(par):]))
            f=par[0]
            prev=mu[f]
            if len(par)==1:
                tr=transition(freq)
                for z in old:joint[z]=links[z,f]@tr
            else:
                h=par[1]
                prior=links[h,f].T # P(parent, first sibling)
                tr2=transition(freq,True)
                # For any feature on an older block, sum out the sibling.
                tr=(transition(starts[j-1])[:,:,None]*tr2).sum(1)
                # For features on the sibling, sum out the parent.
                sib=(prior[:,:,None]*tr2).sum(0)
                for z in old:
                    joint[z]=cols[z][1].T@sib if cols[z][0]==j-1 else links[z,f]@tr
            first=prev@tr
            for z in par:assert np.trace(joint[z])==0
        assert abs(first.sum()-1)<1e-11
        unit=first/np.maximum(counts,1)
        weights=unit[c]
        assert abs(weights.sum()-1)<1e-11
        starts[j]=freq
        for z,val in new.items():
            mu[z]=first@emission[z]
            cols[z]=(j,emission[z])
            for f in fork_cells:
                if f in data:links[z,f]=weighted(val,data[f])[:2 if isinstance(z,tuple) else L]
            for x in old:
                if x in fork_cells:links[z,x]=emission[z].T@joint[x].T
                if z in fork_cells:links[x,z]=joint[x]@emission[z]
                if not binary:
                    prob[x,z]=np.sum(joint[x]*emission[z].T)
                elif isinstance(x,tuple) and isinstance(z,tuple):
                    prob[x[1],z[1]]=joint[x][1]@emission[z][:,1]
        for x,z in combinations(new,2):
            if not binary:prob[x,z]=event(new[x]==new[z])
            elif isinstance(x,tuple) and isinstance(z,tuple):
                prob[x[1],z[1]]=event((new[x]+new[z])==2)
    assert min_accept>.1
    if not binary:
        assert all(prob[p]==0 for p in forks)
        return np.array([prob[p] for p in pairs]),min_accept
    out=np.diag([mu[(-1,int(k))][1] for k in questions])
    lut={k:i for i,k in enumerate(questions)}
    for (x,z),p in prob.items():out[lut[x],lut[z]]=out[lut[z],lut[x]]=p
    assert len(prob)==len(questions)*(len(questions)-1)//2
    return out

def run():
    start=perf_counter()
    texts=[r[1] for r in runes[24:]]
    p,acc=zip(*(compute(text) for text in texts))
    means=np.mean(p,axis=0)
    assert np.max(means)<.5
    eligible=np.flatnonzero(means<=.05+1e-7)
    outside=[int(k) for k in eligible if a[k]//25!=b[k]//25]
    results=dict(min_accept=float(min(acc)),maximum=float(means.max()),
        minimum=float(means.min()),eligible=eligible.tolist(),outside=outside)
    if not outside:
        inter=np.mean([compute(text,eligible) for text in texts],axis=0)
        assert np.allclose(inter.diagonal(),means[eligible],rtol=0,atol=1e-12)
        np.fill_diagonal(inter,0)
        charges=means[eligible]-.5*np.sort(inter)[:,-8:].sum(1)
        ix=np.argsort(charges)[:9]
        results.update(bonferroni=float(charges[ix].sum()),lowest=eligible[ix].tolist(),
            next_single=float(means[means>.05+1e-7].min()))
        np.save(TMP/'joints.npy',inter)
    np.save(TMP/'law.npy',means)
    if (OUT/'prior.json').exists():
        sim=t.load(OUT/'prior.json')
        error=np.abs(np.array(sim['counts'])/sim['N']-means)
        results.update(max_error=float(error.max()),hoeffding=sqrt(log(2*len(pairs)/.01)/(2*sim['N'])))
    results['seconds']=perf_counter()-start
    t.save(OUT/'law.json',results)
    print({k:v if not isinstance(v,list) else v[:12] for k,v in results.items()},len(eligible))
if __name__=='__main__':run()
