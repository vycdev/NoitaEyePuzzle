"""Which whole atlas rows can be exact plaintext copies at the same time?"""
from collections import Counter,defaultdict
import csv
from itertools import combinations,product
import json
import time
import closure
from audit import ATLAS,unpack
from generate import label
from model import CELLS, TMP, L, save, stream, D, INPUT


def masks(n):
    return [x for x in range(1<<n)]


def pairs(edges):
    # Plain graph connected components, flattened raw c coordinates.
    adj=defaultdict(set)
    for u,v in edges:
        adj[u].add(v)
        adj[v].add(u)
    visited=set()
    for u in adj:
        if u not in visited:
            comps=[u]
            visited.add(u)
            for x in comps:
                for v in adj[x]:
                    if v not in visited:
                        comps.append(v)
                        visited.add(v)
            yield from combinations(sorted(comps),2)


def links(t):
    _,p,a,q,b,w=L.ATLAS[t]
    return [(1000*p+a+i,1000*q+b+i) for i in range(w)]


def runs(edges):
    r=set(pairs(edges))
    for x,y in r:
        if (x-1,y-1) in r:
            continue
        j=1
        while (x+j,y+j) in r:
            j+=1
        if j>1:
            yield x//1000,x%1000,y//1000,y%1000,j


def valid(rows,windows):
    return all(L.iso(rows[p][i:i+n],rows[q][j:j+n]) for p,i,q,j,n in windows)


def components(items):
    return [ATLAS[t]['id'] for t in items]


def selected(group,mask):
    return [t for i,t in enumerate(group) if mask>>i&1]


def graph_check(group):
    e={j:links(j) for j in group}
    return [valid(L.EYES,runs(x for t in selected(group,s) for x in e[t])) for s in masks(len(group))]


def csv_body():
    out={n:[] for n in L.NAMES}
    with INPUT['trigrams.csv'].open() as f:
        for t in csv.DictReader(f):
            v=out[L.NAMES[L.KEYS.index(t['message'])]]
            assert len(v)==int(t['index'])
            v.append(int(t['digits_base5'],5))
    return out


def bit_check(group,rows):
    # One bit per subset. Direct edges carry the bitset of subsets in
    # which the row is present. Fixed-point Boolean transitive closure.
    edge=defaultdict(dict)
    for i,t in enumerate(group):
        bit=sum(1<<s for s in masks(len(group)) if s>>i&1)
        p,q=ATLAS[t]['bodies']
        (a,end),(b,_)=ATLAS[t]['coordinates']
        for k in range(end-a):
            x=(p,a+1+k)
            y=(q,b+1+k)
            edge[x][y]=edge[y][x]=edge[x].get(y,0)|bit
    for v in list(edge):
        for x,y in combinations(list(edge[v]),2):
            edge[x][y]=edge[y][x]=edge[x].get(y,0)|(edge[v][x]&edge[v][y])
    failed=0
    for (p,a),other in edge.items():
        for (q,b),allowed in other.items():
            if (p,a)>=(q,b):
                continue
            j=1
            while allowed:
                allowed &= edge.get((p,a+j),{}).get((q,b+j),0)
                if allowed and ((rows[p][a]==rows[p][a+j])!=(rows[q][b]==rows[q][b+j])):
                    failed |= allowed
                j+=1
    return [not (failed>>s&1) for s in masks(len(group))]


def arrows(rows,i,j):
    u,v=ATLAS[i],ATLAS[j]
    if u['bodies']!=v['bodies'] or u['offset']!=v['offset']:
        return []
    p,q=u['bodies']
    shift=u['offset']
    (a,b),(c,d)=u['coordinates'][0],v['coordinates'][0]
    if min(b,d)<max(a,c):
        return []
    result=[]
    for x,y in combinations(range(min(a,c)+1,max(b,d)+1),2):
        l=[rows[p][x],rows[p][y]]
        r=[rows[q][x+shift],rows[q][y+shift]]
        if (l[0]==l[1])!=(r[0]==r[1]):
            result.append({p:[x,y,*l],q:[x+shift,y+shift,*r]})
    return result


def group_result(group,csvrows):
    ok=graph_check(group)
    assert ok==bit_check(group,csvrows)
    sizes=Counter()
    bad=[]
    for s,passed in enumerate(ok):
        t=selected(group,s)
        if passed:
            sizes[len(t)]+=1
        elif all(ok[s^(1<<i)] for i in range(len(group)) if s>>i&1):
            bad.append(t)
    best=[selected(group,s) for s,f in enumerate(ok) if f and bin(s).count('1')==max(sizes)]
    direct={}
    for i,j in combinations(group,2):
        ev=arrows(csvrows,i,j)
        if ev:
            direct['+'.join(components([i,j]))]=ev
    return best,dict(size=sizes,minimal=[components(z) for z in bad],direct=direct)


def include_edits(keep,m):
    orig=closure.ATLAS
    try:
        closure.ATLAS=[ATLAS[t] for t in keep]
        roots,diff=closure.graph(m,(4,4,4))
    finally:
        closure.ATLAS=orig
    if any(u==v for u,v in diff):
        return False
    return valid(L.EYES,runs((u,v) for u,v in roots.items() if u!=v))


if __name__=='__main__':
    begin=time.monotonic()
    groups=[list(range(5)),list(range(5,18))]
    # Check that components on opposite sides have no common body.
    assert not set(sum([ATLAS[t]['bodies'] for t in groups[0]],[])) & set(sum([ATLAS[t]['bodies'] for t in groups[1]],[]))
    individual=[tuple(e[1:]) for e in L.ATLAS]
    forced=list(runs(x for t in range(18) for x in links(t)))
    for c in CELLS:
        with (TMP/(label(c)+'_ref.bin')).open('rb') as f:
            for i in range(100):
                r=unpack(f)
                assert valid(r,individual) and valid(r,forced)
    csvrows=csv_body()
    assert valid(L.EYES,individual) and not valid(L.EYES,forced)
    parts=[group_result(g,csvrows) for g in groups]
    kept=[a+b for a,b in product(parts[0][0],parts[1][0])]
    counts=Counter()
    for i,u in parts[0][1]['size'].items():
        for j,v in parts[1][1]['size'].items():
            counts[i+j]+=u*v
    results=[]
    for k in kept:
        results.append(dict(drop=components(sorted(set(range(18))-set(k))),
                            pass_edits={m:include_edits(k,m) for m in ['P','one','five']}))
    rng=stream('invariance')
    packets=[L.relabelled(rng) for _ in range(8)]
    for _ in range(8):
        d=rng.sample(D[:74],74)+D[74:]
        assert d[74:]==[r[0] for r in L.EYES]
        packets.append(L.EYES)
    for rows in packets:
        assert valid(rows,individual) and not valid(rows,forced)
        for group in groups:
            assert bit_check(group,dict(zip(L.NAMES,rows)))==bit_check(group,csvrows)
    out=dict(checked=1800,header=16,subsets=2**18,pass_count=sum(counts.values()),by_size=counts,
             best=max(counts),removed=results,groups=[v[1] for v in parts],seconds=round(time.monotonic()-begin,3))
    save('subsets',out)
    print(out)
