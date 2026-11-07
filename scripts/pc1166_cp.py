"""Exact CP-SAT completion/fallback for the named-rank puzzle constraints."""
from pc1166_model import *
if __name__=='__main__':
    from ortools.sat.python import cp_model as cp
    inp,out,secs=sys.argv[1:];x=read(inp);d=x['design'];ct=x['ciphertext'];tick=time.monotonic();m,K,B,AA=build(d,x['bank_rung'],ct)
    if x.get('dials') is not None:
        for v,k in zip(K,x['dials']):m.Add(v==k)
    if x.get('crib') is not None:
        for vs,ps in zip(AA,x['crib']):
            for v,a in zip(vs,ps):
                if a>=0:m.Add(v==a)
    s=cp.CpSolver();s.parameters.num_search_workers=1;s.parameters.random_seed=1166;s.parameters.max_memory_in_mb=5500;s.parameters.max_time_in_seconds=max(.01,float(secs)-(time.monotonic()-tick));st=s.Solve(m)
    o=dict(status='SAT' if st in [cp.OPTIMAL,cp.FEASIBLE] else 'UNSAT' if st==cp.INFEASIBLE else 'CAPPED',solver='CP-SAT exact completion',seconds=time.monotonic()-tick,cp_status=s.StatusName(st),branches=s.NumBranches(),conflicts=s.NumConflicts(),peak_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    if o['status']=='SAT':
        o['key']=dict(bank=[s.Value(v) for v in B],dials=[s.Value(v) for v in K]);o['plaintext']=[[s.Value(v) for v in row] for row in AA];assert legal_key(d,x['bank_rung'],o['key']) and literal(d,o['key'],o['plaintext'])==ct
    write(out,o)
