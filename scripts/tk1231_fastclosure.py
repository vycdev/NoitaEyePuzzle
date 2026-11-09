"""Equivalent closure with minimal sound action supports and exact chart completion."""
from tk1231_completion import *
def runs(windows,V):
    V=set(map(tuple,V));out=[]
    for j,w in enumerate(windows):
        start=None
        for t in range(w['length']+1):
            keep=t<w['length'] and (w['j'],w['other_start']+t) not in V
            if keep and start is None:start=t
            if not keep and start is not None:
                out.append((j,start,t));start=None
    return out
def observations(ct,windows=W):
    return [[(ct[w['i']][w['start']+t],ct[w['j']][w['other_start']+t]) for t in range(w['length'])] for w in windows]
def audit(obs,V=(),windows=W,n=83,need_witness=False,color_cap=None,deadline=None):
    parent={};size={};adj=collections.defaultdict(list);charts=collections.defaultdict(set)
    def find(x):
        parent.setdefault(x,x);size.setdefault(x,1)
        while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
        return x
    def join(x,y,support,j,t,u):
        a,b=find(x),find(y)
        if a!=b:
            if size[a]<size[b]:a,b=b,a
            parent[b]=a;size[a]+=size[b]
            adj[x].append((y,support,j,t,u));adj[y].append((x,support,j,t,u))
        charts[x[:2]].add(x);charts[y[:2]].add(y)
    for j,lo,hi in runs(windows,V):
        w=windows[j]
        # The final before-emission chart is included: the last equal action
        # preserves the map even when the next plaintext letter is released.
        for t in range(lo,hi+1):
            for u in range(lo,hi):
                g,h=obs[j][u]
                # Observation u needs its own equal letter. To lift forward
                # to chart t>u, only equal actions u,...,t-1 are needed.
                # Lifting backward t<=u also needs the observed letter u.
                support=tuple((w['j'],w['other_start']+v) for v in range(min(t,u),max(t,u+1)))
                join((w['i'],w['start']+t,g),(w['j'],w['other_start']+t,h),support,j,t,u)
    bad=None
    for c,ns in sorted(charts.items()):
        seen={}
        for x in sorted(ns):
            r=find(x)
            if r in seen:bad=(seen[r],x);break
            seen[r]=x
        if bad:break
    if bad:
        q=deque([bad[0]]);prev={bad[0]:None}
        while q and bad[1] not in prev:
            x=q.popleft()
            for y,s,j,t,u in adj[x]:
                if y not in prev:prev[y]=(x,s,j,t,u);q.append(y)
        walk=[];support=set();y=bad[1]
        while prev[y] is not None:
            x,s,j,t,u=prev[y];support.update(s);walk.append(dict(source=x,target=y,support=s,window=j,chart_offset=t,observation_offset=u));y=x
        return dict(status='UNSAT',core=sorted(support),certificate=dict(distinct_glyphs=bad,walk=walk[::-1]),runs=len(runs(windows,V)))
    result=dict(status='SAT_CLOSURE',runs=len(runs(windows,V)),nodes=len(parent),merged_components=sum(size[x]>1 for x in parent if parent[x]==x))
    if not need_witness:return result
    # Only components occurring in several charts need a common color.
    roots={find(x) for x in parent if size[find(x)]>1}
    cc=[(c,ns,sorted({find(x) for x in ns if find(x) in roots})) for c,ns in sorted(charts.items())]
    colors,stats=completion(roots,cc,n,deadline or (time.monotonic()+max(0.01,color_cap or 3600)))
    if colors is None:return result|dict(status='COLORING_UNSAT',completion=stats)
    assignment={}
    for c,ns,rs in cc:
        fixed={x[2]:colors[find(x)] for x in ns if find(x) in roots};avail=iter(sorted(set(range(n))-set(fixed.values())))
        row=[fixed[g] if g in fixed else next(avail) for g in range(n)];assert len(set(row))==n;assignment[','.join(map(str,c))]=row
    for x,aa in adj.items():
        for y,_,_,_,_ in aa:assert assignment[f'{x[0]},{x[1]}'][x[2]]==assignment[f'{y[0]},{y[1]}'][y[2]]
    return result|dict(completion=stats,assignment=assignment,witness_sha256=sha(json.dumps(assignment,sort_keys=True).encode()))
def replay_physical(obs,V,states,windows=W):
    for j,lo,hi in runs(windows,V):
        w=windows[j]
        for t in range(lo,hi+1):
            A=inverse(states[w['i']][w['start']+t]);B=inverse(states[w['j']][w['other_start']+t])
            for u in range(lo,hi):
                g,h=obs[j][u]
                assert A[g]==B[h]
    return True
def hitting(cores,pool,cap):
    pool=sorted(set(pool));m=cp_model.CpModel();v={c:m.new_bool_var('v'+str(i)) for i,c in enumerate(pool)}
    for core in cores:
        a=[v[c] for c in core if c in v]
        if not a:return dict(status='INFEASIBLE',lower=None)
        m.add_bool_or(a)
    m.minimize(sum(v.values()));s=cp_model.CpSolver();s.parameters.num_search_workers=1;s.parameters.max_time_in_seconds=max(.01,cap);s.parameters.random_seed=1229
    st=s.solve(m)
    if st==cp_model.INFEASIBLE:return dict(status='INFEASIBLE',lower=None)
    if st not in (cp_model.OPTIMAL,cp_model.FEASIBLE):return dict(status='UNKNOWN',lower=math.ceil(s.best_objective_bound-1e-7))
    return dict(status=s.status_name(st),lower=math.ceil(s.best_objective_bound-1e-7),V=sorted(c for c,x in v.items() if s.value(x)))
def solve(obs,pool,cap=3,known=None,windows=W,count_cap=1,n=83):
    tick=time.monotonic();cores=[];certs=[];upper=None;best=None;lower=0;iterations=0
    if known is not None:
        vv=sorted(map(tuple,known));r=audit(obs,vv,windows,n)
        assert r['status']=='SAT_CLOSURE','PLANTED_WITNESS_FAIL'
        if set(vv)<=set(pool):upper=len(vv);best=vv
    while time.monotonic()-tick<cap:
        h=hitting(cores,pool,max(.001,cap-(time.monotonic()-tick)))
        if h['status']=='INFEASIBLE':return dict(status='INFEASIBLE_POOL',lower=None,upper=None,k_min=None,cores=cores,certificates=certs,seconds=time.monotonic()-tick)
        lower=max(lower,h['lower'])
        if upper is not None and lower==upper:break
        if 'V' not in h:break
        vv=h['V'];r=audit(obs,vv,windows,n);iterations+=1
        if r['status']=='UNSAT':
            core=r['core'];assert not set(core)&set(vv);cores.append(core);certs.append(r['certificate'])
        else:
            # A replayed full bijective chart assignment is required as upper witness.

            try:r=audit(obs,vv,windows,n,need_witness=True,deadline=tick+cap)
            except CaseCap:break
            if 'assignment' in r:
                upper=len(vv);best=vv;break
            break
    optimum=upper is not None and lower==upper
    result=dict(status='OPTIMAL' if optimum else 'UNKNOWN',lower=lower,upper=upper,k_min=upper if optimum else None,V=best,cores=cores,certificates=certs,iterations=iterations,seconds=time.monotonic()-tick,optimal_set_count_capped=1 if optimum else None,count_cap=count_cap,count_complete=optimum and upper==0)
    if optimum:
        result['proof']='Necessary interval-supported contradiction cuts attain a replayed legal equality-closure witness. This is not a full TC encoder witness unless separately supplied.'
    return result
