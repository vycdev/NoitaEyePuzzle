"""Minimum number of unpaired sites, arbitrary ordering within each pair."""
from collections import Counter
import itertools
import json
import time

import trial
import audit
from support import B,K,P,ALL,blocks,images,compile_support,columns,costs,hist

INF=9999


def geometry():
    records=trial.load()
    packet,spans=[],[]
    for name in trial.NAMES:
        rec=records[name]
        cells=trial.triangles(rec['rows'])[2:]
        row=[t['value'] for t in cells]
        segments=[list(g) for _,g in itertools.groupby(cells,key=lambda t:t['row_pair'])]
        sizes=[len(g) for g in segments]
        assert [len(r)+len(s) for r,s in zip(rec['rows'][::2],rec['rows'][1::2])]==[
            3*n+6*(j==0) for j,n in enumerate(sizes)]
        assert sizes[:-1]==[24]+[26]*(len(sizes)-2)
        assert [row[i:i+2] for i in range(0,len(row),2)]==[
            [t['value'] for t in g[i:i+2]] for g in segments for i in range(0,len(g),2)]
        packet.append(blocks(row))
        spans.append(sizes)
    return packet,spans


def forward(s,p):
    # Return two shortest path values using zero, one or two new endpoints.
    free,fixed=[0],[0]
    for j in range(len(s)):
        free.append(free[-2] if j and p[j-1] and free[-2]<free[-1]+1 else free[-1]+1)
        single=fixed[-1]+1 if s[j] else INF
        fixed.append(min(single,fixed[-2]) if j and p[j-1] else single)
    return free[-1],min(INF,fixed[-1])


def backward(s,p):
    # Greedy from the right when singles are free. With supported singles,
    # maximize number of pairs from the right over reachable suffixes.
    n=len(s)
    r=n
    kept=0
    while r>=2:
        if p[r-2]:
            kept+=1
            r-=2
        else:
            r-=1
    best,prev=0,None
    for j in range(n-1,-1,-1):
        m=best if s[j] else None
        if prev is not None and p[j] and (m is None or prev+1>m):
            m=prev+1
        prev,best=best,m
    return n-2*kept,INF if best is None else n-2*best


def enumerate_paths(s,p):
    if not s:
        return [(0,True)]
    result=[(v+1,valid and s[0]) for v,valid in enumerate_paths(s[1:],p[1:])]
    if p and p[0]:
        result+=enumerate_paths(s[2:],p[2:])
    return result


def tiny():
    count=0
    for n in range(1,8):
        for v in itertools.product((0,1),repeat=2*n-1):
            s,p=v[:n],v[n:]
            pool=enumerate_paths(s,p)
            assert forward(s,p)==backward(s,p)==(min(x for x,_ in pool),
                min((x for x,ok in pool if ok),default=INF))
            count+=1
    return count


def boundaries(packet,spans):
    rows=[]
    for (s,a,b),lengths in zip(packet,spans):
        j=0
        for n in lengths:
            extra=s[j+n-1:j+n] if n%2 else []
            rows.append((a[j:j+n-1:2]+extra,b[j:j+n-1:2]+extra))
            j+=n
    return rows


def compute(data,level,packet,spans):
    rows=boundaries(packet,spans)
    c=columns(data,level)
    expected=[]
    for a,b in rows:
        first,last=[[c[x] for x in t] for t in (a,b)]
        expected.append([hist(costs(u)) for u in (first,last,[x|y for x,y in zip(first,last)])])
    observed=[[Counter() for _ in range(3)] for _ in rows]
    singletons=[[Counter() for _ in range(10)] for _ in range(2)]
    for start in range(0,len(data),B):
        tr=data[start:start+B]
        for (a,b),dist in zip(rows,observed):
            x=y=z=0
            for u,v in zip(a,b):
                bad=tr[u]>level
                worse=tr[v]>level
                x+=bad
                y+=worse
                z+=bad and worse
            for cnt,n in zip(dist,(x,y,z)):
                cnt[n]+=1
        total=[0,0]
        for j,(s,a,b) in enumerate(packet):
            ok=[tr[u]<=level for u in s]
            pair=[tr[u]<=level or tr[v]<=level for u,v in zip(a,b)]
            answers=forward(ok,pair)
            assert answers==backward(ok,pair)
            for i,n in enumerate(answers):
                singletons[i][j][n]+=1
                total[i]+=n
        for i,n in enumerate(total):
            singletons[i][-1][min(n,INF)]+=1
    assert observed==expected
    return dict(rows=[[min(t) for t in row] for row in expected],
                singletons=[[dict(sorted(t.items())) for t in ts] for ts in singletons])


def main():
    start=time.perf_counter()
    binary=compile_support()
    maps,_=audit.transforms()
    packet,spans=geometry()
    result=dict(spans=spans,tiny=tiny())
    for f in 'DC':
        data=images(binary,f,maps)
        for level,palette in enumerate(P):
            label=f+str(len(palette))
            stats=compute(data,level,packet,spans)
            old=json.loads((trial.OUT/(label+'.json')).read_text())['tile']
            for row,t in zip(stats['singletons'][1],old):
                assert K-row.get(INF,0)==t.get('0',0)
            print(label,list(map(sum,zip(*stats['rows']))),[[min(d) for d in x]
                  for x in stats['singletons']],flush=True)
            result[label]=stats
    result['seconds']=time.perf_counter()-start
    trial.save(trial.OUT/'seams.json',result)
    print(result['seconds'])


if __name__=='__main__':
    main()
