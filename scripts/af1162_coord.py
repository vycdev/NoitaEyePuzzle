"""Exact period-free affine-coordinate puzzle condition, not a decoder."""
from af1162_common import *
def verify(maps,coordinates,actions,n=83):
    assert len(coordinates)==n and sorted(coordinates)==list(range(n))
    assert len(actions)==len(maps)
    return all(1<=a<n and 0<=b<n and all(coordinates[v]==(a*coordinates[u]+b)%n for u,v in edges) for edges,(a,b) in zip(maps,actions))
def solve(spec):
    from ortools.sat.python import cp_model as cp
    n=spec.get('n',83)
    if 'maps' in spec:maps=spec['maps']
    else:
        from af1162_nulls import independent_detect
        hits=independent_detect(spec['ciphertext']);maps=[h['arrows'] for h in hits]
    m=cp.CpModel();X=[m.NewIntVar(0,n-1,f'X{g}') for g in range(n)];m.AddAllDifferent(X)
    moved=next(((u,v) for edges in maps for u,v in edges if u!=v),None)
    anchors=moved or (0,1);m.Add(X[anchors[0]]==0);m.Add(X[anchors[1]]==1)
    acts=[]
    for j,edges in enumerate(maps):
        a=m.NewIntVar(1,n-1,f'a{j}');b=m.NewIntVar(0,n-1,f'b{j}');acts.append((a,b))
        for k,(u,v) in enumerate(edges):
            z=m.NewIntVar(0,(n-1)**2,f'z{j}_{k}');m.AddMultiplicationEquality(z,[a,X[u]]);m.AddModuloEquality(X[v],z+b,n)
    s=cp.CpSolver();s.parameters.num_search_workers=1;s.parameters.max_time_in_seconds=spec.get('seconds',600)
    status=s.Solve(m)
    if status==cp.INFEASIBLE:return dict(status='UNSAT',complete=True)
    if status not in (cp.FEASIBLE,cp.OPTIMAL):return dict(status='CAPPED',complete=False)
    x=[s.Value(v) for v in X];aa=[[s.Value(a),s.Value(b)] for a,b in acts];assert verify(maps,x,aa,n)
    return dict(status='SAT',coordinates=x,actions=aa,complete=True,exact_replay=True,plaintext=None)
if __name__=='__main__':
    spec=read(sys.argv[1]);write(sys.argv[2],solve(spec))
