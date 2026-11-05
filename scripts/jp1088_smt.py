"""Step924 exact joint I_ARC constraints and a first-four-emission relaxation.

The JOINT model is a task-owned reimplementation of full916 with explicit
template equivalence classes, direct pure-clock constraints and unobserved-face
symmetry breaking. PURE4 projects away every post-clock3 path and all actions.
SAT from that relaxation is deliberately UNKNOWN for a complete I_ARC key.
"""
from jp1088_common import *
from jp1088_physical import physical,maps
from jp1088_geometry import validate_input, input_plan
import z3 as Z

def propagated_crib(p):
    flat=sum(p['crib'],[]); out=flat[:]
    for g in input_plan(p):
        vs={flat[q] for q in g if flat[q]>=0}
        if len(vs)>1: return None
        if vs:
            x=next(iter(vs))
            for q in g: out[q]=x
    lens=list(map(len,p['cipher'])); off=[sum(lens[:i]) for i in range(len(lens))]
    return [out[o:o+n] for o,n in zip(off,lens)]

def shrink(p):
    """Uniform certified upper bound on nuisance projection; no SAT counting.

    Fix ANY ordered independent bank (including origin). At clocks0..3,
    initial_position(face)=reader(index)+clock. A known rolling index fixes
    that face's initial position. An unknown index allows at most A positions.
    k distinct fixed faces and m further observed faces therefore allow at
    most A**m*(N-k-m)! decks; dropping collisions only increases this count.
    Min with (N-k)! gives a second valid bound. Multiply by ALL legal banks.
    This counts physical labels before the unused-face symmetry quotient.
    """
    n,a=p['N'],p['A']; c=propagated_crib(p)
    totalbanks=n*math.comb(n-a-1,a-1)
    base=totalbanks*math.factorial(n)
    seen=set(); fixed=set()
    for b,tape in enumerate(p['cipher']):
        for t,face in enumerate(tape[:4]):
            seen.add(face)
            if c is not None and all(v>=0 for v in c[b][:t+1]): fixed.add(face)
    k=len(fixed); m=len(seen-fixed)
    labelupper=min(math.factorial(n-k), a**m*math.factorial(n-k-m))
    upper=totalbanks*labelupper
    return dict(unconstrained_count=str(base), nuisance_upper_count=str(upper),
      unconstrained_bits=math.log2(base), remaining_upper_bits=math.log2(upper),
      shrink_bits=math.log2(base)-math.log2(upper), known_pure_faces=k,
      unknown_pure_faces=m, ordered_banks_including_origin=str(totalbanks),
      bank_subset_bits=math.log2(totalbanks/a), origin_bits=math.log2(a),
      reader_origin_reduction_bits=0, exact_count=False,
      scope='proven upper bound on labels+reader subset+origin, existentially projecting actions/plaintext')

def encrypt(k,pt):
    # Generic scaled-law witness replay; the independent916 checker is also
    # required for every full-size witness.
    out=[]
    for text in pt:
        deck=k['D'][:]; hist=[]; tape=[]
        for t,a in enumerate(text):
            tape.append(deck[k['read'][(a+sum(x+1 for x in hist[-3:]))%k['A']]])
            deck=deck[1:]+deck[:1]
            if t>=3:
                for x,y in k['swaps'][hist[t-3]]: deck[x],deck[y]=deck[y],deck[x]
            hist.append(a)
        out.append(tape)
    return out

def verify(p,key,pt):
    n,a=p['N'],p['A'];r=key['read'];K=p.get('K',3)
    assert sorted(key['D'])==list(range(n)) and len(set(r))==a
    assert all((v+1)%n not in r for v in r)
    assert sum((r[(j+1)%a]-r[j])%n for j in range(a))==n
    X=sorted(r)[:min(14,a)]; Y=[q for q in range(n) if q not in r][:min(13,n-a)]
    for row in key['swaps']:
        assert len(row)==2*K and len(set(sum(row,[])))==4*K
        assert all(x in X and y in X for x,y in row[:K])
        assert all(x in Y and y in Y for x,y in row[K:])
    assert encrypt(key,pt)==p['cipher']
    if n==83 and a==27:
        assert all(physical(key,[b])[0]==c for b,c in zip(pt,p['cipher']))
    assert all(x<0 or x==pt[b][t] for b,row in enumerate(p['crib']) for t,x in enumerate(row))
    flat=sum(pt,[])
    assert all(len({flat[q] for q in g})==1 for g in input_plan(p))
    assert all(pt[i][:f]==pt[j][:f] and pt[i][f]!=pt[j][f] for i,j,f in p.get('tree',[]))
    return True

