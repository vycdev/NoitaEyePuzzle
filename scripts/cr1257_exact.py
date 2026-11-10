"""Exact finite partial-map extension tests, with checkable witnesses."""
from cr1257_common import *
from ortools.sat.python import cp_model

def canonical(maps):
    fs=[dict(m['arrows'])if isinstance(m,dict)and 'arrows'in m else dict(m)for m in maps]
    fs=[f for f in fs if any(x!=y for x,y in f.items())]
    unique=[]
    for f in sorted(fs,key=lambda f:(-len(f),sorted(f.items()))):
        if not any(all(g.get(x)==y for x,y in f.items())for g in unique):unique.append(f)
    return unique
def valid_permutation(p,n):return sorted(p)==list(range(n))
def extends(ps,fs,n):return len(ps)==len(fs)and all(valid_permutation(p,n)and all(p[x]==y for x,y in f.items())for p,f in zip(ps,fs))
def commuting(ps):return all(permutation_compose(p,q)==permutation_compose(q,p)for p,q in itertools.combinations(ps,2))
def order(p):return math.lcm(*shape(dict(enumerate(p)))['cycle_lengths'])
def cheap_completion(fs,n):
    ps=[]
    for f in fs:
        p=list(range(n))
        for x,y in f.items():p[x]=y
        for chain in shape(f)['chains']:p[chain[-1]]=chain[0]
        assert valid_permutation(p,n);ps.append(p)
    return ps
def abelian_propagate(fs,n):
    """Rectangle completion in both inverse directions; no guesses."""
    fs=[dict(f)for f in fs];signed=[]
    for f in fs:signed.extend([f,inverse(f)])
    trace=[]
    def add(k,x,y,why):
        a,b=signed[k],signed[k^1]
        if x in a:return a[x]==y
        if y in b:return b[y]==x
        a[x]=y;b[y]=x;trace.append(dict(map=k,x=x,y=y,parents=why));return True
    rounds=0
    while True:
        before=len(trace);rounds+=1
        for i,a in enumerate(signed):
            for j,b in enumerate(signed):
                if i//2==j//2:continue
                for x in list(a.keys()&b.keys()):
                    ax,bx=a[x],b[x]
                    if ax in b:
                        y=b[ax]
                        if not add(i,bx,y,[[i,x,ax],[j,x,bx],[j,ax,y]]):
                            return dict(status='INFEASIBLE',proof='commuting_rectangle_collision',trace=trace,
                                conflict=dict(map=i,x=bx,y=y,existing=signed[i].get(bx),inverse_existing=signed[i^1].get(y),parents=[[i,x,ax],[j,x,bx],[j,ax,y]]))
        if before==len(trace):break
    return dict(status='CONSISTENT',maps=[signed[2*k]for k in range(len(fs))],trace=trace,rounds=rounds)
def landau(n):
    primes=[p for p in range(2,n+1)if all(p%d for d in range(2,math.isqrt(p)+1))]
    dp=[1]*(n+1)
    for p in primes:
        powers=[];v=p
        while v<=n:powers.append(v);v*=p
        old=dp[:]
        for cap in range(n+1):dp[cap]=max([old[cap]]+[old[cap-v]*v for v in powers if v<=cap])
    return dp[n]
def cp_status(solver,code):
    if code in (cp_model.FEASIBLE,cp_model.OPTIMAL):return 'FEASIBLE'
    if code==cp_model.INFEASIBLE:return 'INFEASIBLE'
    if code==cp_model.MODEL_INVALID:raise RuntimeError(solver.response_stats())
    return 'CAPPED'
