"""Capacity only. Never select a split for testing."""
from itertools import combinations
from exact import load,options,ratio,F
from bounds import inputs,bounds
from screen import OUT,time,math,json

def exact_bounds(P,d):
    result=[F(1)]*7
    for m in set().union(*(set(p.values()) for p in P[6:])):
        opts=[options([p],d,m) for p in P[6:]]
        best=[F(0)]*7
        for tr in options(P[:6],d,m):
            a,b,c=[max(ratio(tr,t) for t in items) for items in opts]
            best=list(map(max,best,[a,b,c,a*b,b*c,a*c,a*b*c]))
        result=[x*y for x,y in zip(result,best)]
    return result

if __name__=='__main__':
    start=time.monotonic()
    P=load()
    chart,runs=inputs()
    rows=[]
    for held in combinations(range(9),3):
        order=[j for j in range(9) if j not in held]+list(held)
        R=[(order.index(j),a,w) for j,a,w in runs]
        row=dict(held=held,cells=[])
        for d in range(3):
            u=exact_bounds([P[j] for j in order],d)
            s=list(map(math.log,u))
            v=list(map(sum,zip(*bounds(chart,R,d).values())))
            assert all(abs(x-y)<1e-10 for x,y in zip(v,s[:3]+[s[-1]]))
            row['cells'].append(dict(log_bounds=s,blocked=min(u)<=1,certificate=str(min(u))))
        rows.append(row)
    for d in range(3):
        print(d,sum(r['cells'][d]['blocked'] for r in rows))
    print('all',sum(all(c['blocked'] for c in r['cells']) for r in rows))
    (OUT/'splits.json').write_text(json.dumps(dict(rows=rows,seconds=time.monotonic()-start))+'\n')
