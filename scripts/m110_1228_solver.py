"""Exact SAT-style finite puzzle decoder using single-worker CP-SAT.

All complete outputs are legal witnesses; capped searches remain UNKNOWN. No
language objective, source answer or key hint is used by a recovery call.
"""
from m110_1228_root import *
from ortools.sat.python import cp_model
def solve(d,ct,cap,*,known_key=None,known_sigma=None,known_plaintext=None,hint=None):
    tick=time.monotonic();disk('before_exact:'+d['name']);model=cp_model.CpModel()
    nstates=27 if d['kind']=='HEADER' else 9
    key=model.new_int_var_from_domain(cp_model.Domain.from_values(d['keys']),'orientation')
    if known_key is not None:model.add(key==known_key)
    inverse=[model.new_int_var(0,82,f'X{g}') for g in range(83)]
    model.add_all_different(inverse)
    if d['route']=='c':known_sigma=fixed_sigma(d)
    if known_sigma is not None:
        for z,g in enumerate(known_sigma):model.add(inverse[g]==z)
    aa=[];states=[];table_cache={}
    for b,row in enumerate(ct):
        ar=[model.new_int_var(0,26,f'a{b}_{t}') for t in range(len(row))];aa.append(ar)
        st=[model.new_int_var(0,nstates-1,f's{b}_{t}') for t in range(len(row)+1)];states.append(st)
        for t,g in enumerate(row):
            if t in boundaries(d,b):model.add(st[t]==0)
            q=model.new_int_var(0,2,f'q{b}_{t}')
            model.add_allowed_assignments([st[t],q],[(s,context(d,b,t,s)) for s in range(nstates)])
            slot=model.new_int_var(0,80,f'slot{b}_{t}');model.add(slot==3*ar[t]+q)
            idx=model.new_int_var(0,16*83-1,f'idx{b}_{t}');model.add(idx==83*key+slot)
            vals=[z for k in range(16) for z in atlas(d['atlas_index'],k,phase(d,b,t))]
            model.add_element(idx,vals,inverse[g])
            if t+1 not in boundaries(d,b):
                tk=(d['kind'],field(t) if d['kind']=='HEADER' and t<49 else -1,t<49)
                if tk not in table_cache:table_cache[tk]=[(s,a,advance(d,b,t,s,a)) for s in range(nstates) for a in range(27)]
                model.add_allowed_assignments([st[t],ar[t],st[t+1]],table_cache[tk])
        if d['kind']=='FLETCHER':
            su=model.new_int_var(0,26*len(row),'sum'+str(b));model.add(su==sum(ar[:-2]));model.add_modulo_equality(ar[-2],su,27)
            wt=model.new_int_var(0,26*len(row)**2,'weighted'+str(b));model.add(wt==sum((t+1)*a for t,a in enumerate(ar[:-2])));model.add_modulo_equality(ar[-1],wt,27)
    for cl in s3()['classes']:
        b,t=cl[0]
        for c,u in cl[1:]:model.add(aa[b][t]==aa[c][u])
    if known_plaintext is not None:
        for row,given in zip(aa,known_plaintext):
            for a,v in zip(row,given):model.add(a==v)
    if hint is not None:
        for z,g in enumerate(hint['sigma']):model.add_hint(inverse[g],z)
        model.add_hint(key,hint['key'])
        for b,row in enumerate(hint['plaintext']):
            for t,v in enumerate(row):model.add_hint(aa[b][t],v)
    built=time.monotonic()-tick;solver=cp_model.CpSolver()
    solver.parameters.num_search_workers=1
    solver.parameters.max_time_in_seconds=max(.001,cap-built)
    solver.parameters.random_seed=1228
    status=solver.solve(model);elapsed=time.monotonic()-tick
    if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        pt=[[solver.value(v) for v in row] for row in aa];ik=[solver.value(v) for v in inverse];sig=[0]*83
        for g,z in enumerate(ik):sig[z]=g
        k=solver.value(key);again=replay(d,k,sig,pt);assert again==ct
        assert all(len({pt[b][t] for b,t in cl})==1 for cl in s3()['classes'])
        return dict(status='SAT',seconds=elapsed,build_seconds=built,key=k,sigma=sig,plaintext=pt,reencrypts=True,branches=solver.num_branches,conflicts=solver.num_conflicts)
    return dict(status='UNSAT' if status==cp_model.INFEASIBLE else 'UNKNOWN',seconds=elapsed,build_seconds=built,native_status=solver.status_name(status),branches=solver.num_branches,conflicts=solver.num_conflicts)
def main():
    setup();p=Path(sys.argv[1]);out=Path(sys.argv[2]);cap=float(sys.argv[3]);x=read(p);d=x['design'];ct=x.get('ct',x.get('ciphertext'))
    # Necessary exact rejection is valid short-circuiting, never recovery.
    rr=root(d,ct)
    if rr['status']=='REJECTS':ans=dict(status='UNSAT',seconds=rr['seconds'],engine='Exact necessary root certificate',root=rr)
    else:ans=solve(d,ct,cap,known_key=x.get('known_key'),known_sigma=x.get('known_sigma'),known_plaintext=x.get('known_plaintext'))
    write(out,ans);print(ans['status'],ans['seconds'],flush=True)
if __name__=='__main__':main()
