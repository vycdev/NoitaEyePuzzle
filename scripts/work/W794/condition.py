"""Follow-up 5. Integrate over synthetic partitions and ranks, conditional on copy masks."""
import json
import sys
import time
from functools import lru_cache
import numpy as np
from base import OUT, dump, CP, CQ, CC, EDITS, A, DEPTH, gen, rng, count, roundtrip, audit_ranks
from fresh import samples,histories

MASKS = ['D.SD','D9.SD','D.U0','D.U1']
DETAIL = json.loads((OUT/'eyes.json').read_text())['details']
OBS = {s:np.array([c in sum(DETAIL[s]['wrong'][:2],[]) if p==0
                   else c in sum(DETAIL[s]['wrong'][2:],[]) for p,c in zip(CP,CC)]) for s in MASKS}
EP,EQ,EC = np.array([(p,q,c+i) for p,q,c,k in EDITS for i in range(k)]).T
ORDER = [0,1,6,8,2,3,4,5,7]
CASES = [(m,s) for m in DEPTH for s in MASKS if m!=2 or s!='D.U1']


@lru_cache(None)
def options(m,s):
    """For each pair group possible bit-difference vectors by their history mask."""
    result = []
    for p in (0,6):
        edits = EC[EP==p]
        copies = CC[CP==p]
        target = OBS[s][CP==p]
        delta = (np.arange(1<<len(edits))[:,None]>>np.arange(len(edits)))&1
        affected = ((copies-edits[:,None]>0)&(copies-edits[:,None]<=m))
        hx = delta@affected>0
        patterns,freq = np.unique(hx,axis=0,return_counts=True)
        binds,weights,maps = [],[],[]
        for h,f in zip(patterns,freq):
            if (target&~h).any():
                continue
            e = delta[(hx==h).all(1)]
            binds.append(np.where(e.min(0)==e.max(0),e[0],-1))
            # Mostly independent-pair approximation. A flatter component
            # covers rare same-clock sharing. This affects variance only.
            z = int((h&~target).sum())
            weights.append((f*82.**(-z),f*9.**(-z)))
            maps.append(h)
        if not binds:
            assert s=='D.U1' and m==2
            return None
        w = np.array(weights)
        pr = (w/w.sum(0))@np.array([.95,.05])
        assert (pr>0).all() and abs(pr.sum()-1)<1e-12
        result.append((np.array(binds),np.array(maps),pr))
    return result


def enforce(g,x,n,bind):
    """Vectorized XOR components. A new independent parity costs exactly 1/2."""
    u = np.arange(len(x))
    label = np.tile(np.arange(0,2*n,2,dtype=np.int16),(len(x),1))
    w = np.ones(len(x))
    for j,(p,q,c) in enumerate(zip(EP,EQ,EC)):
        v = bind[:,j]
        a = label[u,x[:,p,c]]
        b = label[u,x[:,q,c]]
        active = (v>=0)
        new = active&((a>>1)!=(b>>1))
        w[active&~new&((a^b)!=v)] = 0
        w[new] *= .5
        label ^= np.where(new[:,None]&((label>>1)==(b[:,None]>>1)),(a^b^v)[:,None],0).astype(np.int16)
    d = g.integers(2,size=label.shape,dtype=np.int16)
    bits = d[u[:,None],label>>1]^(label&1)
    return bits,w