def solve(p,cap=60,mode='JOINT',fixed=None,enumerate_nuisance=False,expected=None):
    tic=time.monotonic(); groups=validate_input(p,expected)
    # Exact first-four projection: no action acts before these emissions.
    # A supplied initial naming therefore requires every observed reset site
    # to belong to the independent reader set. Adjacent sites are impossible.
    if fixed and 'D' in fixed:
        dd=fixed['D'];required={(dd.index(c)-t)%83 for body in p['cipher'] for t,c in enumerate(body[:4])}
        if len(required)>27 or any((v+1)%83 in required for v in required):
            return dict(status='UNSAT',seconds=time.monotonic()-tic,key=None,plaintext=[],pure4_refutation=True,required_sites=sorted(required),proof='required initial reader sites contain adjacent sites or exceed27')
    if p.get('forecast',{}).get('calibration') and fixed and len(fixed.get('actions_partial',{}))==27 and 'relative_read' in fixed and ('D' in fixed or len(fixed.get('D_partial',{}))==83):
        from jl964_nativecal import run as native_calibration
        return native_calibration(p,fixed,cap)
    Z.set_param('parallel.enable',False)
    s=Z.Solver();s.set(threads=1,random_seed=p.get('solver_seed',924)%2147483647)
    progress=Path(p['build_progress']) if p.get('build_progress') else None
    def mark(stage):
        if progress:write(progress,dict(stage=stage,seconds=time.monotonic()-tic))
    mark('start_build')
    constraints=[]
    def add(*xs):constraints.extend(xs)
    n,a=p['N'],p['A'];K=p.get('K',3);I=Z.IntSort();nv=0
    def var(name,lo,hi):
        nonlocal nv
        nv+=1;v=Z.Int(name);add(v>=lo,v<=hi);return v
    origin=var('origin',0,n-1)
    delta=[Z.IntVal(0)]+[var('delta'+str(j),2*j,n-2*(a-j)) for j in range(1,a)]
    for j in range(1,a): add(delta[j]>=delta[j-1]+2)
    bank=[var('r'+str(j),0,n-1) for j in range(a)]
    reads=Z.Array('readsites',I,I)
    for j in range(a): add(bank[j]==(origin+delta[j])%n,Z.Select(reads,j)==bank[j])
    add(Z.Distinct(bank))
    if fixed and 'D' in fixed:
        positions=[Z.IntVal(fixed['D'].index(c)) for c in range(n)]
    else: positions=[var('initial'+str(c),0,n-1) for c in range(n)]
    add(Z.Distinct(positions))
    if p.get('affine_prior'):
        ia=var('inverse_slope',1,n-1);ib=var('inverse_intercept',0,n-1)
        for c,v in enumerate(positions):add(v==(ia*c+ib)%n)
    if fixed and 'relative_read' in fixed:
        for j,v in enumerate(fixed['relative_read']):add(bank[j]==(origin+v)%n)
    if 'cube_origin' in p:add(origin==p['cube_origin'])
    # Only names of faces absent from every ciphertext are interchangeable.
    # Observed ciphertext labels are fixed constants and are NEVER renamed.
    absent=sorted(set(range(n))-set(sum(p['cipher'],[])))
    if not p.get('affine_prior') and (not fixed or ('D' not in fixed and not fixed.get('D_partial'))):
        for x,y in zip(absent,absent[1:]):add(positions[x]<positions[y])
    if fixed:
        if 'read_partial' in fixed:
            for j,v in fixed['read_partial'].items():add(bank[int(j)]==v)
        if 'read' in fixed:
            for x,y in zip(bank,fixed['read']):add(x==y)
        if 'D_partial' in fixed:
            for q,c in fixed['D_partial'].items():add(positions[c]==int(q))
        if 'D' in fixed:
            for q,c in enumerate(fixed['D']):add(positions[c]==q)
    lens=list(map(len,p['cipher']));off=[sum(lens[:i]) for i in range(len(lens))]
    flatcrib=sum(p['crib'],[]);flatplain=[None]*sum(lens)
    for i,g in enumerate(groups):
        known={flatcrib[q] for q in g if flatcrib[q]>=0}
        if len(known)>1:add(False)
        v=Z.IntVal(next(iter(known))) if known else var('p'+str(i),0,a-1)
        for q in g:flatplain[q]=v
    plain=[flatplain[o:o+ll] for o,ll in zip(off,lens)]
    for i,j,f in p.get('tree',[]):add(plain[i][f]!=plain[j][f])
    shared={}
    for b,cipher in enumerate(p['cipher']):
        for t in range(len(cipher)):
            path=tuple(cipher[:t+1])
            if path in shared:add(plain[b][t]==shared[path])
            else:shared[path]=plain[b][t]
    # Redundant constraints are deliberately asserted directly to avoid forcing
    # the SMT engine to rediscover all initial paths through array equalities.
    known=propagated_crib(p)
    if known is not None:
        for b,cipher in enumerate(p['cipher']):
            for t,c in enumerate(cipher[:4]):
                if all(x>=0 for x in known[b][:t+1]):
                    ix=(known[b][t]+sum(x+1 for x in known[b][max(0,t-3):t]))%a
                    add(positions[c]==(bank[ix]+t)%n)
    T=[]; acts=Z.Array('actions',I,I)
    if mode=='JOINT':
        inbank=[Z.Or([v==q for v in bank]) for q in range(n)]
        side=Z.Array('side',I,I)
        for q in range(n):
            sx=Z.And(inbank[q],Z.Sum([Z.If(v,1,0) for v in inbank[:q+1]])<=min(14,a))
            sy=Z.And(Z.Not(inbank[q]),Z.Sum([Z.If(v,0,1) for v in inbank[:q+1]])<=min(13,n-a))
            add(Z.Select(side,q)==Z.If(sx,1,Z.If(sy,2,0)))
        for letter in range(a):
            endpoints=[]
            for sid in (1,2):
                e=[var(f'e{letter}_{sid}_{j}',0,n-1) for j in range(2*K)]; endpoints+=e
                add(Z.Distinct(e))
                for j in range(K):add(e[2*j]<e[2*j+1])
                for j in range(K-1):add(e[2*j]<e[2*j+2])
                for v in e:add(Z.Select(side,v)==sid)
            for q in range(n):
                expr=Z.IntVal(q)
                for j in range(0,4*K,2):
                    expr=Z.If(q==endpoints[j],endpoints[j+1],Z.If(q==endpoints[j+1],endpoints[j],expr))
                v=var(f'T{letter}_{q}',0,n-1);T.append(v);add(v==expr,Z.Select(acts,letter*n+q)==v)
        if fixed and 'actions_partial' in fixed:
            for letter,row in fixed['actions_partial'].items():
                for q,v in enumerate(row):add(T[int(letter)*n+q]==v)
        if fixed and 'swaps' in fixed:
            for x,y in zip(T,maps(fixed)):add(x==y)
    mark('actions_built')
    histid={():0};parent={};driver={};histories=[]
    for b,cipher in enumerate(p['cipher']):
        states=[0]
        for t in range(len(cipher)):
            path=tuple(cipher[:t+1])
            if path not in histid:
                st=len(histid);histid[path]=st;parent[st]=states[-1];driver[st]=None if t<3 else plain[b][t-3]
            states.append(histid[path])
        histories.append(states)
    cache={}
    def pos(st,c):
        if st==0:return positions[c]
        if (st,c) in cache:return cache[st,c]
        todo=[];cur=st
        while cur and (cur,c) not in cache:todo.append(cur);cur=parent[cur]
        prev=cache.get((cur,c),positions[c])
        for state in reversed(todo):
            rot=Z.If(prev==0,n-1,prev-1);d=driver[state]
            expr=rot if d is None else Z.Select(acts,d*n+rot)
            v=Z.Int(f'path{state}_{c}');nv_placeholder=0;add(v==expr);cache[state,c]=v;prev=v
        return prev
    observations=0
    for b,cipher in enumerate(p['cipher']):
        for t,c in enumerate(cipher):
            if mode=='PURE4' and t>=4:continue
            ix=(plain[b][t]+sum(plain[b][j]+1 for j in range(max(0,t-3),t)))%a
            add(pos(histories[b][t],c)==Z.Select(reads,ix));observations+=1
    if p.get('truth_control'):
        witness=p['truth_control'];wk=witness['key']
        for j,v in enumerate(wk['read']):add(bank[j]==v)
        for q,c in enumerate(wk['D']):add(positions[c]==q)
        for j,v in enumerate(maps(wk)):add(T[j]==v)
        for b,row in enumerate(witness['plaintext']):
            for t,v in enumerate(row):add(plain[b][t]==v)
    # A passage is a partial OUTPUT relabelling. The delayed action history
    # agrees only when its entering three source letters also agree. The
    # implication is exact with latent context; no context crib is invented.
    transport_constraints=0
    for h in p.get('passages',[]):
        i,j,si,sj,ll=h['i'],h['j'],h['start'],h['other_start'],h['length']
        if si<3 or sj<3:continue
        mapping={};reverse={};iso=True
        for d in range(ll):
            c,v=p['cipher'][i][si+d],p['cipher'][j][sj+d]
            if (c in mapping and mapping[c]!=v) or (v in reverse and reverse[v]!=c):iso=False;break
            mapping[c]=v;reverse[v]=c
        if not iso:continue
        gate=Z.And([plain[i][si+d]==plain[j][sj+d] for d in range(-3,ll)])
        for c,v in sorted(mapping.items()):
            add(Z.Implies(gate,pos(histories[i][si],c)==pos(histories[j][sj],v)))
            transport_constraints+=1
    mark('transport_paths_built')
    mark('paths_built')
    s.add(*constraints)
    if p.get("cube"):
        from jp1088_cube import apply
        apply(s,Z,p["cube"],{"initial"+str(c):v for c,v in enumerate(positions)})
    mark('assertions_loaded')
    metric=shrink(p); build=time.monotonic()-tic
    if p.get('forecast'):
        from jl964_forecast import cubes
        return cubes(s,origin,p,build,cap)

    models=[];last=Z.unknown; projected=[]
    while time.monotonic()-tic<cap:
        s.set(timeout=max(1,int(1000*(cap-(time.monotonic()-tic)))))
        last=s.check()
        if last!=Z.sat:break
        model=s.model(); value=lambda x:model.eval(x,model_completion=True).as_long()
        rr=[value(x) for x in bank];d0=[0]*n
        for c,v in enumerate(positions):d0[value(v)]=c
        projected.append((rr,d0))
        if not enumerate_nuisance:break
        s.add(Z.Or([x!=value(x) for x in bank+positions]))
    elapsed=time.monotonic()-tic;stats={str(k):v for k,v in s.statistics()}
    status='UNSAT' if last==Z.unsat else 'UNKNOWN'
    key=None;pt=[];relax_sat=last==Z.sat
    if mode=='JOINT' and last==Z.sat and not enumerate_nuisance:
        rr,d0=projected[-1];X=sorted(rr)[:min(14,a)];Y=[q for q in range(n) if q not in rr][:min(13,n-a)]
        sw=[]
        for letter in range(a):
            row=[value(x) for x in T[letter*n:(letter+1)*n]]
            pairs=[[q,row[q]] for q in range(n) if row[q]>q]
            sw.append([x for x in pairs if x[0] in X]+[x for x in pairs if x[0] in Y])
        key=dict(N=n,A=a,read=rr,D=d0,X=X,Y=Y,swaps=sw)
        pt=[[value(x) for x in row] for row in plain]
        verify(p,key,pt);status='SAT'
    if enumerate_nuisance:
        status=('SAT' if projected else 'UNSAT') if last==Z.unsat else 'UNKNOWN'
    result=dict(status=status,mode=mode,seconds=elapsed,build_seconds=build,
      nodes=stats.get('decisions',0),statistics=stats,variables=nv,path_variables=len(cache),
      assertions=len(s.assertions()),observation_constraints=observations,
      class_digest=p['class_digest'],class_count=len(groups),transport_constraints=transport_constraints,unused_face_names_quotiented=len(absent),
      relax_sat=relax_sat,reason_unknown=s.reason_unknown() if last==Z.unknown else None,
      key=key,plaintext=pt,**metric)
    if status=='UNSAT':result.update(nuisance_upper_count='0',remaining_upper_bits=None,shrink_bits=None,empty_space=True)
    if enumerate_nuisance:result.update(projected_count=len(projected),count_exact=last==Z.unsat)
    return result

if __name__=='__main__':
    import argparse
    ap=argparse.ArgumentParser();ap.add_argument('input');ap.add_argument('output');ap.add_argument('--cap',type=float,default=60);ap.add_argument('--mode',default='JOINT');a=ap.parse_args()
    p=read(a.input);write(a.output,solve(p,a.cap,a.mode,p.get('fixed'),expected=p['class_digest']))
