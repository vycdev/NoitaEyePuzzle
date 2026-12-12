"""Find small sets of repeated sign pairs sufficient for a contradiction."""
from itertools import combinations
from time import monotonic
import z3
from screen import OUT, eyes, repeats, json


def core(t,unordered):
    n=len(t)
    sort=z3.DeclareSort('Site')
    x=z3.Consts(' '.join(f'p{i}' for i in range(n+1)),sort)
    signed=unordered=='signed'
    mate=z3.Function('mate',sort,sort)
    rev=[mate(a) for a in x] if signed else x
    solver=z3.SolverFor('QF_UF')
    if signed:
        solver.add([mate(mate(a))==a for a in x])
    def pair(i,j):
        a=z3.And(x[i]==x[j],x[i+1]==x[j+1])
        return z3.Or(a,z3.And(x[i]==rev[j+1],x[i+1]==rev[j])) if unordered else a
    prev={a:{t[i-1] if i else None for i,v in enumerate(t) if v==a} for a in set(t)}
    # Exact same-sign premise on selected links, all forbidden collisions.
    for i,j in combinations(range(n),2):
        a,b=t[i],t[j]
        if a!=b and prev[a]!={b} and prev[b]!={a}:
            solver.add(z3.Not(pair(i,j)))
    ids={}
    for i,j in repeats(t):
        switch=z3.Bool(f'r{i}_{j}')
        ids[switch]=(i,j)
        solver.add(z3.Implies(switch,pair(i,j)))
    if solver.check(*ids)!=z3.unsat:
        return None
    left=list(solver.unsat_core())
    for sw in list(left):
        trial=[s for s in left if not s.eq(sw)]
        if solver.check(*trial)==z3.unsat:
            left=list(solver.unsat_core())
    return sorted(ids[s] for s in left)


if __name__=='__main__':
    start=monotonic()
    report={}
    for u in (False,True):
        records=[]
        for i,t in enumerate(eyes()):
            links=core(t,u)
            print(u,i,len(links) if links else None,flush=True)
            records.append(links)
        report['OU'[u]]=records
    report['seconds']=monotonic()-start
    (OUT/'links.json').write_text(json.dumps(report)+'\n')