def conditioned(g,x,h,target,q=82,sites=None):
    """Propose uniform injection entries. Force required equalities when fresh.
    Repeated entries, blocked equalities and inequalities are checked at the end.
    """
    if sites is None:
        sites = (CP,CQ,CC)
    p0,q0,c0 = sites
    n = len(x)
    w = np.ones(n)
    y = g.integers(q,size=x.shape,dtype=np.int16)
    fresh = np.ones_like(y,bool)
    for i,j in enumerate(ORDER[1:],1):
        prev = ORDER[:i]
        same = (h[:,prev]==h[:,j:j+1])
        dup = same & (x[:,prev]==x[:,j:j+1])
        fresh[:,j] = ~dup.any(1)
        for k,r in enumerate(prev):
            np.copyto(y[:,j],y[:,r],where=dup[:,k])
        bad = ((y[:,prev]==y[:,j:j+1]) & same & ~dup).any(1)
        u,c = np.where(bad)
        while len(u):
            y[u,j,c] = g.integers(q,size=len(u),dtype=np.int16)
            bad = ((y[u[:,None],prev,c[:,None]]==y[u,j,c,None]) &
                   same[u,:,c] & ~dup[u,:,c]).any(1)
            u,c = u[bad],c[bad]
        ask = (q0==j)&~target
        if ask.any():
            a,t = p0[ask],c0[ask]
            v = y[:,a,t]
            avail = same[:,:,t]&fresh[:,prev][:,:,t]
            s = q-avail.sum(1)
            permitted = ~((y[:,prev][:,:,t]==v[:,None,:])&avail).any(1)
            new = fresh[:,j,t]
            w *= np.where(new,permitted/s,1.).prod(1)
            # Even a failed proposal must leave a legal table for later steps.
            y[:,j,t] = np.where(new&permitted,v,y[:,j,t])
    ok = ((y[:,p0,c0]!=y[:,q0,c0])==target).all(1)
    w[~ok] = 0
    y[x<0] = -1
    return y,w


def simulate(lang,m,s,size,stream,verify=False):
    g,bg,tg = stream
    x = samples(g,lang,size,[0,0])
    proposal = np.ones(size)
    codes,goals = [],[]
    for rules,patterns,p in options(m,s):
        j = bg.choice(len(p),size,p=p)
        proposal *= p[j]
        codes.append(rules[j])
        goals.append(patterns[j])
    bind,goal = np.hstack(codes),np.hstack(goals)
    b,w = enforce(bg,x,A[lang],bind)
    h = histories(x,b,m)
    keep = (w>0)&((h[:,CP,CC]!=h[:,CQ,CC])==goal).all(1)
    x,b,h = x[keep],b[keep],h[keep]
    if not len(x):
        return np.zeros(8)
    y,prob = conditioned(tg,x,h,OBS[s])
    weight = w[keep]*prob/proposal[keep]
    if verify:
        check = np.flatnonzero(weight>0)[:5]
        if len(check):
            audit_ranks(x[check],h[check],b[check],y[check],m)
            roundtrip(y[check])
    r = count(y)[:,1]
    return np.array([weight.sum(),weight@weight,weight[r==0].sum(),weight[r<=1].sum(),
                     (weight>0).sum(),((weight>0)&(r==0)).sum(),((weight>0)&(r<=1)).sum(),
                     (weight[prob==1]).sum()])


def stats(v,n):
    a = v.sum(0)
    if a[0]==0:
        return dict(n=n,positive=0)
    z = a[2:4]/a[0]
    # Batch residuals for ratios account for random denominators.
    e = (v[:,2:4]-v[:,[0]]*z).std(0,ddof=1)*np.sqrt(len(v))/a[0]
    return dict(n=n, mass=a[0]/n, mass_se=v[:,0].std(ddof=1)*np.sqrt(len(v))/n,
                eff=a[0]**2/a[1], conditional=z, se=e,
                contributing=a[4:7].astype(int), no_forced_draw_mass=a[-1]/n)


def run(lang,n,pilot):
    start = time.perf_counter()
    out = {}
    assert options(2,'D.U1') is None
    for m,s in CASES:
        purpose = ('condition', 'pilot' if pilot else 'study',lang,m,s)
        stream = (rng(*purpose,'source'),gen(*purpose,'bits'),gen(*purpose,'ranks'))
        batches = 5 if pilot else 20
        assert n%(500*batches)==0
        vals = np.array([simulate(lang,m,s,500,stream,i==0) for i in range(n//500)])
        v = vals.reshape(batches,-1,8).sum(1)
        report = stats(v,n)
        report['batches'] = v
        out[f'{m}-{s}']=report
        print(lang,m,s,round(time.perf_counter()-start,1),round(report.get('eff',0)),flush=True)
    dump(('conditionPilot_' if pilot else 'condition_')+lang,
         dict(data=out,seconds=time.perf_counter()-start))


if __name__ == '__main__':
    run(sys.argv[1],int(sys.argv[2]),len(sys.argv)>3)