def _commute_cp(fs,n,cap,witness=None):
    model=cp_model.CpModel();p=[[model.new_int_var(witness[k][x]if witness is not None else 0,witness[k][x]if witness is not None else n-1,f'p{k}_{x}')for x in range(n)]for k in range(len(fs))]
    for k,f in enumerate(fs):
        model.add_all_different(p[k])
        for x,y in f.items():model.add(p[k][x]==y)
        if witness is not None:
            for x,y in enumerate(witness[k]):model.add(p[k][x]==y)
    for i,j in itertools.combinations(range(len(fs)),2):
        for x in range(n):
            v=model.new_int_var(0,n-1,f'c{i}_{j}_{x}')
            model.add_element(p[j][x],p[i],v);model.add_element(p[i][x],p[j],v)
    solver=cp_model.CpSolver();solver.parameters.num_search_workers=1;solver.parameters.max_time_in_seconds=max(.001,min(cap,globals().get('_CALL_DEADLINE')-time.monotonic()))if globals().get('_CALL_DEADLINE')else cap
    solver.parameters.random_seed=1252
    code=solver.solve(model);status=cp_status(solver,code)
    out=dict(status=status,method='single_worker_CP_SAT',solver_seconds=solver.wall_time,num_branches=solver.num_branches)
    if status=='FEASIBLE':
        out['permutations']=[[solver.value(v)for v in row]for row in p]
        assert extends(out['permutations'],fs,n)and commuting(out['permutations'])
    return out
def component_completion(fs,n,cap):
    # Sufficient constructive restriction only: do not merge currently
    # disconnected arrow components. A local failure is UNKNOWN globally.
    d=DSU(n)
    for f in fs:
        for x,y in f.items():d.union(x,y)
    cc=collections.defaultdict(list)
    for x in range(n):cc[d.find(x)].append(x)
    ps=[list(range(n))for _ in fs];beg=time.monotonic()
    for group in cc.values():
        if len(group)==1:continue
        ix={x:i for i,x in enumerate(group)}
        local=[{ix[x]:ix[y]for x,y in f.items()if x in ix}for f in fs]
        selected=canonical(local);trial=cheap_completion(selected,len(group))
        if not commuting(trial):
            if time.monotonic()-beg>=cap:return None
            # Component construction is efficient for small finite group orbits;
            # leave larger unrestricted problems to the exact global encoding.
            if len(group)>16:return None
            r=commute_cp(selected,len(group),max(.05,cap-(time.monotonic()-beg)))
            if r['status']!='FEASIBLE':return None
            trial=r['permutations']
        for k,f in enumerate(local):
            if all(x==y for x,y in f.items()):p=list(range(len(group)))
            else:p=next(p for p,g in zip(trial,selected)if all(g.get(x)==y for x,y in f.items()))
            for x,y in enumerate(p):ps[k][group[x]]=group[y]
    assert extends(ps,fs,n)and commuting(ps)
    return ps
