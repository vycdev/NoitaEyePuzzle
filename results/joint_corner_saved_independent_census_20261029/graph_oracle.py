"""Separate graph traversal oracle: paths use explicit edge lists and label maps."""
from itertools import combinations
from collections import defaultdict
import time
from structure import AE

def audit(S,H,seconds=10):
    def special(h):return (h['i'],h['j'],h['start'],h['other_start'],h['length']) in AE
    G=defaultdict(list); offsets=defaultdict(set)
    for ix,h in enumerate(H):
        arrows={x:y for x,y in h['arrows']};inv={y:x for x,y in h['arrows']}
        assert len(arrows)==len(inv)==len(h['arrows'])
        G[h['i']].append((h['j'],h['start'],h['end'],h['offset'],arrows,ix*2))
        G[h['j']].append((h['i'],h['other_start'],h['other_end'],-h['offset'],inv,ix*2+1))
        offsets[(h['i'],h['j'])].add(h['offset'])
    non=0
    for x,y in combinations(H,2):
        if special(x) and special(y):continue
        a=dict(x['arrows']);b=dict(y['arrows'])
        non+=sum(a[b[k]]!=b[a[k]] for k in a.keys()&b.keys() if b[k] in a and a[k] in b)
    tri=bad=0
    for root in range(len(S)):
        for a in G[root]:
            for b in G[a[0]]:
                if b[0]==root:continue
                for c in G[b[0]]:
                    if c[0]!=root or a[3]+b[3]+c[3]:continue
                    low=max(a[1],b[1]-a[3],c[1]-a[3]-b[3]);high=min(a[2],b[2]-a[3],c[2]-a[3]-b[3])
                    if low>=high:continue
                    labels=set(S[root][low:high]);fail=sum(c[4][b[4][a[4][x]]]!=x for x in labels)
                    bad+=fail
                    if not fail:tri=max(tri,len(labels))
    count=0;nodes=0;unknown=False;clock=time.monotonic()
    def search(root,path,shift,lo,hi):
        nonlocal count,nodes,unknown
        nodes+=1
        if nodes%16384==0 and time.monotonic()-clock>seconds:unknown=True;return
        at=path[-1][0];visited={root}|{e[0] for e in path}
        for e in G[at]:
            if e[5]==(path[-1][5]^1):continue
            l=max(lo,e[1]-shift);r=min(hi,e[2]-shift)
            if l>=r:continue
            if e[0]==root:
                if len(path)+1<=8 and shift+e[3]==0 and path[0][5]<(e[5]^1):count+=1
            elif len(path)<7 and e[0]>root and e[0] not in visited:search(root,path+[e],shift+e[3],l,r)
            if unknown or count>=69:return
    for root in range(len(S)):
        for e in G[root]:
            if e[0]>root:search(root,[e],e[3],e[1],e[2])
            if unknown or count>=69:break
        if unknown or count>=69:break
    return {'passages':len(H),'extras':sum(not special(x) for x in H),'max_offsets':max((len(x) for x in offsets.values()),default=0),'closures':count,'closure_status':'UNKNOWN' if unknown else 'AT_LEAST' if count>=69 else 'EXACT','noncommuting':non,'triangle_agreements':tri,'triangle_failures':bad}
