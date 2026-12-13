"""Verify star charges using only integers, physical edge subsets and path floods."""
from exempt_audit import *

def verify_star(arm,budget=None):
    r=json.loads((OUT/(arm+'.json')).read_text())
    if budget:r=json.loads((OUT/"interval.json").read_text())[str(budget)]
    path=ROOT/'generated/work_W612/rows.txt'
    # This file is verified exhaustively against the independent census in exempt_audit.
    assert hashlib.sha256(path.read_bytes()).hexdigest()=='a446a65120848f4915383a8d12da345e90e20ddf4d9161044f80183e30a79562'
    price={(j,x,tuple(s)):p for (j,x,s),p in r['prices']}
    assert all(type(p)==int for p in price.values())
    y,s=r['y'],r['scale']
    assert min(y)>=0 and all(type(z)==int for z in y) and type(s)==int and s>0
    # A priced neighbor set occurs when the row contains exactly the listed
    # neighbors out of this component. Empty neighbor sets have zero price.
    incidence=[[] for _ in range(83)]
    raw=0
    local=[]
    slack={(x,):y[x] for x in range(83)}
    matches=Counter(tuple(sorted(e)) for e in chain(*C) if e[0]!=e[1])
    for j,g in enumerate(groups):
        ii=[i for i,(x,z) in enumerate(edges) if x in g]
        used={labels[v] for v in g}
        for x in used:
            neighborhood={a for i in ii if x in pairs[i] for a in pairs[i] if a!=x}
            if neighborhood:incidence[x].append((j,neighborhood))
        best=None
        states={}
        for status in product([0,1],repeat=len(ii)):
            yes=[i for i,z in zip(ii,status) if z]
            no=[i for i,z in zip(ii,status) if not z]
            rows=[tuple(p) for p in group_list([pairs[i] for i in yes]) if p[0] in used]
            if any(set(pairs[i])<=set(p) for i in no for p in rows):continue
            if not all(valid(p) for p in rows):continue
            score=r.get("penalty",s)*min_exceptions(g,[edges[i] for i in no])
            for x in used:
                ns=tuple(sorted({a for i in yes if x in pairs[i] for a in pairs[i] if a!=x}))
                if ns:score+=price[j,x,ns]
            states[sum(1<<i for i in yes)]=score
            best=score if best is None else min(best,score)
        local.append((ii,states))
        raw+=best
    for line in path.read_text().splitlines():
        p=set(map(int,line.split()))
        charge=0
        for x in p:
            for j,adj in incidence[x]:
                ns=tuple(sorted(p&adj))
                if ns:charge+=price[j,x,ns]
        if arm=="trade":charge+=s*sum(matches[z] for z in combinations(sorted(p),2))
        slack[tuple(sorted(p))]=sum(y[x] for x in p)-charge
        assert charge<=sum(y[x] for x in p)
    assert raw==r['raw']
    if budget:return slack,local,raw
    if arm=="trade":
        assert r["penalty"]>=0
        high=1+(sum(y)+127*r["penalty"]-raw)//s
        w=r["witness"]
        assert stocks(B,w["cover"])==w["cuts"]
        check_cover(w["cover"],w["exceptions"])
        assert len(w["exceptions"])==127
        assert high==r["upper"]==sum(any(x in row and z in row for row in w["cover"]) for x,z in chain(*C))
        print(raw,sum(y),r["penalty"],high)
        return
    lower=-((sum(y)-raw)//s)
    print(raw,sum(y),s,lower)
    for w in [r['witness'],json.loads((OUT/'finish.json').read_text())]:
        assert stocks(B,w['cover'])==w['cuts']
        check_cover(w['cover'],w['exceptions'])
        print(len(w['exceptions']))
    assert len(w['exceptions'])==lower==r['lb']

if __name__=='__main__':
    t=time.monotonic()
    verify_star("star")
    verify_star("trade")
    print(time.monotonic()-t)