def cyclic_components(fs,n,cap):
    """Sufficient construction: one H cycle per observed arrow component.

    Failure never excludes a global H, which may merge components. Exponents
    are shared across equal cycle lengths, with every generalized CRT tie.
    """
    d=DSU(n)
    for f in fs:
        for x,y in f.items():d.union(x,y)
    groups=collections.defaultdict(list)
    for x in range(n):groups[d.find(x)].append(x)
    groups=list(groups.values());model=cp_model.CpModel();pos={};size={};shifts={}
    for group in groups:
        m=len(group)
        for x in group:pos[x]=model.new_int_var(0,m-1,f'pos{x}');size[x]=m
        model.add(pos[min(group)]==0);model.add_all_different([pos[x]for x in group])
    lengths=sorted(set(size.values()))
    for k,f in enumerate(fs):
        for m in lengths:shifts[k,m]=model.new_int_var(0,m-1,f'e{k}_{m}')
        for a,b in itertools.combinations(lengths,2):
            g=math.gcd(a,b)
            if g>1:
                v=model.new_int_var(-n,n,f'crt{k}_{a}_{b}');model.add(v==shifts[k,a]-shifts[k,b]);model.add_modulo_equality(0,v,g)
        for x,y in f.items():
            m=size[x];assert size[y]==m;v=model.new_int_var(-n,2*n,f'v{k}_{x}')
            model.add(v==shifts[k,m]+pos[x]-pos[y]);model.add_modulo_equality(0,v,m)
    # A global unit change of cycle coordinates permits this single harmless
    # gauge: one nonzero displacement becomes its gcd with the cycle length.
    fixed=False
    for k,f in enumerate(fs):
        for x,y in f.items():
            if x!=y and not fixed:
                m=size[x];model.add_allowed_assignments([shifts[k,m]],[[v]for v in range(1,m)if m%v==0]);fixed=True
    solver=cp_model.CpSolver();solver.parameters.num_search_workers=1;solver.parameters.max_time_in_seconds=max(.001,min(cap,globals().get('_CALL_DEADLINE')-time.monotonic()))if globals().get('_CALL_DEADLINE')else cap;solver.parameters.random_seed=1252
    code=solver.solve(model)
    if code not in (cp_model.OPTIMAL,cp_model.FEASIBLE):return None
    h=[None]*n
    for group in groups:
        at={solver.value(pos[x]):x for x in group};m=len(group)
        for i,x in at.items():h[x]=at[(i+1)%m]
    ee=[]
    for k in range(len(fs)):
        a,m=0,1
        for l in lengths:
            b=solver.value(shifts[k,l]);g=math.gcd(m,l);assert (b-a)%g==0
            z=0 if l//g==1 else ((b-a)//g*pow(m//g,-1,l//g))%(l//g)
            a+=m*z;m=math.lcm(m,l);a%=m
        ee.append(a)
    assert extends([power(h,e)for e in ee],fs,n)
    return dict(H=h,exponents=ee,H_order=order(h),cycle_type=shape(dict(enumerate(h)))['cycle_lengths'],
        smallest_cycle_type='UNKNOWN; constructive feasibility witness only',method='verified_component_cycle_CP_construction')
def _cyclic_cp(fs,n,cap,witness=None):
    # Exact cycle-coordinate encoding of an arbitrary H, with global integer
    # exponent per map. Lengths may differ and exponents share all CRT residues.
    model=cp_model.CpModel();roots=[model.new_int_var(0,x,f'r{x}')for x in range(n)]
    coords=[model.new_int_var(0,n-1,f'c{x}')for x in range(n)]
    counts=[model.new_int_var(0,n,f'count{r}')for r in range(n)]
    lengths=[model.new_int_var(1,n,f'len{x}')for x in range(n)]
    slots=[];eq={}
    for x in range(n):
        for r in range(x+1):
            b=model.new_bool_var(f'is{x}_{r}');eq[x,r]=b
            model.add(roots[x]==r).only_enforce_if(b);model.add(roots[x]!=r).only_enforce_if(b.Not())
            model.add(roots[r]==r).only_enforce_if(b)
        model.add(coords[x]==0).only_enforce_if(eq[x,x])
        model.add_element(roots[x],counts,lengths[x]);model.add(coords[x]<lengths[x])
        q=model.new_int_var(0,n*n-1,f'slot{x}');model.add(q==n*roots[x]+coords[x]);slots.append(q)
    for r in range(n):model.add(counts[r]==sum(eq[x,r]for x in range(r,n)))
    model.add_all_different(slots)
    maxe=landau(n)-1;exps=[]
    for k,f in enumerate(fs):
        e=model.new_int_var(0,maxe,f'e{k}');exps.append(e)
        for x,y in f.items():
            model.add(roots[x]==roots[y]);delta=model.new_int_var(-n,maxe+n,f'd{k}_{x}')
            model.add(delta==e+coords[x]-coords[y]);model.add_modulo_equality(0,delta,lengths[x])
    if witness is not None:
        h,ee=witness
        for cycle in shape(dict(enumerate(h)))['cycles']:
            r=min(cycle);a=cycle.index(r);cycle=cycle[a:]+cycle[:a]
            for c,x in enumerate(cycle):model.add(roots[x]==r);model.add(coords[x]==c)
        for e,v in zip(exps,ee):model.add(e==v)
    solver=cp_model.CpSolver();solver.parameters.num_search_workers=1;solver.parameters.max_time_in_seconds=max(.001,min(cap,globals().get('_CALL_DEADLINE')-time.monotonic()))if globals().get('_CALL_DEADLINE')else cap;solver.parameters.random_seed=1252
    code=solver.solve(model);status=cp_status(solver,code)
    out=dict(status=status,method='single_worker_CP_SAT_cycle_coordinates',solver_seconds=solver.wall_time,num_branches=solver.num_branches,exponent_bound=maxe)
    if status=='FEASIBLE':
        hh=[None]*n;groups=collections.defaultdict(dict)
        for x in range(n):groups[solver.value(roots[x])][solver.value(coords[x])]=x
        for group in groups.values():
            assert sorted(group)==list(range(len(group)))
            for c,x in group.items():hh[x]=group[(c+1)%len(group)]
        ee=[solver.value(e)for e in exps];ps=[power(hh,e)for e in ee]
        assert extends(ps,fs,n)
        out.update(H=hh,exponents=ee,cycle_type=shape(dict(enumerate(hh)))['cycle_lengths'],H_order=order(hh),smallest_cycle_type='UNKNOWN; feasibility witness only')
    return out
