"""Sensitivity to selection on a subset. Exact panel laws, floating convolution."""
from collections import defaultdict
from itertools import accumulate
from math import comb, fsum
from main import OUT, P, save, json, time
from exact import mean

def weights(h,k):
    total=sum(h)**k
    lower=0
    out=[]
    for s,n in enumerate(accumulate(h)):
        upper=n**k
        if upper>lower: out.append((s,(upper-lower)/total))
        lower=upper
    assert abs(fsum(x for s,x in out)-1)<1e-14
    return out

def enumerate_masks(options,means,cut,obs):
    leaves={}
    def branch(j,state,bits):
        if j==9:
            assert abs(fsum(state.values())-1)<1e-12
            leaves[bits]=(state.get((cut,5),0),
                          fsum(v for (s,b),v in state.items() if s==cut),
                          fsum(v for (s,b),v in state.items() if s<=obs))
            return
        for choice,dist in enumerate(options[j]):
            after=defaultdict(float)
            events=[(e,p,int(e>means[j])) for e,p in dist]
            for (s,b),v in state.items():
                for e,p,gain in events:
                    after[min(cut,s+e),min(5,b+gain)]+=v*p
            branch(j+1,after,bits+str(choice))
    branch(0,{(0,0):1.},'')
    for mask,a in leaves.items():
        for j,c in enumerate(mask):
            if c=='1': continue
            b=leaves[mask[:j]+'1'+mask[j+1:]]
            assert a[0]<=b[0]+1e-12 and a[1]<=b[1]+1e-12 and a[2]>=b[2]-1e-12
    return leaves

def replay(options,means,cut,obs):
    # Reverse order, full score and exact number above N, subset size instead of identities.
    state={(0,0,0):1.}
    for j in reversed(range(9)):
        other=defaultdict(float)
        for choice,dist in enumerate(options[j]):
            for x,p in dist:
                bit=int(x>means[j])
                for (n,s,b),v in state.items():
                    other[n+choice,s+x,b+bit]+=p*v
        state=other
    return [[fsum(v for (n,s,b),v in state.items() if n==i and condition(s,b))/comb(9,i)
             for condition in (lambda s,b:s>=cut and b>=5,lambda s,b:s>=cut,lambda s,b:s<=obs)]
            for i in range(10)]

if __name__=='__main__':
    t=time.perf_counter()
    a=json.loads((OUT/'exact.json').read_text())
    means=[mean(p['hist']) for p in a['N']['panels']]
    obs=json.loads((OUT/'eye.json').read_text())['total']
    results={}
    for k in (2,4,8,16,32,64):
        opts=[[weights(p['hist'],v) for v in (1,k)] for p in a['low']['panels']]
        outcomes=enumerate_masks(opts,means,a['cut'],obs)
        check=replay(opts,means,a['cut'],obs)
        rows=[]
        for i in range(10):
            keys=[key for key in outcomes if key.count('1')==i]
            assert len(keys)==comb(9,i)
            avg,plain,left=[fsum(outcomes[key][b] for key in keys)/len(keys) for b in range(3)]
            worst=min(keys,key=lambda key:outcomes[key][0])
            assert max(abs(u-v) for u,v in zip((avg,plain,left),check[i]))<1e-12
            rows.append(dict(power=avg,total_only=plain,min=outcomes[worst][0],
                             weakest=[p for p,v in zip(P,worst) if v=='1'],
                             max_lower_tail=max(outcomes[key][2] for key in keys)))
        results[k]=rows
        print(k,[round(r['power'],4) for r in rows],flush=True)
    save('subsets',dict(results=results,seconds=time.perf_counter()-t))
