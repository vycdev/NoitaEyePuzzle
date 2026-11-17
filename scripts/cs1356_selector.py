"""Input-only exact counterfactual/support-cover blank selector for puzzle refills."""
from cs1356_common import *
from scipy.optimize import linear_sum_assignment
from ortools.sat.python import cp_model

def observations(p,key):
    n=p['n'];T=key['T'];q=key['q'];iq=inverse(q);C=np.zeros((n,n),dtype=np.int64);obs=[]
    freq=collections.Counter();cells=[collections.Counter() for _ in T];goodcells=[collections.Counter() for _ in T]
    for b,(cr,ct) in enumerate(zip(p['crib'],p['ciphertext'])):
        seq=[]
        for t,(x,y) in enumerate(zip(cr,ct)):
            if x is None:break
            r=p['readers'][x];deps=[]
            for v in reversed(seq):deps.append((v,r));r=(T[v][r]+1)%n
            matched=q[r]==y;C[r,y]+=1
            for v,s in set(deps):cells[v][s]+=1;goodcells[v][s]+=matched
            obs.append(dict(body=b,position=t,letter=x,origin=r,target_origin=iq[y],matched=matched,rows=sorted({v for v,s in deps if v}),cells=deps))
            freq[x]+=1;seq.append(x)
    return C,obs,freq,cells,goodcells

def confidence_input(p,key,path):
    lines=[f'{p["n"]} {p["a"]} {len(p["crib"])}',' '.join(map(str,p['readers'])),' '.join(map(str,key['q']))]
    lines.extend(' '.join(map(str,r)) for r in key['T'])
    for cr,ct in zip(p['crib'],p['ciphertext']):
        known=next((i for i,x in enumerate(cr) if x is None),len(cr));lines.append(' '.join(map(str,[known,*cr[:known],*ct[:known]])))
    path.write_text('\n'.join(lines)+'\n')

