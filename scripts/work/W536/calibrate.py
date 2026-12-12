"""Resolution repair only. Check unchanged Eye draws against the original."""
from robust import *
from pathlib import Path

if __name__=='__main__':
    start=perf_counter()
    x,holes,values=load()
    edges=graph(values)
    src=json.loads((OUT/'robust.json').read_text())
    res={}
    for arm in ['positive','negative']:
        rows=[]
        for c,r in enumerate(src[arm]):
            y,_=plant(x,holes,edges,arm,c)
            # Same seeds as analyze, extend to 999.
            row=analyze(y,holes,edges,arm,c,draws=999)
            assert row['obs']==r['obs']
            rows.append(row)
        res[arm]=rows
        print(arm,list(map(sum,zip(*(r['hit'] for r in rows)))),flush=True)
    for arm in ['eye','positive','negative']:
        rows=[src[arm]] if arm=='eye' else src[arm]
        counts=[0,0]
        for r in rows:
            adj=holm(r['p'][:4])
            for i in [0,2]:
                counts[i//2]+=min(r['obs'][i:i+2])>0 and max(adj[i:i+2])<=.05
        res[arm+'_four']=counts
    res['seconds']=perf_counter()-start
    print(res['seconds'],res['positive_four'],res['negative_four'])
    (OUT/'calibrate.json').write_text(json.dumps(res)+'\n')
