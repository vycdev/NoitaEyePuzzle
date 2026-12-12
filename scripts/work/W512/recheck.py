"""Recompute shift minima and check component thresholds without symbolic lanes."""
from time import perf_counter
from itertools import product
from collections import Counter
import json
from price import OUT, atlas, shape
from gaps import merge, wheel


def joint(group,rows,mat,distinct,bound):
    # Join edges, first intersecting relations with identical endpoints.
    tables={}
    for row in rows:
        u,v=row['bodies']
        if u not in group:
            continue
        a,b=row['starts']
        t=mat[row['id']]
        valid={((p-a)%17,(q-b)%17) for p,q in product(range(17),repeat=2)
               if t[p*17+q] and t[p*17+q][0]<=bound and (not distinct or p!=q)}
        key=(u,v)
        tables[key]=tables.get(key,valid)&valid
    partial=[{}]
    for (u,v),table in sorted(tables.items(),key=lambda z:len(z[1])):
        partial=[{**h,u:x,v:y} for h in partial for x,y in table
                 if h.get(u,x)==x and h.get(v,y)==y]
    return len(partial)


def main():
    start=perf_counter()
    rows=json.loads((OUT/'prices.json').read_text())
    shift=json.loads((OUT/'shift.json').read_text())
    original=json.loads((OUT/'resets.json').read_text())['pairs']
    legs=iter(atlas())
    stats=Counter()
    for row in rows:
        pid,m,a,x=next(legs)
        _,n,b,y=next(legs)
        s=shape(x)
        k,w=len(set(s)),len(s)
        W=[[r.index(0) for r in wheel(p,w,83)] for p in range(17)]
        answers=shift[pid]['answers']
        assert pid==row['id']
        for p,q in product(range(17),repeat=2):
            z=p*17+q
            if original[pid]['origin_costs'][(p-a)%17][(q-b)%17]<=2:
                assert all(t[z]==[0] for t in answers)
                continue
            best=[None,None]
            for d in range(1,w):
                if best[1] and best[0]:
                    break
                for i in range(w-d):
                    for u,v in [(i,i+d),(i+d,i)]:
                        inside=i>0 and i+d<w-1
                        if best[int(inside)]:
                            continue
                        edges=[]
                        for rank in range(w-1):
                            l=rank+(rank>=u)
                            r=rank+(rank>=v)
                            edges.append((s[l],s[r]+k,W[p][l]-W[q][r]))
                        stats['merge_tests']+=1
                        if merge(edges,k,83):
                            if best[0] is None:
                                best[0]=[d,u,v]
                            if inside:
                                best[1]=[d,u,v]
            assert best==[t[z] for t in answers],(pid,p,q,best)
            stats['cells']+=1
        print(pid,round(perf_counter()-start,2),flush=True)
    for h,profile in enumerate(shift['profiles']):
        mat={r['id']:shift[r['id']]['answers'][h] for r in rows}
        for name,counts in profile.items():
            if name=='common':
                for origin in range(17):
                    worst=0
                    for row in rows:
                        p,q=[(origin+x)%17 for x in row['starts']]
                        t=mat[row['id']][p*17+q]
                        worst=max(worst,t[0] if t else 99)
                    assert worst==counts[origin]
                continue
            for distinct,hist in enumerate(counts):
                threshold=min(map(int,hist))
                for b in [threshold-1,threshold]:
                    assert joint(name.split(','),rows,mat,distinct,b)==sum(n for i,n in hist.items() if int(i)<=b)
                    stats['joins']+=1
    stats['seconds']=perf_counter()-start
    print(stats)
    (OUT/'recheck.json').write_text(json.dumps(stats)+'\n')


if __name__=='__main__':
    main()
