"""Separate Python algebra and merged-window observer; post-contract audit.

This is a late descriptive validator. It cannot restore the failed blind order.
"""
from independent784 import *
def cycles(windows,cap=None):
    adj=defaultdict(list)
    for e,(i,j,d,s,t) in enumerate(windows):
        adj[i].append((j,d,s,t,2*e));adj[j].append((i,-d,s+d,t+d,2*e+1))
    found=set()
    for root in range(9):
        stack=[(root,0,-10000,10000,(root,),())]
        while stack:
            at,d,lo,hi,bodies,edges=stack.pop()
            for b,dd,s,t,e in adj[at]:
                if edges and e==(edges[-1]^1):continue
                l,h=max(lo,s-d),min(hi,t-d)
                if l>=h:continue
                seq=edges+(e,)
                if b==root and len(seq)<=8 and d+dd==0:
                    rev=tuple(x^1 for x in reversed(seq));found.add(min(seq,rev))
                    if cap and len(found)>=cap:return cap
                elif b>root and b not in bodies and len(seq)<8:stack.append((b,d+dd,l,h,bodies+(b,),seq))
    return len(found)
def floors(S):
    hs,n=detect(S);hh=list(hs[:n]);special={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
    known=lambda h:(h.i,h.j,h.s,h.u,h.n) in special
    nc=0
    for a,b in combinations(hh,2):
        if known(a) and known(b):continue
        for x in range(83):
            y,z=a.f[x],b.f[x]
            if y>=0 and z>=0 and a.f[z]>=0 and b.f[y]>=0:nc+=a.f[z]!=b.f[y]
    adj=defaultdict(list)
    for h in hh:
        f=list(h.f);inv=[-1]*83
        for a,b in enumerate(f):
            if b>=0:inv[b]=a
        adj[h.i].append((h.j,h.d,h.s,h.t,f));adj[h.j].append((h.i,-h.d,h.u,h.v,inv))
    best=bad=0
    for a in range(9):
        for b,d1,s1,t1,f1 in adj[a]:
            for c,d2,s2,t2,f2 in adj[b]:
                if c==a:continue
                for end,d3,s3,t3,f3 in adj[c]:
                    if end!=a or d1+d2+d3:continue
                    lo=max(s1,s2-d1,s3-d1-d2);hi=min(t1,t2-d1,t3-d1-d2)
                    if lo>=hi:continue
                    symbols=set(S[a][lo:hi]);yes=no=0
                    for x in symbols:
                        assert f1[x]>=0 and f2[f1[x]]>=0 and f3[f2[f1[x]]]>=0
                        if f3[f2[f1[x]]]==x:yes+=1
                        else:no+=1
                    bad+=no
                    if not no:best=max(best,yes)
    wins=[dict(i=h.i,j=h.j,offset=h.d,start=h.s,end=h.t) for h in hh];mw=merged_passages(wins)
    return {'extras':sum(not known(h) for h in hh),'noncommuting':nc,'triangle_agreements':best,'triangle_failures':bad,'closures':cycles([(h.i,h.j,h.d,h.s,h.t) for h in hh],69),'closures_m':cycles(mw),'MF':len(mw)>=12 and cycles(mw)>=7 and nc>=119 and best>=25 and bad==0}
