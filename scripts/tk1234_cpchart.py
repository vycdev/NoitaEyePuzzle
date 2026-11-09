"""One-worker CP-SAT glyph charts for the supplied-action puzzle rung."""
from tk1234_cpsat import *
def run(p,output):
    z=Routes(p,output);m=z.m;n=z.n;a=z.a;ct=p['ciphertext'];T=z.Tfixed;assert T is not None
    if not legal(T,n,a,2) or any(x==y for row in ct for x,y in zip(row,row[1:])):
        write(output,dict(status='UNSAT',reason='PROVED_PRECHECK',keys=[],complete=True,seconds=z.elapsed(),progress={}));return
    extra=[((b,t+i),(c,u+i)) for b,t,c,u,k in p.get('copies',[]) for i in range(k)];histories={}
    for b,row in enumerate(ct):
        for t in range(len(row)):
            h=tuple(row[:t+1])
            if h in histories:extra.append((histories[h],(b,t)))
            else:histories[h]=(b,t)
    groups=union_source([],lengths=list(map(len,ct)),extra=extra);root={p:i for i,g in enumerate(groups) for p in g};known={}
    for b,row in enumerate(p.get('crib',[])):
        for t,x in enumerate(row):
            if x is not None:
                g=root[b,t]
                if g in known and known[g]!=x:m.add(False)
                known[g]=x
    X=[known[i] if i in known else z.var(0,a-1) for i in range(len(groups))];pt=[[X[root[b,t]] for t in range(len(row))] for b,row in enumerate(ct)]
    if z.qfixed is None:D=[z.var() for _ in range(n)];m.add_all_different(D)
    else:D=[z.qfixed.index(i) for i in range(n)]
    paths=[[tuple(row[:t+1]) for t in range(len(row))] for row in ct];children={h[:-1] for row in paths for h in row if len(h)>1};states={():D};done=set();affected=[[(letter,(T[letter][p0]+1)%n) for letter in range(a) if T[letter][p0]!=p0] for p0 in range(n)]
    built=0
    for t in range(max(map(len,ct))):
        for b,row in enumerate(ct):
            if t>=len(row):continue
            h=paths[b][t]
            if h in done:continue
            before=states[h[:-1]];x=pt[b][t];m.add_element(x,[before[r] for r in z.rs],row[t])
            if h in children:
                if isinstance(x,int):after=[before[(v+1)%n] for v in T[x]]
                else:
                    after=[]
                    for p0 in range(n):
                        if not affected[p0]:after.append(before[(p0+1)%n]);continue
                        out=z.var();lits=[]
                        for letter,s in affected[p0]:
                            e=z.eq(x,letter);m.add(out==before[s]).only_enforce_if(e);lits.append(e.negated())
                        m.add(out==before[(p0+1)%n]).only_enforce_if(lits);after.append(out)
                    if p.get('chart_alldiff_stride',0) and (t+1)%p['chart_alldiff_stride']==0:m.add_all_different(after)
                states[h]=after
            done.add(h);built+=1
        if z.elapsed()-z.last>3:z.checkpoint('chart_build')
        if z.elapsed()>p['cap']:
            z.checkpoint('chart_build_cap');write(output,dict(status='CAPPED',reason='CP_CHART_BUILD_CAP',keys=[],complete=False,seconds=z.elapsed(),progress=z.progress));return
    z.checkpoint('chart_search');s=cp_model.CpSolver();s.parameters.num_search_workers=1;s.parameters.max_time_in_seconds=max(.01,p['cap']-z.elapsed());s.parameters.random_seed=p.get('solver_seed',1234);s.parameters.cp_model_presolve=p.get('presolve',True);keys=[]
    def extract_value(value):
        val=lambda x:x if isinstance(x,int) else value(x)
        initial=[val(x) for x in D];key=dict(T=T,q=[initial.index(y) for y in range(n)],plaintext=[[val(x) for x in row] for row in pt]);verify(p,key);return key
    if p.get('enumerate_all',False):
        class Collector(cp_model.CpSolverSolutionCallback):
            def on_solution_callback(self):keys.append(extract_value(self.value))
        s.parameters.enumerate_all_solutions=True;result=s.solve(m,Collector())
    else:result=s.solve(m)
    complete=False
    if result in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        if not p.get('enumerate_all',False):keys.append(extract_value(s.value))
        status='SAT';reason='EXACT_CP_CHART_SCALAR_REPLAY';complete=p.get('enumerate_all',False) and result==cp_model.OPTIMAL
    elif result==cp_model.INFEASIBLE:status='UNSAT';reason='EXACT_CP_CHART_UNSAT';complete=True
    elif result==cp_model.MODEL_INVALID:status='ERROR';reason=s.solution_info()
    else:status='CAPPED';reason='CP_CHART_TIME_LIMIT'
    z.checkpoint('finished');z.progress.update(built_chart_cells=built,conflicts=s.num_conflicts,branches=s.num_branches,solver_seconds=s.wall_time,solver_status=s.status_name(result));out=dict(status=status,reason=reason,complete=complete,keys=keys,seconds=z.elapsed(),progress=z.progress);write(output,out);print(status,round(z.elapsed(),3),'chart',built,flush=True);return out
if __name__=='__main__':run(read(sys.argv[1]),sys.argv[2])
