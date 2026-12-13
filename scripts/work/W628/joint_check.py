"""Replay simultaneous table-count and movable-rank claims from integer receipts."""
from joint_dual import independent_check
from joint_bound import *
from check_curve import via_intervals
from packing import maximal
from restrict import valid

def check_rows(f):
    d=json.loads((OUT/(f.frame+'_strong.json')).read_text())
    a,b,H=via_intervals(f.x,d)
    assert a==b*len(set(range(83))-set(map(int,json.loads((OUT/(f.frame+'_flex.json')).read_text())['fixed'])))
    active=[]
    charges=[]
    for i in [4,5]:
        s=f.x[i]
        sets=[set(s[:j+1])&set(s[j:]) for j in range(len(s))]
        w={int(v):z for v,z in d['weights'][i].items()}
        if i==5:
            for live in sets:
                if len(live)==f.k:
                    H+=1
                    for v in live:w[v]=w.get(v,0)+1
        active.append(sets)
        charges.append(w)
    mandatory={v for v,z in enumerate(d['penalty']) if z}
    assert f.m==sum(1<<v for v in mandatory)
    assert (f.l,f.r)==tuple(sum(1<<v for v in w) for w in charges)
    def possibilities(span,w):
        def extend(candidates,taken,weight):
            yield taken,weight
            while candidates:
                v=candidates.pop()
                if not any(v in live and live.intersection(bits(taken)) for live in span):
                    yield from extend(candidates[:],taken|(1<<v),weight+w[v])
        return list(extend(sorted(w),0,0))
    def matrix(span,w):
        allrows=possibilities(span,w)
        blocks={v:sum(1<<u for u in w if v!=u and any(v in s and u in s for s in span)) for v in range(83)}
        return allrows,blocks
    ms=[matrix(span,w) for span,w in zip(active,charges)]
    graph0=graph(f.x)[0]
    groups={tuple(sorted(q)) for c in maximal(graph0) for n in range(len(c)+1) for q in itertools.combinations(c,n)}
    checked=set()
    for c in groups:
        mask=sum(1<<v for v in c)
        budget=H-sum(b-d['penalty'][v] for v in c)
        plans=[]
        for (candidates,blocks),full in zip(ms,[f.l,f.r]):
            forbidden=f.m&~mask
            for v in c:forbidden|=blocks[v]
            forced=full&mask
            plans.append([(q,z) for q,z in candidates if not q&forbidden and q&forced==forced])
        for x,i in plans[0]:
            for y,j in plans[1]:
                if i+j==budget:checked.add((mask,x,y))
    assert checked==set(f.rows) and len(checked)==len(f.rows)

def audit(frame):
    f=Family(frame)
    check_rows(f)
    d=json.loads((OUT/f'{frame}_joint.json').read_text())
    upper=d['allocation']
    r=replay_tables(f.x,upper)
    assert r==83-len(json.loads((OUT/(frame+'_flex.json')).read_text())['fixed'])
    parts=upper['partition']
    assert sorted(i for m in parts for i in bits(m))==list(range(9))
    for m in parts:
        for v in range(83):
            assert len({upper['tables'][i][str(v)] for i in bits(m) if str(v) in upper['tables'][i]})<=1
    bans={tuple(map(int,key.split(','))):v for key,v in d['bans'].items()}
    for part,w in bans.items():
        assert all(m in f.groups for m in part) and len(set(i for m in part for i in bits(m)))==sum(map(size,part))
        assert f.verify(part,w)==independent_check(f,part,w)>0
    survivors=Counter(map(len,valid(options(f.groups),bans)))
    assert min(survivors)<=len(parts)
    print(frame,'rows',len(f.rows),'bans',len(bans),'survivors',survivors,'bounds',min(survivors),len(parts))

if __name__=='__main__':
    for frame in ['body','payload']:audit(frame)
