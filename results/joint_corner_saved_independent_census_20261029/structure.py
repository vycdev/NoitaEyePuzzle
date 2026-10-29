"""Graph-card counters for supplied detector windows; finite closure status retained."""
from collections import defaultdict
import time
AE={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
THRESHOLDS={'passages':18,'extras':13,'max_offsets':4,'closures':69,'noncommuting':119,'triangle_agreements':25}
def exact(h):return (h['i'],h['j'],h['start'],h['other_start'],h['length']) in AE

def structure(S,H,seconds=10):
    edges=[];offsets=defaultdict(set)
    for z,h in enumerate(H):
        f=dict(h['arrows']);rev={b:a for a,b in f.items()};assert len(f)==len(rev)==len(h['arrows'])
        offsets[(h['i'],h['j'])].add(h['offset'])
        edges.extend([(h['i'],h['j'],h['start'],h['end'],h['offset'],f,2*z),(h['j'],h['i'],h['other_start'],h['other_end'],-h['offset'],rev,2*z+1)])
    adj=defaultdict(list)
    for e in edges:adj[e[0]].append(e)
    noncommute=0
    for i,h in enumerate(H):
        f=dict(h['arrows'])
        for g_record in H[:i]:
            if exact(h) and exact(g_record):continue
            g=dict(g_record['arrows'])
            for x in f.keys()&g.keys():
                if f[x] in g and g[x] in f:noncommute+=g[f[x]]!=f[g[x]]
    best=bad=0
    for a,b,lo,hi,offset,f,code in edges:
        for e in adj[b]:
            if e[1]==a:continue
            l=max(lo,e[2]-offset);r=min(hi,e[3]-offset)
            if l>=r:continue
            for w in adj[e[1]]:
                if w[1]!=a or offset+e[4]+w[4]!=0:continue
                l2=max(l,w[2]-offset-e[4]);r2=min(r,w[3]-offset-e[4])
                if l2>=r2:continue
                ok=fail=0
                for x in set(S[a][l2:r2]):
                    y=f[x];v=e[5][y];z=w[5][v]
                    if z==x:ok+=1
                    else:fail+=1
                bad+=fail
                if not fail:best=max(best,ok)
    count=0;nodes=0;unknown=False;start=time.monotonic()
    def walk(root,at,visited,shift,lo,hi,first,last,depth):
        nonlocal count,nodes,unknown
        nodes+=1
        if nodes%16384==0 and time.monotonic()-start>seconds:unknown=True;return
        for e in adj[at]:
            if e[6]==(last^1):continue
            l=max(lo,e[2]-shift);r=min(hi,e[3]-shift)
            if l>=r:continue
            d=depth+1;off=shift+e[4]
            if e[1]==root:
                if 2<=d<=8 and off==0 and first<(e[6]^1):count+=1
            elif d<8 and e[1]>root and e[1] not in visited:
                walk(root,e[1],visited|{e[1]},off,l,r,first,e[6],d)
            if unknown or count>=69:return
    for root in range(len(S)):
        for e in adj[root]:
            if e[1]<=root:continue
            walk(root,e[1],{root,e[1]},e[4],e[2],e[3],e[6],e[6],1)
            if unknown or count>=69:break
        if unknown or count>=69:break
    status='UNKNOWN' if unknown else ('AT_LEAST' if count>=69 else 'EXACT')
    vals={'passages':len(H),'extras':sum(not exact(h) for h in H),'max_offsets':max(map(len,offsets.values()),default=0),'closures':count,'noncommuting':noncommute,'triangle_agreements':best}
    hits={k:(None if k=='closures' and status=='UNKNOWN' and count<v else vals[k]>=v) for k,v in THRESHOLDS.items()}
    hits['triangle_agreements']=hits['triangle_agreements'] and bad==0
    return {**vals,'triangle_failures':bad,'closure_status':status,'closure_nodes':nodes,'hits':hits}
