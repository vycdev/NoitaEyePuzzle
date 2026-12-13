"""Bounds from token multiplicities and direct small subsets of transfer votes."""
from replay import tokens,source,read,windows,OUT
from collections import Counter,defaultdict
import time,json,itertools as it

def verify(m,results):
    a,b=source()
    s,t=tokens(a,m),tokens(b,m)
    edges=[(i,j) for i,c in enumerate(s) for j,d in enumerate(t) if c==d]
    cuts=[sum(map(len,a[:2])),sum(map(len,a[:3]))]
    x,y=[windows(read(),n) for n in (len(s),len(t))]
    quota=[[0]*3 for _ in range(2)]
    best=[0]*3
    split_hist=[Counter() for _ in range(3)]
    def cellcounts(seq,z):
        d=defaultdict(Counter)
        for c,r in zip(seq,z):d[r][c]+=1
        return d
    left=[(p,u,cellcounts(s,u)) for p,i,u in x]
    right=[(p,u,cellcounts(t,u)) for p,i,u in y]
    rows=len(set(s+t))
    upper=0
    limit=results[0]['grades'][0]['best']
    assert all(r['best']==limit for r in results[0]['grades'])
    for p,u,base in left:
        for q,v,add in right:
            if p==q:continue
            freq=base.copy()
            for rank,cnts in add.items():
                if rank in base:
                    freq[rank]=base[rank].copy()
                    freq[rank].update(cnts)
                else:freq[rank]=cnts
            maxima={r:max(d.values()) for r,d in freq.items()}
            total=sum(maxima.values())
            split_hist[0][total]+=1
            # One rank per token, irrespective of competing tokens.
            extra={}
            for r,d in freq.items():
                if maxima[r]>1:
                    for c,n in d.items():
                        if n>1:extra[c]=max(extra.get(c,0),n-1)
            ub=rows+sum(extra.values())
            upper=max(upper,ub)
            if ub>limit:
                # A tied upper bound can only fall when conflicts are imposed.
                sets={c:[] for c in set(s+t)}
                for r,d in freq.items():
                    for c,n in d.items():sets[c].append((r,n))
                seq=sorted(sets,key=lambda c:(-extra.get(c,0),len(sets[c])))
                def possible(i,used,budget):
                    if budget<0:return False
                    if i==len(seq):return True
                    c=seq[i];cost=extra.get(c,0)+1
                    return any(possible(i+1,used|{r},budget-cost+n) for r,n in sets[c] if r not in used) or possible(i+1,used,budget-cost)
                assert not possible(0,set(),ub-limit-1)
            hits=[(i,j) for i,j in edges if u[i]==v[j]]
            eligible=set(j for i,j in hits)
            outside={j for i,j in hits if j>=6 and not cuts[0]<=i<cuts[1]}
            lock={j for i,j in hits if j<6 and cuts[0]<=i<cuts[1]}
            value=[-1,-1];exact=[False,False]
            if len(eligible)>=4 and len(outside)>=2:
                for group in it.combinations(eligible,4):
                    if len(outside.intersection(group))<2:continue
                    cells={(v[j],t[j]) for j in group}
                    variants=[(0,cells)]
                    variants.extend((1,cells|{(v[j],t[j])}) for j in lock)
                    for h,g in variants:
                        if len({r for r,c in g})<len(g):continue
                        if len({c for r,c in g})==len(g):exact[h]=True
                        value[h]=max(value[h],total-sum(maxima[r]-freq[r][c] for r,c in g))
            for h in range(2):
                quota[0][h+1]+=exact[h]
                quota[1][h+1]+=value[h]>=0
                split_hist[h+1][value[h]]+=1
    for split,r in enumerate(results):
        for i,g in enumerate(r['grades']):
            hist={int(k):n for k,n in g['scores'].items()}
            quota[split][0]=sum(hist.values())
            assert quota[split][i]==sum(hist.values())-hist.get(-1,0)
            if split:assert hist==split_hist[i]
    return dict(quota=quota,uncoupled_upper=upper,verified=limit)

if __name__=='__main__':
    start=time.monotonic()
    report=json.loads((OUT/'erasure.json').read_text())['results']
    d=[verify(i,report[i*2:i*2+2]) for i in range(2)]
    data=dict(modes=d,seconds=time.monotonic()-start)
    print(data)
    (OUT/'check_erase.json').write_text(json.dumps(data,indent=1)+'\n')
