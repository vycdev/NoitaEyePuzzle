"""Audit where cut matches come from and certify exact substitution bounds."""
from collections import Counter, defaultdict
from itertools import product
from time import perf_counter
import json
from screen import OUT, START, MASK, TAG, legal, load, read, index, replay
from support import cuts


def trace(w,i,d):
    legs=[]
    for p in (i,i+1):
        lookup=defaultdict(list)
        for x in cuts(w[p]):
            offset=(w[p][1:]*2).index(x[1:])
            for key,starts in index(read(x,d),p).items():
                for j in starts:
                    lookup[key].append((offset,j))
        legs.append(lookup)
    out=Counter()
    for word in legs[0].keys() & legs[1].keys():
        for (u,s),(v,t) in product(legs[0][word],legs[1][word]):
            out[(1+(u+s-1)%(len(w[i])-1),1+(v+t-1)%(len(w[i+1])-1))]+=1
    return out


def circle(x,p,d):
    n=len(x)-1
    z=x[1:]
    y=z*2
    wordset=defaultdict(list)
    for s in range(n):
        positions=[(s-j+1)%n for j in START[p]]
        weight=sum(z[r]!=66 and (not r or z[0]!=z[-1]) for r in positions)
        if weight:
            code=tuple((y[s+k]-d*y[s+k-1])%83 for k in range(8))
            wordset[code].append((s+1,weight))
    return wordset


def origins(w,i,d):
    a,b=circle(w[i],i,d),circle(w[i+1],i+1,d)
    expected={(s,t):u*v for key in a.keys() & b.keys() for s,u in a[key] for t,v in b[key]}
    obs=trace(w,i,d)
    assert obs==expected
    counts=Counter()
    rows=[]
    for (s,t),n in sorted(obs.items()):
        pos=[{1+(j-1+k)%(len(w[p])-1) for k in range(-d,8)}
             for p,j in [(i,s),(i+1,t)]]
        blocked=any(min(m)<24 for m in pos)
        atlas=any(m & MASK[p] for m,p in zip(pos,(i,i+1)))
        wrap=any(max(m)-min(m)>7+d for m in pos)
        counts['opening']+=blocked*n
        counts['atlas']+=atlas*n
        counts['wrap']+=wrap*n
        counts['clean']+=(not (blocked or atlas))*n
        rows.append([s,t,n,blocked,atlas,wrap])
    return dict(pair=i//2+1,d=d,events=sum(obs.values()),counts=counts,origins=rows)


def mismatch(a,b):
    assert len(a)==len(b)
    return sum(x!=y for x,y in zip(a,b))


def shared(a,b,s,t):
    # Minimum-cost legal common path with exterior glyphs fixed.
    prev={-1:(0,())}
    for j in range(8):
        choices=sorted(prev.values())[:2]
        new={}
        for c in range(83):
            if (j==0 and c in (a[s-1],b[t-1])) or (j==7 and c in (a[s+8],b[t+8])):
                continue
            cost,path=choices[0] if not j or choices[0][1][-1]!=c else choices[1]
            new[c]=(cost+(a[s+j]!=c)+(b[t+j]!=c),path+(c,))
        prev=new
    return min(prev.values())


def certificate(w,i,j,k):
    a,b=w[i],w[j]
    edge=mismatch(a[-k:]+b[1:6-k],TAG)
    flank=(a[-k-1]==TAG[0])+(b[6-k]==TAG[-1])
    candidates=sorted((mismatch(a[s:s+8],b[t:t+8]),s,t) for s,t in product(START[i],START[j]))
    lb=edge+flank+candidates[0][0]
    # independent packed XOR with nonzero-byte detection
    def unequal(x,y):
        z=int.from_bytes(x,'little')^int.from_bytes(y,'little')
        return sum(bool(z & (255<<(8*h))) for h in range(len(x)))
    bound=unequal(a[-k:],TAG[:k])+unequal(b[1:6-k],TAG[k:])+min(
        unequal(a[s:s+8],b[t:t+8]) for s in START[i] for t in START[j])
    assert bound+flank==lb
    for m,s,t in candidates:
        if m+edge+flank>lb:
            break
        cost,path=shared(a,b,s,t)
        if cost!=m:
            continue
        x,y=bytearray(a),bytearray(b)
        x[-k:]=TAG[:k]
        y[1:6-k]=TAG[k:]
        # A forced collision immediately outside a fixed seam costs one.
        for z,r,f in ((x,len(x)-k-1,len(x)-k),(y,6-k,5-k)):
            if z[r]==z[f]:
                z[r]=next(c for c in range(83) if c not in (z[r-1],z[r+1]))
        x[s:s+8]=y[t:t+8]=bytes(path)
        if not (legal(x) and legal(y)):
            continue
        assert x[0]==y[0]==66 and mismatch(x,a)+mismatch(y,b)==lb
        q=list(w)
        q[i],q[j]=bytes(x),bytes(y)
        hits,seams=replay(q,min(i,j),0)
        assert ((s,t) if i<j else (t,s)) in hits and seams[int(i>j)][k-1]==TAG
        edits=[[[p,c] for p,c in enumerate(new) if old[p]!=c] for old,new in ((a,x),(b,y))]
        return dict(pair=i//2+1,reverse=i>j,k=k,edge=edge,flank=flank,motif=m,total=lb,
                    placements=len(candidates),starts=[s,t],edits=edits)
    raise AssertionError(('bound not attained',i,j,k,lb))


if __name__=='__main__':
    start=perf_counter()
    w=load()
    rows=[origins(w,i,d) for i,d in product(range(0,8,2),range(2))]
    for row in rows:
        print(row['pair'],row['d'],row['events'],row['counts'],len(row['origins']))
    certs=[]
    for i in range(0,8,2):
        for j in (i,i+1):
            group=[certificate(w,j,j^1,k) for k in range(1,5)]
            print(i//2+1,j%2,[(c['edge'],c['motif'],c['total']) for c in group])
            certs.extend(group)
    obj=dict(origins=rows,certificates=certs,seconds=perf_counter()-start)
    print(obj['seconds'])
    (OUT/'distance.json').write_text(json.dumps(obj,indent=1)+'\n')
