"""Independent deck-array implementation and crib observation recount.

No production source, solver, key sampler, or grader is imported.
"""
import json, hashlib
from pathlib import Path

D=Path(__file__).resolve().parent
G=D/'generated'

def legal(k):
    n,a=k['N'],k['A'];r=k['read'];d=k['D']
    assert len(r)==a and len(set(r))==a
    assert all(0<=p<n and (p+1)%n not in r for p in r)
    assert sum((r[(j+1)%a]-r[j])%n for j in range(a))==n
    assert sorted(d)==list(range(n))
    x=sorted(r)[:min(14,a)]
    y=[p for p in range(n) if p not in r][:min(13,n-a)]
    assert k['X']==x and k['Y']==y
    assert len(k['swaps'])==a
    for row in k['swaps']:
        assert len(row)==6 and len({p for pair in row for p in pair})==12
        assert all(u!=v and u in x and v in x for u,v in row[:3])
        assert all(u!=v and u in y and v in y for u,v in row[3:])
    return True

def encode(k,text):
    legal(k)
    d=list(k['D']);history=[];out=[]
    for a in text:
        assert 0<=a<k['A']
        site=k['read'][(a+sum(history)+len(history))%k['A']]
        out.append(d[site])
        d=d[1:]+d[:1]
        if len(history)==3:
            action=history.pop(0)
            for p,q in k['swaps'][action]:
                d[p],d[q]=d[q],d[p]
        history.append(a)
    return out

def decode(k,cipher):
    legal(k)
    d=list(k['D']);history=[];out=[]
    for face in cipher:
        site=d.index(face)
        if site not in k['read']:return None
        a=(k['read'].index(site)-sum(history)-len(history))%k['A']
        out.append(a)
        d=d[1:]+d[:1]
        if len(history)==3:
            for p,q in k['swaps'][history.pop(0)]:d[p],d[q]=d[q],d[p]
        history.append(a)
    return out

def recount_masks(source,cipher,passages):
    lengths=list(map(len,cipher))
    # Independently reconstruct the actual reset prefix tree from synthetic
    # ciphertext, without using production observation IDs or FORM counts.
    prefixes=[[tuple(c[:t+1]) for t in range(len(c))] for c in cipher]
    opening=[]
    for b,c in enumerate(cipher):
        depth=0
        for j,other in enumerate(cipher):
            if j==b:continue
            t=0
            while t<min(len(c),len(other)) and c[t]==other[t]:t+=1
            depth=max(depth,t)
        opening.append(depth)
    masks={'CR_HEADER':[set(range(n)) for n in opening]}
    hm=[s.copy() for s in masks['CR_HEADER']]
    for h in passages:
        hm[h['i']].update(range(h['start'],h['end']))
        hm[h['j']].update(range(h['other_start'],h['other_end']))
    masks['CR_HEADER_MAP']=hm
    half=[s.copy() for s in hm]
    for b,pt in enumerate(source['pt']):
        t=0
        while t<len(pt):
            if t in hm[b]:t+=1;continue
            lo=t
            while t<len(pt) and t not in hm[b]:t+=1
            hi=t;words=[];q=lo
            while q<hi:
                if pt[q]==26:q+=1;continue
                start=q
                while q<len(pt) and pt[q]!=26:q+=1
                end=q+1 if q<len(pt) else q
                if (start==0 or pt[start-1]==26) and end<=hi:
                    words.append(list(range(start,end)))
                q=end
            options=[[]]
            for word in words:options.append(options[-1]+word)
            chosen=min(options,key=lambda ts:(abs(2*len(ts)-(hi-lo)),len(ts)))
            half[b].update(chosen)
    masks['CR_HALF']=half
    masks['CR_ALL']=[set(range(n)) for n in lengths]
    out={}
    for level,ms in masks.items():
        assert [sorted(ts) for ts in ms]==source['masks'][level],level
        counts=dict(per_body=list(map(len,ms)),characters=sum(map(len,ms)),
                    distinct_observation_nodes=len({prefixes[b][t] for b,ts in enumerate(ms) for t in ts}))
        assert counts==source['counts'][level],(level,counts,source['counts'][level])
        out[level]=counts
    return out

def pattern(xs):
    # Equality matrix representation, independently of canonical rename codes.
    return [(i,j) for i,x in enumerate(xs) for j,y in enumerate(xs[:i]) if x==y]

def verify_geometry(cipher,passages):
    return [pattern(cipher[h['i']][h['start']:h['end']])==
            pattern(cipher[h['j']][h['other_start']:h['other_end']]) for h in passages]

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()