def bounded_cp(kind,fs,n,cap,witness=None):
    fn=_commute_cp if kind=='b'else _cyclic_cp
    if witness is not None:
        if kind=='b':
            assert extends(witness,fs,n)and commuting(witness)
            return dict(status='FEASIBLE',method='full_supplied_witness_constraint_evaluation',permutations=witness)
        h,ee=witness;assert valid_permutation(h,n)and extends([power(h,e)for e in ee],fs,n)
        return dict(status='FEASIBLE',method='full_supplied_H_constraint_evaluation',H=h,exponents=ee,H_order=order(h),cycle_type=shape(dict(enumerate(h)))['cycle_lengths'])
    if n<=16:return fn(fs,n,cap,witness)
    # Bound Python model construction in this process; no child or timer
    # thread is needed. Line tracing is restricted to these two encoders.
    # The CP search receives only its remaining model-and-search allowance.
    global _CALL_DEADLINE
    class ConstructionCap(Exception):pass
    deadline=time.monotonic()+cap;old_deadline=globals().get('_CALL_DEADLINE');_CALL_DEADLINE=deadline
    old_trace=sys.gettrace()
    def trace(frame,event,arg):
        if frame.f_code.co_filename!=__file__ or frame.f_code.co_name not in ('_commute_cp','_cyclic_cp'):return None
        if time.monotonic()>deadline:raise ConstructionCap()
        return trace
    sys.settrace(trace)
    try:return fn(fs,n,cap,witness)
    except ConstructionCap:return dict(status='CAPPED',method='single_process_model_and_search_cap',cap_seconds=cap,includes_model_construction=True)
    finally:sys.settrace(old_trace);_CALL_DEADLINE=old_deadline
def commute_cp(fs,n,cap,witness=None):return bounded_cp('b',fs,n,cap,witness)
def cyclic_cp(fs,n,cap,witness=None):return bounded_cp('c',fs,n,cap,witness)
def worker():
    if (G/'STOP_DEVELOPMENT_PILOT').exists():raise SystemExit('Owned development-pilot stop flag; preserve checkpoint and reap child.')
    v=json.loads(sys.stdin.read());fs=[dict(f)for f in v['fs']];fn=_commute_cp if v['kind']=='b'else _cyclic_cp
    print(json.dumps(fn(fs,v['n'],v['cap'])))
