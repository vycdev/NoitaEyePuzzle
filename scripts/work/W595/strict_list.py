"""List all optimal covers explicitly with Algorithm X and replay their inventories."""
from verify import *
from rosters import names

def enumerate_all():
    start=time.monotonic()
    data=load('independent')['rosters']['solutions']
    price=load('price_groups')
    strict=menu(physical_bodies(),True,tickets=1)
    covers=[]
    visits=0
    b=csv_bodies()
    for r in sorted(set(tuple(d['roster']) for d in data)):
        avail=set(range(83))-set(r)
        budget=24*price['maximum']-sum(price['weights'][i] for i in avail)
        columns=[]
        for c in strict:
            row=frozenset(labels(c))
            if row<=avail and price['maximum']-sum(price['weights'][x] for x in row)<=budget:
                columns.append(row)
        incident={a:{i for i,row in enumerate(columns) if a in row} for a in avail}
        def go(left,ids,selected):
            nonlocal visits
            visits+=1
            if not left:
                if len(selected)==24:yield sorted(selected)
                return
            if len(left)>5*(24-len(selected)):return
            x=min(left,key=lambda a:len(incident[a]&ids))
            for j in sorted(incident[x]&ids):
                item=columns[j]
                more=ids.difference(*(incident[a] for a in item))
                yield from go(left-item,more,selected+[sorted(item)])
        assignments=list(go(avail,set(range(len(columns))),[]))
        for d in data:
            if tuple(d['roster'])!=r:continue
            for ss in assignments:
                rows=ss+sorted(d['groups'])
                verify(b,rows,True)
                assert all(pads(w,row,True,1) for w in b for row in ss)
                assert all(not all(pads(w,row,True,1) for w in b) for row in d['groups'])
                covers.append(rows)
    assert len({tuple(sorted(map(tuple,w))) for w in covers})==len(covers)
    counts=Counter(tuple(row) for w in covers for row in w)
    pairs=Counter(p for w in covers for row in w for p in combinations(row,2))
    for name in ('strict_count','strict_reverse'):
        a=load(name)
        assert len(covers)==a['total'] and counts=={tuple(r):n for r,n in a['support']}
        assert sorted([list(p) for p,n in pairs.items() if n==len(covers)])==a['forced_pairs']
        assert len(pairs)==a['possible_pairs']
    save('strict_list',dict(covers=covers,nodes=visits,seconds=time.monotonic()-start))
    print(len(covers),visits)
if __name__=='__main__':enumerate_all()
