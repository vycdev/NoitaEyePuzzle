"""One internal single-rank move per pair, one clock origin."""
from collections import Counter
import json
from time import perf_counter
from price import OUT, atlas, offsets, shape
from gaps import graph, wheel, verify, merge
from shift import fusion, BASE


def check(s,row,stats):
    w,k=len(s),max(s)+1
    W=offsets(w)
    packed=[sum(W[p][i]*BASE**p for p in range(17)) for i in range(w)]
    disks=[list(wheel(p,w,83)) for p in range(17)]
    records=[dict(distance=0) if t['cost']==0 else None for t in row['cells']]
    for d in range(1,w-2):
        for i in range(1,w-1-d):
            for u,v in ((i,i+d),(i+d,i)):
                order=list(range(w))
                order.insert(u,order.pop(v))
                pairs=list(enumerate(order))
                bits=fusion(s,pairs,packed)
                stats['moves']+=1
                for p,cell in enumerate(row['cells']):
                    if records[p]:
                        continue
                    q=cell['q']
                    edges=[(s[a],k+s[b],W[q][b]-W[p][a]) for a,b in pairs]
                    sol=graph(edges,k,83,stats)
                    assert bool(sol)==bool(bits>>(17*p+q)&1)==merge(edges,k,83)
                    if sol:
                        x,y=verify(s,k,disks[p],disks[q],sol,pairs)
                        z=x.copy()
                        z.insert(v,z.pop(u))
                        assert z==y
                        z.insert(u,z.pop(v))
                        assert z==x
                        records[p]=dict(distance=d,u=u,v=v,sites=sol)
    return records


def main():
    start=perf_counter()
    fixed=json.loads((OUT/'prices.json').read_text())
    shift=json.loads((OUT/'shift.json').read_text())
    moves=json.loads((OUT/'moves.json').read_text())
    legs=iter(atlas())
    stats=Counter()
    data={}
    for row in fixed:
        pid,m,a,x=next(legs)
        _,n,b,y=next(legs)
        assert pid==row['id']
        table=check(shape(x),row,stats)
        for p,r in enumerate(table):
            gap=shift[pid]['answers'][1][17*p+(p+b-a)%17]
            if r:
                assert gap and gap[0]<=r['distance']
            if pid in ('P03','P09','P18'):
                assert moves[pid]['moving'][p][:3]==[r['distance'],r['u'],r['v']]
        data[pid]=table
    for name,budget in [('move',0),('either',2)]:
        profile=[]
        for h in range(17):
            distances=[]
            for row in fixed:
                p=(h+row['starts'][0])%17
                cell=data[row['id']][p]
                distances.append(0 if row['cells'][p]['cost']<=budget else cell['distance'] if cell else 99)
            profile.append([max(distances),sum(0<d<99 for d in distances),h,distances])
        data[name]=profile
        print(name,min(profile),[z[0] for z in profile])
    data.update(stats=stats,seconds=perf_counter()-start)
    print(stats,data['seconds'])
    (OUT/'common.json').write_text(json.dumps(data,separators=(',',':'))+'\n')


if __name__=='__main__':
    main()
