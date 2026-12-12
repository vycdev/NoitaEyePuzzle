"""Diagnose retained partners in sparse controls and draw uniform derangements."""
from joint import analyze
from dose import construct
from screen import OUT,seed,load,graph
from collections import Counter
import time,json

if __name__=='__main__':
    start=time.perf_counter()
    x,holes,values=load()
    edges=graph(values)
    z={tuple(sorted(e)) for group,_ in edges for e in group}
    src=json.loads((OUT/'joint.json').read_text())
    res={}
    for d in [4,8,16,24]:
        rows=[]
        for c in range(24):
            y,neg,r=construct(x,holes,edges,d,c)
            old=src[str(d)][c][1]
            fixed=sum(j==v for (i,j),v in zip(r['pairs'],r['shuffled']))
            def links(shuffled):
                return sum(tuple(sorted((i,v))) in z for (i,j),v in zip(r['pairs'],shuffled))
            rng=seed(f'derange-{d}',c)
            original=[j for i,j in r['pairs']]
            shuffled=original[:]
            while any(i==j for i,j in zip(shuffled,original)):
                rng.shuffle(shuffled)
            for (p,i),v in zip(r['slots'][1],shuffled):
                neg[p][i]=v
            assert all(all(a!=b for a,b in zip(m,m[1:])) for m in neg)
            row=analyze(neg,holes,edges,f'dose-{d}',c)
            rows.append(dict(original_call=old['hit'],fixed=fixed,other_links=links(r['shuffled'])-fixed,
                             fresh_links=links(shuffled),new=row))
        print(d,Counter((r['fixed'],r['other_links']) for r in rows if r['original_call']),
              sum(r['new']['hit'] for r in rows))
        res[d]=rows
    res['seconds']=time.perf_counter()-start
    (OUT/'derange.json').write_text(json.dumps(res)+'\n')
