"""Exact modular maximum-consensus model for supplied practice letters.

The timed CP-SAT search reports a feasible lower bound and a certified upper
bound. Only OPTIMAL means that maximum consensus was proved.
"""
from sy1273_common import *
import numpy as np
from scipy.optimize import linear_sum_assignment
from ortools.sat.python import cp_model

def observations(p):
    return [(a,y,t%p.get('n',83),t) for text,ct in zip(p['crib'],p['ciphertext'])
            for t,(a,y) in enumerate(zip(text,ct)) if a is not None]

def score(obs,pi,o,n):
    return int(sum((pi[y]-o[a]-t)%n==0 for a,y,t,d in obs))

def initialise(p,seconds=8):
    n=p.get('n',83); a=p.get('a',27); obs=observations(p)
    rs=rules().banks(n,a); rng=np.random.default_rng(1273); start=time.monotonic()
    best=None; rounds=0
    # Bank offsets are a legal prior, never supplied planted names.
    for restart in range(128):
        o=np.array(rs if restart==0 else rng.choice(n,a,replace=False))
        previous=None
        for it in range(40):
            votes=np.zeros((n,n),dtype=np.int64)
            for x,y,t,d in obs:votes[y,(o[x]+t)%n]+=1
            pi=linear_sum_assignment(-votes)[1]
            ov=np.zeros((a,n),dtype=np.int64)
            for x,y,t,d in obs:ov[x,(pi[y]-t)%n]+=1
            o=linear_sum_assignment(-ov)[1]
            value=score(obs,pi,o,n); rounds+=1
            if best is None or value>best[0]:best=(value,pi.copy(),o.copy())
            state=(tuple(pi),tuple(o))
            if state==previous:break
            previous=state
        if time.monotonic()-start>=seconds:break
    value,pi,o=best; shift=int(pi[0]);pi=(pi-shift)%n;o=(o-shift)%n
    return pi.tolist(),o.tolist(),dict(score=value,rounds=rounds,seconds=time.monotonic()-start)

def solve(p,seconds=120,init_seconds=8,enumerate_optima=False):
    tick=time.monotonic();n=p.get('n',83);a=p.get('a',27);obs=observations(p)
    pi0,o0,boot=initialise(p,init_seconds)
    m=cp_model.CpModel();pi=[m.NewIntVar(0,n-1,f'p{y}') for y in range(n)]
    o=[m.NewIntVar(0,n-1,f'o{x}') for x in range(a)]
    m.AddAllDifferent(pi);m.AddAllDifferent(o);m.Add(pi[0]==0)
    grouped=collections.Counter((x,y,t) for x,y,t,d in obs);diff={};terms=[]
    for (x,y,t),count in sorted(grouped.items()):
        if (x,y) not in diff:
            z=m.NewIntVar(0,n-1,f'd{x}_{y}')
            m.AddModuloEquality(z,pi[y]-o[x]+n,n);diff[x,y]=z
        b=m.NewBoolVar(f'b{x}_{y}_{t}')
        m.Add(diff[x,y]==t).OnlyEnforceIf(b)
        m.Add(diff[x,y]!=t).OnlyEnforceIf(b.Not());terms.append(count*b)
    total=sum(terms);m.Maximize(total)
    for v,z in zip(pi,pi0):m.AddHint(v,z)
    for v,z in zip(o,o0):m.AddHint(v,z)
    m.Add(total>=boot['score'])
    s=cp_model.CpSolver();s.parameters.num_search_workers=1
    s.parameters.random_seed=1273;s.parameters.max_time_in_seconds=max(.01,seconds-(time.monotonic()-tick)-1)
    status=s.Solve(m);label=s.StatusName(status)
    if status in (cp_model.FEASIBLE,cp_model.OPTIMAL):
        pp=[s.Value(v) for v in pi];oo=[s.Value(v) for v in o]
    else:pp,oo=pi0,o0
    value=score(obs,pp,oo,n)
    out=dict(status=label,pi=pp,offsets=oo,score=value,observations=len(obs),
             objective=s.ObjectiveValue() if status in (cp_model.FEASIBLE,cp_model.OPTIMAL) else None,
             upper_bound=s.BestObjectiveBound(),bootstrap=boot,seconds=time.monotonic()-tick,
             conflicts=s.NumConflicts(),branches=s.NumBranches(),gauge='pi[0]=0',
             exact_model=True,optimum_proved=status==cp_model.OPTIMAL)
    if enumerate_optima:
        assert status==cp_model.OPTIMAL
        m.ClearObjective();m.Add(total==value);found=set()
        class All(cp_model.CpSolverSolutionCallback):
            def on_solution_callback(self):
                found.add((tuple(self.Value(v) for v in pi),tuple(self.Value(v) for v in o)))
        e=cp_model.CpSolver();e.parameters.num_search_workers=1
        e.parameters.enumerate_all_solutions=True;e.parameters.max_time_in_seconds=60
        est=e.Solve(m,All());assert est==cp_model.OPTIMAL
        out['optimal_set']=[[list(pp),list(oo)] for pp,oo in sorted(found)]
    return out

if __name__=='__main__':
    p=read(sys.argv[1]);out=solve(p,float(sys.argv[3]) if len(sys.argv)>3 else 120)
    write(sys.argv[2],out);print(json.dumps({k:out[k] for k in ('status','score','upper_bound','seconds')}),flush=True)