def cyclic_generator(ps,n):
    if not commuting(ps):return None
    target=math.lcm(*(order(p)for p in ps))if ps else 1
    rng=random.Random(1252009);candidates=[(p,[int(i==j)for i in range(len(ps))])for j,p in enumerate(ps)]
    candidates.append((list(range(n)),[0]*len(ps)))
    for trial in range(128):
        coefficients=[rng.randrange(max(1,target))for _ in ps];h=list(range(n))
        for p,e in zip(ps,coefficients):h=permutation_compose(h,power(p,e))
        candidates.append((h,coefficients))
    for h,coef in candidates:
        if order(h)!=target:continue
        # Determine exponents by generalized CRT from every H cycle; a match
        # on every card is checked afterward, never inferred just from orders.
        cycles=shape(dict(enumerate(h)))['cycles'];exps=[];ok=True
        for p in ps:
            residues=[]
            for cy in cycles:
                loc={x:k for k,x in enumerate(cy)}
                if any(p[x]not in loc for x in cy):ok=False;break
                e=loc[p[cy[0]]]
                if any(p[x]!=cy[(k+e)%len(cy)]for k,x in enumerate(cy)):ok=False;break
                residues.append((e,len(cy)))
            if not ok:break
            a,m=0,1
            for b,l in residues:
                g=math.gcd(m,l)
                if (b-a)%g:ok=False;break
                z=0 if l//g==1 else ((b-a)//g*pow(m//g,-1,l//g))%(l//g)
                a+=m*z;m=math.lcm(m,l);a%=m
            if not ok:break
            exps.append(a)
        if ok and all(power(h,e)==p for p,e in zip(ps,exps)):
            return dict(H=h,exponents=exps,H_order=target,cycle_type=shape(dict(enumerate(h)))['cycle_lengths'])
    return None
def tests(maps,n=83,cap=8):
    start=time.monotonic();sq=squares([dict(id=k,arrows=sorted(f.items()))for k,f in enumerate(canonical(maps))])
    fs=canonical(maps)
    if sq['failed']:
        b=dict(status='INFEASIBLE',method='direct_failed_square',certificate=sq['failures'][0]);c=dict(b)
    else:
        propagation=abelian_propagate(fs,n)
        if propagation['status']=='INFEASIBLE':
            b=propagation;c=dict(propagation)
        else:
            forced=propagation['maps'];ps=cheap_completion(forced,n)
            cyclic=cyclic_components(forced,n,min(2,cap))
            if cyclic:
                b=dict(status='FEASIBLE',method='verified_component_cycle_CP_construction',permutations=[power(cyclic['H'],e)for e in cyclic['exponents']])
            elif commuting(ps):b=dict(status='FEASIBLE',method='verified_path_closure_completion',permutations=ps)
            else:
                trial=component_completion(forced,n,cap)
                if trial:b=dict(status='FEASIBLE',method='verified_component_CP_completion',permutations=trial)
                else:b=commute_cp(forced,n,cap)
            if cyclic:c=dict(status='FEASIBLE',**cyclic)
            elif b['status']=='INFEASIBLE':c=dict(status='INFEASIBLE',method='abelian_infeasibility')
            else:
                gen=cyclic_generator(b['permutations'],n)if b['status']=='FEASIBLE'else None
                if gen:
                    # If forced maps are complete on every nontrivial union
                    # component, all other cards may be fixed. This proves the
                    # order/support optimum of the displayed generator.
                    union=DSU(n)
                    for f in forced:
                        for x,y in f.items():union.union(x,y)
                    components=collections.defaultdict(list)
                    for x in range(n):components[union.find(x)].append(x)
                    complete=all(all(x in f for x in cc)or not any(x in f for x in cc)for cc in components.values()if len(cc)>1 for f in forced)
                    c=dict(status='FEASIBLE',method='verified_cyclic_generator',**gen,
                        smallest_cycle_type='PROVED minimum order then minimum moved support'if complete else 'UNKNOWN; feasibility witness only')
                else:c=cyclic_cp(forced,n,cap)
            b['propagated_arrows']=sum(map(len,forced));b['propagation_additions']=len(propagation['trace'])
    return dict(b=b,c=c,seconds=time.monotonic()-start,distinct_nonidentity_maps=len(fs))

