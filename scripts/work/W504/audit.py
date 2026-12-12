"""Reconcile all cross-panel groups and shifted synthetic hits."""
from power import *
from itertools import product


def groups(rows,starts,w,minimum):
    table=defaultdict(list)
    for i,s in starts:
        x=rows[i][s:s+w]
        if w-len(set(x))>=5:
            table[code(x)].append((i,s))
    return [(key,hits) for key,hits in table.items() if score(hits,w)[0]>=minimum]


def main():
    start=time.perf_counter()
    rows,atlas,m=inputs()
    result={}
    for w in W:
        pos=places(rows,m[0],w)
        result[w]=[describe(rows,atlas,m[0],(score(hits,w),key,hits,{}),w,len(pos))
                   for key,hits in groups(rows,pos,w,2)]
        print(w,[(rec['score'],list(rec['legs']),all(rec['pairs'].values())) for rec in result[w]])
    starts={w:places(rows,m[1],w) for w in W}
    eligible=defaultdict(list)
    for i,s in starts[24]:
        eligible[i].append(s)
    calls={}
    for k in range(256):
        x,plants,roles,v=packet(rows,m[1],eligible,4,'single',k,True)
        tie=[j for j,y in enumerate(roles) if y==v]
        for w,pos in starts.items():
            for key,hits in groups(x,pos,w,4):
                leg=defaultdict(list)
                for i,s in hits:
                    leg[i].append(s)
                for choice in combinations(leg,4):
                    for loc in product(*(leg[i] for i in choice)):
                        words=[x[i][s:s+w] for i,s in zip(choice,loc)]
                        assert all(bij(a,b) for a,b in combinations(words,2))
                        delta=[s-plants[i][0] if i in plants else None for i,s in zip(choice,loc)]
                        t=delta[0]
                        aligned=t is not None and len(set(delta))==1
                        explains=aligned and t<24 and t+w>0 and not set(tie)<=set(range(t,t+w))
                        calls.setdefault(k,[]).append([w,delta,tie,explains])
    assert len(calls)==44
    result.update(calls=calls,explained=sum(any(t[-1] for t in vs) for vs in calls.values()),
                  unrelated=sum(not t[-1] for vs in calls.values() for t in vs),
                  seconds=time.perf_counter()-start)
    print(result['explained'],result['unrelated'],result['seconds'])
    (OUT/'audit.json').write_text(json.dumps(result,indent=1)+'\n')


if __name__=='__main__':
    main()