def exact_block(p,out,conf,sizes=(16,13)):
    key=out['key'];C,obs,freq,cells,goodcells=observations(p,key);n=p['n'];a=p['a'];q=key['q']
    assert conf['status']=='EXHAUSTIVE' and conf['baseline_hits']==sum(o['matched'] for o in obs)
    # Frozen largest demonstrated total blank block is16rows+13names (29 units).
    #19rows+9names is retained as a separate demonstrated envelope for diagnostics,
    # never silently combined into an untested19+13 blank block.
    kb,kn=sizes
    model=cp_model.CpModel();B=[model.new_bool_var(f'row_{x}') for x in range(a)];N=[model.new_bool_var(f'name_{r}') for r in range(n)];model.add(B[0]==0);model.add(sum(B)==kb);model.add(sum(N)==kn)
    # Every violated prefix equality must change a row on its exact backward
    # path, or both currently mismatched name slots. This is an exact necessary
    # support cover; it does not claim that satisfying the cover completes a key.
    clauses=set()
    for o in obs:
        if o['matched']:continue
        for r in (o['origin'],o['target_origin']):
            clause=tuple(o['rows'])+(a+r,);clauses.add(clause);model.add(sum([B[x] for x in o['rows']]+[N[r]])>=1)
    # Exact best whole-row counterfactual prefix gain; tie-break by low current
    # correct-path cell support. Naming uses exact maximum-weight assignment
    # regret plus low direct matched-prefix support. No language score enters.
    gain={r['letter']:r['best_other_hits']-conf['baseline_hits'] for r in conf['rows']}
    W=C*(n+1);W[np.arange(n),q]+=1;rr,cc=linear_sum_assignment(W,maximize=True);opt=int(C[rr,cc].sum())
    naming=[]
    for r in range(n):
        rows=[i for i in range(n) if i!=r];cols=[j for j in range(n) if j!=q[r]];ii,jj=linear_sum_assignment(C[np.ix_(rows,cols)],maximize=True)
        fixed=int(C[r,q[r]]+C[np.ix_(rows,cols)][ii,jj].sum());naming.append(dict(origin=r,support=int(C[r,q[r]]),assignment_regret=opt-fixed,total_observations=int(C[r].sum())))
    row_support={x:sum(goodcells[x].values()) for x in range(1,a)}
    # Integer scores have a documented scale, with lexicographic tie-breaking
    # resolved by a second exact optimization under the fixed optimum.
    rv={x:100000*gain[x]+100000//(1+row_support[x]) for x in range(1,a)}
    nv={r:100000*naming[r]['assignment_regret']+100000//(1+naming[r]['support']) for r in range(n)}
    objective=sum(rv[x]*B[x] for x in range(1,a))+sum(nv[r]*N[r] for r in range(n));model.maximize(objective)
    solver=cp_model.CpSolver();solver.parameters.num_search_workers=1;solver.parameters.max_time_in_seconds=10;solver.parameters.random_seed=1356
    status=solver.solve(model);assert status==cp_model.OPTIMAL,('SELECTOR_NOT_EXACT',solver.status_name(status))
    optimum=int(round(solver.objective_value));bound=solver.best_objective_bound;model.add(objective==optimum)
    # Select lexicographically first optimal indicator vector, with lower IDs
    # preferred blank. At most55feasibility decisions, each single-threaded.
    model.clear_objective()
    for var in B[1:]+N:
        model.clear_assumptions();model.add_assumption(var);st=solver.solve(model)
        assert st in (cp_model.OPTIMAL,cp_model.INFEASIBLE),('TIEBREAK_CAPPED',solver.status_name(st))
        model.clear_assumptions();model.add(var==int(st==cp_model.OPTIMAL))
    st=solver.solve(model);assert st==cp_model.OPTIMAL
    bs=[x for x in range(1,a) if solver.value(B[x])];ns=[r for r in range(n) if solver.value(N[r])]
    for o in obs:
        if not o['matched']:assert set(bs)&set(o['rows']) or {o['origin'],o['target_origin']}<=set(ns)
    return dict(B=bs,N=ns,blank_rows=kb,blank_names=kn,exact_status='OPTIMAL',objective=optimum,best_bound=bound,conflict_clauses=len(clauses),prefix_matches=conf['baseline_hits'],prefix_conflicts=len(obs)-conf['baseline_hits'],row_scores=[dict(letter=x,gain=gain[x],matched_path_cell_support=row_support[x],known_uses=freq[x],path_cells=len(cells[x]),score=rv[x]) for x in range(1,a)],name_scores=[dict(v,score=nv[v['origin']]) for v in naming],assignment_prefix_optimum=opt,assignment_names=list(map(int,cc)),limit='Exact single-row counterfactual and optimal necessary-path support cover, not a sufficient full-prefix key completion or original-key identifiability proof.')

def v2_control(p,out,seed):
    rng=random.Random(seed)
    for i in range(7):bs,ns=block(p,out,rng,i)
    assert len(bs)==12
    return dict(B=bs,N=ns,iteration=6,rule='first ranked12rowblock; uncapped original name closure')

def run_one(config_path):
    cfg=read(config_path);p=read(ROOT/cfg['packet']);out=read(ROOT/cfg['state']);dest=G/'outputs'/(cfg['tag']+'_CONFIDENCE.json');src=G/'inputs'/(cfg['tag']+'_CONFIDENCE.txt');confidence_input(p,out['key'],src)
    assert timed([G/'confidence',src,dest],cfg['tag']+'_confidence',240)==0
    conf=read(dest);selected=exact_block(p,out,conf);selected.update(tag=cfg['tag'],confidence=pin(dest),v2_control=v2_control(p,out,cfg['seed']),packet=pin(ROOT/cfg['packet']),state=pin(ROOT/cfg['state']))
    write(G/'outputs'/(cfg['tag']+'_SELECTED.json'),selected);print(json.dumps(dict(tag=cfg['tag'],B=selected['B'],N=selected['N'],baseline=conf['baseline_hits'],single_row_gains=[v['gain'] for v in selected['row_scores']])),flush=True)

if __name__=='__main__':run_one(sys.argv[1])
