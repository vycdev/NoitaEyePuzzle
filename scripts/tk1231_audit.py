"""Scalar replay of chart completion witnesses; no Eye or parent read."""
from tk1231_closure import *
def replay_assignment(obs,ws,V,assignment,n=83):
    for row in assignment.values():assert sorted(row)==list(range(n))
    checks=0
    for j,lo,hi in runs(ws,V):
        w=ws[j]
        for t in range(lo,hi+1):
            A=assignment[f"{w['i']},{w['start']+t}"];B=assignment[f"{w['j']},{w['other_start']+t}"]
            for g,h in obs[j][lo:hi]:assert A[g]==B[h];checks+=1
    return checks
def synthetic_witnesses():
    clock('synthetic_chart_witness_replay',True);rows=[]
    old=read(ROOT/'results/tknear_1229_20261109/PILOT1229.json')['rows']
    for r in read(R/'REPLAY1231.json')['rows']:
        if r['old_status']=='OPTIMAL' or not r['resolved']:continue
        q=next(x for x in old if r['tag']==f"prior_{x['pool']}_{x['language']}_{x['count']}_{x['i']}");obs=read(ROOT/q['input']['path'])['obs'];rr=read(G/f"outputs/{r['tag']}.json");a=audit(obs,rr['V'],need_witness=True,deadline=time.monotonic()+80);assert 'assignment' in a;checks=replay_assignment(obs,W,rr['V'],a['assignment']);wp=G/f"outputs/{r['tag']}_witness.json";write(wp,a);rows.append(dict(tag=r['tag'],minimum=rr['k_min'],checks=checks,witness=pin(wp),completion=a['completion']))
    dump('CHART_REPLAY1231',dict(status='PASS',prior_unknown_witnesses=rows,Eye_parent_bytes_read=0))
if __name__=='__main__':synthetic_witnesses()

def sat_completion_controls():
    clock('SAT_completion_controls',True);rows=[]
    graphs=[(2,3,[(0,1),(1,2),(0,2)]),(3,4,list(itertools.combinations(range(4),2))),(3,3,list(itertools.combinations(range(3),2)))]
    for i in range(9):
        rng=random.Random(4231009000+i);graphs.append((3,6,[e for e in itertools.combinations(range(6),2) if rng.random()<.6]))
    for i,(n,v,es) in enumerate(graphs):
        expected=any(all(p[a]!=p[b] for a,b in es) for p in itertools.product(range(n),repeat=v));cc=[((0,j),set(),list(e)) for j,e in enumerate(es)];colors,stats=completion(set(range(v)),cc,n,time.monotonic()+10);assert (colors is not None)==expected
        if colors:assert all(colors[a]!=colors[b] for a,b in es)
        rows.append(dict(case=i,n=n,vertices=v,edges=len(es),colorable=expected,method=stats['method']))
    dump('SAT_CONTROLS1231',dict(status='PASS',cases=len(rows),rows=rows,scope='Independent literal enumeration of every color assignment, including SAT fallback UNSAT cases. No Eye or parent.'))
