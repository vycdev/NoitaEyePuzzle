"""Recount via independently projected repeated positions, then free intervals."""
import json
from time import monotonic
from collections import Counter
from itertools import product
from lattice import project, vectors
from weave import OUT, TEXT, panels
from quick import packet


def can_fit(tracks,v,f,fixed):
    # Enumerate feasible word-source orders. At leaves, exact Hall
    # feasibility on singleton intervals, including both fringes.
    a=len(tracks[0])
    text=''.join(tracks)
    tags=[(x,(f>>i)&1) for i,x in enumerate(text)]
    anchors=sorted(x for x in fixed if x)
    if anchors[-1]-anchors[0]>=79:
        return False
    used={v[j] for j in anchors}
    if len(used)!=sum(z>=2 for z in Counter(tags).values()):
        return False
    path=[]
    def hall(start,end):
        gaps=[]
        prev=-1
        for j in range(len(path)+1):
            if j<len(path) and not fixed[path[j]]:
                continue
            if j-prev>1:
                lo=start if prev<0 else fixed[path[prev]]+1
                hi=end if j==len(path) else fixed[path[j]]
                if hi-lo<j-prev-1:
                    return False
                gaps.append((j-prev-1,set(v[lo:hi])-used))
            prev=j
        for q in product((False,True),repeat=len(gaps)):
            if not any(q):
                continue
            need,opts=zip(*(z for z,b in zip(gaps,q) if b))
            if len(set.union(*opts))<sum(need):
                return False
        return True
    def visit(i,j,p,k):
        if i+j==len(text):
            return any(hall(s,s+79) for s in range(max(1,anchors[-1]-78),min(anchors[0],len(v)-79)+1))
        for l,h in enumerate((i,j)):
            if h>=len(tracks[l]):
                continue
            x=h+a*l
            if tags[x][1]!=int(bool(path) and tags[path[-1]]==(text[x],0)):
                continue
            z=fixed[x]
            if z and (z<=p or z!=anchors[k]):
                continue
            if not z and k<len(anchors) and p+1>=anchors[k]:
                continue
            path.append(x)
            if visit(i+1-l,j+l,z or p+1,k+bool(z)):
                return True
            path.pop()
        return False
    return visit(0,0,0,0)


def replay(tracks,p):
    masks=sorted(vectors(tracks))
    out={}
    for n,v in p.items():
        total,projections=project(tracks,v[1:],masks,'backfill')
        groups=sum(map(len,projections.values()))
        hit=any(can_fit(tracks,v,f,fix) for f,g in projections.items() for fix in g)
        print(n,total,groups,hit,flush=True)
        out[n]=[total,groups,hit]
    return out


if __name__=='__main__':
    start=monotonic()
    p=panels()
    out={}
    for arm in ('N12','text12'):
        out[arm]=replay(*packet(arm,1,p))
        ref=json.loads((OUT/(arm+'.json')).read_text())['rows'][0][-1]
        assert bool(ref)==any(g[-1] for g in out[arm].values())
    for arm in ('actual',):
        for n in ('E3','E4'):
            from lattice import TMP
            data=json.loads((TMP/(n+'.json')).read_text())
            val=any(can_fit(TEXT,p[n],f,fix) for f,g in data for fix in g)
            assert val==(n=='E3')
    out['seconds']=monotonic()-start
    print(out['seconds'])
    (OUT/'replay12.json').write_text(json.dumps(out,indent=2)+'\n')
