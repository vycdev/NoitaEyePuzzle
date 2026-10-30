#!/Users/vycdev/eyeloop/venv/bin/python
"""Literal independent floor audit: explicit edge paths and map compositions."""
from collections import defaultdict
from itertools import combinations
from science711 import AE

def audit(S,H):
    edges=defaultdict(list); maps=[]; offset=defaultdict(set)
    for n,h in enumerate(H):
        m=dict(h['arrows']);maps.append(m);i,j=h['i'],h['j'];d=h['offset'];offset[i,j].add(d)
        edges[i,j].append((h['start'],h['end'],d,m,2*n))
        edges[j,i].append((h['other_start'],h['other_end'],-d,{v:k for k,v in m.items()},2*n+1))
    nc=0
    for i,j in combinations(range(len(H)),2):
        def special(h):return (h['i'],h['j'],h['start'],h['other_start'],h['length']) in AE
        if special(H[i]) and special(H[j]):continue
        a,b=maps[i],maps[j]
        for symbol in range(83):
            try:nc+=a[b[symbol]]!=b[a[symbol]]
            except KeyError:pass
    best=bad=0
    for a in range(len(S)):
        for b in range(len(S)):
            if b==a:continue
            for c in range(len(S)):
                if c==a or c==b:continue
                for x in edges[a,b]:
                    for y in edges[b,c]:
                        for z in edges[c,a]:
                            if x[2]+y[2]+z[2]:continue
                            domain=[t for t in range(x[0],x[1]) if y[0]<=t+x[2]<y[1] and z[0]<=t+x[2]+y[2]<z[1]]
                            labels={S[a][t] for t in domain}
                            if not labels:continue
                            failures=sum(z[3][y[3][x[3][q]]]!=q for q in labels);bad+=failures
                            if not failures:best=max(best,len(labels))
    count=0
    def visit(root,current,path,interval,shift,first,last):
        nonlocal count
        if count>=69:return
        for nxt in range(root,len(S)):
            for e in edges[current,nxt]:
                if e[4]==last^1:continue
                allowed=[t for t in interval if e[0]<=t+shift<e[1]]
                if not allowed:continue
                if nxt==root:
                    if len(path)<=8 and shift+e[2]==0 and first<(e[4]^1):count+=1
                elif nxt not in path and len(path)<8:
                    visit(root,nxt,path+[nxt],allowed,shift+e[2],first,e[4])
                if count>=69:return
    for root in range(len(S)):
        for nxt in range(root+1,len(S)):
            for e in edges[root,nxt]:
                visit(root,nxt,[root,nxt],range(e[0],e[1]),e[2],e[4],e[4])
                if count>=69:break
            if count>=69:break
        if count>=69:break
    return {'passages':len(H),'extras':sum((h['i'],h['j'],h['start'],h['other_start'],h['length']) not in AE for h in H),'max_offsets':max([len(x) for x in offset.values()] or [0]),'closures':count,'closure_status':'AT_LEAST' if count>=69 else 'EXACT','noncommuting':nc,'triangle_agreements':best,'triangle_failures':bad}
