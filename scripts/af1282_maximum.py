from af1282_solver import *
def word_scan(maps,p=83,depth=6,cap=2,group='affine'):
    if not maps:return dict(certificates=[])
    mode={'affine':0,'translations':1,'dihedral':2,'index2':0}[group]
    text=f'{p} {len(maps)} {depth} {cap} {mode}\n'+''.join(str(len(m))+'\n'+''.join(f'{x} {y}\n' for x,y in m) for m in maps)
    z=json.loads(subprocess.run([str(G/'words')],input=text,text=True,capture_output=True,check=True,timeout=cap+10).stdout)
    gs=[]
    for m in maps:
        f=dict(m);gs.extend([f,{y:x for x,y in m}])
    for c in z['certificates']:
        action=[]
        for x in range(p):
            y=x
            for k in c['word']:
                y=gs[k].get(y)
                if y is None:break
            if y is not None:action.append([x,y])
        assert action==c['action'];fixed=sum(x==y for x,y in action);moved=sum(x!=y for x,y in action)
        parity=collections.Counter(k//2 for k in c['word'])
        assert moved and (fixed>=2 or mode==1 and fixed or mode==2 and all(n%2==0 for n in parity.values()) and fixed)
    return z
def maximum(maps,groups=None,p=83,cap=30,solve_cap=5):
    """Certified interval; EXACT only when verified lower meets proved upper.

    The full fixed map collection is the contract. Grouping maps into windows
    requires every map of a retained window; no deleted map's arrows are reused
    as a fresh source-closure hypothesis.
    """
    start=time.monotonic();groups=groups or [[i] for i in range(len(maps))];ng=len(groups)
    if not ng:return dict(status='EXACT',lower=0,upper=0,total=0,selected=[],phi=list(range(p)),cuts=[])
    owners={i:j for j,g in enumerate(groups) for i in g};cuts=set();proofs=[];best=[];best_phi=list(range(p));calls=[]
    def add(core,proof):
        c=tuple(sorted({owners[i] for i in core}));assert c
        if c not in cuts:cuts.add(c);proofs.append(dict(groups=c,proof=proof))
    for i,m in enumerate(maps):
        c=cheap([m],p)
        if c:add([i],dict(kind='cheap',map_core=[i],certificate=c))
    for i,j in itertools.combinations(range(len(maps)),2):
        c=cheap([maps[i],maps[j]],p)
        if c and len(c['core'])==2:add([i,j],dict(kind='cheap',map_core=[i,j],certificate=c))
    scan=word_scan(maps,p,cap=min(2,cap/10))
    for c in scan['certificates']:add(c['core'],dict(kind='word',certificate=c))
    # Certificate witnesses from every single row seed a valid lower bound.
    def score(phi):
        good=[]
        for j,g in enumerate(groups):
            try:verify([maps[i] for i in g],phi,p);good.append(j)
            except AssertionError:pass
        return good
    for m in maps:
        phi=constructive(m,p,'affine') if not cheap([m],p) else None
        if phi is not None:
            good=score(phi)
            if len(good)>len(best):best,best_phi=good,phi
    # Try small nested subsets first. Successful names can retain other rows.
    for j in range(ng):
        if time.monotonic()-start>cap*.45:break
        if j in best:continue
        selected=sorted(best+[j]);inds=[i for k in selected for i in groups[k]]
        if any(set(c)<=set(selected) for c in cuts):continue
        z=solve([maps[i] for i in inds],p,cap=min(1,solve_cap),engine='cp')
        calls.append(dict(selected=selected,status=z['status'],seconds=z['seconds']))
        if z['status']=='SAT':
            good=score(z['phi'])
            if len(good)>len(best):best,best_phi=good,z['phi']
        elif z['status']=='UNSAT':add(inds,dict(kind='exact_exhaustion',selected=selected,engine='cp'))
    upper=ng;candidate=[]
    while time.monotonic()-start<cap:
        model=cp_model.CpModel();v=[model.new_bool_var(f'g{i}') for i in range(ng)]
        for c in cuts:model.add(sum(v[i] for i in c)<=len(c)-1)
        model.maximize(sum(v));s=cp_model.CpSolver();s.parameters.num_search_workers=1;s.parameters.max_time_in_seconds=min(2,max(.001,cap-(time.monotonic()-start)));status=s.solve(model)
        if status not in (cp_model.OPTIMAL,cp_model.FEASIBLE):break
        upper=min(upper,math.floor(s.best_objective_bound+1e-6));candidate=[i for i in range(ng) if s.value(v[i])]
        if upper==len(best):break
        inds=[i for k in candidate for i in groups[k]]
        z=solve([maps[i] for i in inds],p,cap=min(solve_cap,max(.001,cap-(time.monotonic()-start))),engine='cp')
        calls.append(dict(selected=candidate,status=z['status'],seconds=z['seconds']))
        if z['status']=='SAT':
            best,best_phi=candidate,z['phi'];break
        if z['status']=='CAPPED':break
        add(inds,dict(kind='exact_exhaustion',selected=candidate,engine='cp'))
    verify([maps[i] for j in best for i in groups[j]],best_phi,p)
    return dict(status='EXACT' if len(best)==upper else 'CAPPED',lower=len(best),upper=upper,total=ng,selected=best,phi=best_phi,cuts=proofs,calls=calls,upper_candidate=candidate,seconds=time.monotonic()-start)