def brute_commute(fs,n):
    completions=[]
    for f in fs:
        missing=[x for x in range(n)if x not in f];images=[x for x in range(n)if x not in f.values()];rows=[]
        for yy in itertools.permutations(images):
            p=list(range(n))
            for x,y in list(f.items())+list(zip(missing,yy)):p[x]=y
            rows.append(p)
        completions.append(rows)
    return any(commuting(ps)for ps in itertools.product(*completions))
def brute_cyclic(fs,n):
    best=None;count=0
    for h in itertools.permutations(range(n)):
        ps=[];p=list(range(n));oo=order(list(h))
        for _ in range(oo):ps.append(p);p=permutation_compose(p,h)
        if all(any(all(p[x]==y for x,y in f.items())for p in ps)for f in fs):
            count+=1;k=(oo,sum(x!=y for x,y in enumerate(h)),shape(dict(enumerate(h)))['cycle_lengths'])
            if best is None or k<best:best=k
    return bool(count),count,best

def correctness():
    clock('stage1_before');rows=[]
    for n in (7,8):
        for case in range(6):
            rng=random.Random(125210000+n*100+case)
            h=rng.sample(range(n),n)
            pp=[power(h,rng.randrange(order(h)))for _ in range(2)]if case%2==0 else [rng.sample(range(n),n)for _ in range(2)]
            fs=[{x:p[x]for x in rng.sample(range(n),n-2)}for p in pp]
            b=brute_commute(fs,n);c,count,best=brute_cyclic(fs,n)
            rawb=commute_cp(fs,n,30);rawc=cyclic_cp(fs,n,30);combined=tests(fs,n,30)
            assert rawb['status']==('FEASIBLE'if b else'INFEASIBLE'),('b',n,case,rawb)
            assert rawc['status']==('FEASIBLE'if c else'INFEASIBLE'),('c',n,case,rawc)
            assert combined['b']['status']==rawb['status']and combined['c']['status']==rawc['status'],('combined',n,case)
            rows.append(dict(n=n,case=case,b=b,c=c,feasible_H_count=count,minimum_H=best))
            print('tiny',rows[-1],flush=True)
    dump('TINY_ORACLES',dict(rows=rows,cases=len(rows),brute_force='All n! H permutations and all independent full-map completions; both raw encodings and shortcut pipeline agree.'))
    clock('stage1_small_complete',checks=len(rows))
def extra_correctness():
    clock('stage1_distinguishing_before');rows=[];n=7
    identity=list(range(n));p=identity[:];p[0],p[1]=1,0;q=identity[:];q[2],q[3]=3,2
    examples=[('noncyclic_abelian',[dict(enumerate(p)),dict(enumerate(q))]),
       ('sparse',[{0:1},{2:3}]),('empty',[{},{}]),('partial_fixed',[{0:0,1:1},{2:2}])]
    for name,fs in examples:
        b=brute_commute(fs,n)if name=='noncyclic_abelian'else True
        c,count,best=brute_cyclic(fs,n);rawb=commute_cp(fs,n,30);rawc=cyclic_cp(fs,n,30);combined=tests(fs,n,30)
        assert rawb['status']==('FEASIBLE'if b else'INFEASIBLE')
        assert rawc['status']==('FEASIBLE'if c else'INFEASIBLE')
        assert (combined['b']['status'],combined['c']['status'])==(rawb['status'],rawc['status'])
        rows.append(dict(name=name,b=b,c=c,feasible_H_count=count,minimum_H=best))
    dump('DISTINGUISHING_ORACLES',dict(rows=rows,n=n));clock('stage1_distinguishing_complete',checks=len(rows))

if __name__=='__main__':globals()[sys.argv[1]]()
