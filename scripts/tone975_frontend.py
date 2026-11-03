"""Step924 exact joint I_ARC constraints and a first-four-emission relaxation.

The JOINT model is a task-owned reimplementation of full916 with explicit
template equivalence classes, direct pure-clock constraints and unobserved-face
symmetry breaking. PURE4 projects away every post-clock3 path and all actions.
SAT from that relaxation is deliberately UNKNOWN for a complete I_ARC key.
"""
from tone975_model import *
from tone975_source import groups, geometry

def input_plan(p):return groups(False)
def validate_input(p,expected=None):
    gg=input_plan(p)
    assert list(map(len,p['cipher']))==L
    assert list(map(len,p['crib']))==L
    assert p['class_digest']==digest(gg)
    if expected is not None:assert p['class_digest']==expected
    return gg

def maps(k):
    out=[]
    for row in k['swaps']:
        mm=list(range(83))
        for x,y in row:mm[x],mm[y]=mm[y],mm[x]
        out.extend(mm)
    return out
import z3 as Z
import math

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
    legal(key);family_legal(p['family'],key)
    assert encrypt(key,pt)==p['cipher']
    assert all(x<0 or x==pt[b][t] for b,row in enumerate(p['crib']) for t,x in enumerate(row))
    flat=sum(pt,[])
    assert all(len({flat[q] for q in g})==1 for g in input_plan(p))
    assert all(pt[i][:f]==pt[j][:f] and pt[i][f]!=pt[j][f] for i,j,f in p['tree'])
    return True

def solve(p,cap=60,mode='JOINT',fixed=None,enumerate_nuisance=False,expected=None):
    tic=time.monotonic(); groups=validate_input(p,expected)
    Z.set_param('parallel.enable',False)
    s=Z.Solver();s.set(threads=1,random_seed=p.get('solver_seed',924)%2147483647)
    n,a=p['N'],p['A'];K=p.get('K',3);I=Z.IntSort();nv=0
    fixed_full=bool(fixed and all(k in fixed for k in ('D','read','swaps')))
    def var(name,lo,hi):
        nonlocal nv
        nv+=1;v=Z.Int(name);s.add(v>=lo,v<=hi);return v
    origin=var('origin',0,n-1)
    delta=[Z.IntVal(0)]+[var('delta'+str(j),2*j,n-2*(a-j)) for j in range(1,a)]
    for j in range(1,a): s.add(delta[j]>=delta[j-1]+2)
    bank=[Z.IntVal(v) for v in fixed['read']] if fixed_full else [var('r'+str(j),0,n-1) for j in range(a)]
    reads=Z.Array('readsites',I,I)
    for j in range(a): s.add(bank[j]==(origin+delta[j])%n,Z.Select(reads,j)==bank[j])
    s.add(Z.Distinct(bank))
    positions=[Z.IntVal(fixed['D'].index(c)) for c in range(n)] if fixed_full else [var('initial'+str(c),0,n-1) for c in range(n)];s.add(Z.Distinct(positions))
    # Only names of faces absent from every ciphertext are interchangeable.
    # Observed ciphertext labels are fixed constants and are NEVER renamed.
    absent=sorted(set(range(n))-set(sum(p['cipher'],[])))
    if not fixed or ('D' not in fixed and not fixed.get('D_partial')):
        for x,y in zip(absent,absent[1:]):s.add(positions[x]<positions[y])
    if fixed:
        if 'read_partial' in fixed:
            for j,v in fixed['read_partial'].items():s.add(bank[int(j)]==v)
        if 'read' in fixed:
            for x,y in zip(bank,fixed['read']):s.add(x==y)
        if 'D_partial' in fixed:
            for q,c in fixed['D_partial'].items():s.add(positions[c]==int(q))
        if 'D' in fixed:
            for q,c in enumerate(fixed['D']):s.add(positions[c]==q)
    lens=list(map(len,p['cipher']));off=[sum(lens[:i]) for i in range(len(lens))]
    flatcrib=sum(p['crib'],[]);flatplain=[None]*sum(lens)
    for i,g in enumerate(groups):
        known={flatcrib[q] for q in g if flatcrib[q]>=0}
        if len(known)>1:s.add(False)
        v=Z.IntVal(next(iter(known))) if known else var('p'+str(i),0,a-1)
        for q in g:flatplain[q]=v
    plain=[flatplain[o:o+ll] for o,ll in zip(off,lens)]
    if fixed_full:
        # A supplied complete key determines every letter without guessing.
        # Exact constant specialization is a control rung only; it is never
        # available to an unknown-key crib call.
        decoded=decode(fixed,p['cipher']);assert decoded is not None
        for b,row in enumerate(plain):
            for t,v in enumerate(row):s.add(v==decoded[b][t])
        plain=[[Z.IntVal(v) for v in row] for row in decoded]
    for i,j,f in p.get('tree',[]):s.add(plain[i][f]!=plain[j][f])
    shared={}
    for b,cipher in enumerate(p['cipher']):
        for t in range(len(cipher)):
            path=tuple(cipher[:t+1])
            if path in shared:s.add(plain[b][t]==shared[path])
            else:shared[path]=plain[b][t]
    # Redundant constraints are deliberately asserted directly to avoid forcing
    # the SMT engine to rediscover all initial paths through array equalities.
    known=propagated_crib(p)
    if known is not None:
        for b,cipher in enumerate(p['cipher']):
            for t,c in enumerate(cipher[:4]):
                if all(x>=0 for x in known[b][:t+1]):
                    ix=(known[b][t]+sum(x+1 for x in known[b][max(0,t-3):t]))%a
                    s.add(positions[c]==(bank[ix]+t)%n)
    T=[]; acts=Z.Array('actions',I,I)
    if mode=='JOINT':
        inbank=[Z.Or([v==q for v in bank]) for q in range(n)]
        side=Z.Array('side',I,I)
        for q in range(n):
            sx=Z.And(inbank[q],Z.Sum([Z.If(v,1,0) for v in inbank[:q+1]])<=min(14,a))
            sy=Z.And(Z.Not(inbank[q]),Z.Sum([Z.If(v,0,1) for v in inbank[:q+1]])<=min(13,n-a))
            s.add(Z.Select(side,q)==Z.If(sx,1,Z.If(sy,2,0)))
        # Physical sorted X/Y rank arrays. Membership and prefix counts
        # define ranks exactly even when bank and cyclic origin are unknown.
        rankarrays=[]
        for sid,m in ((1,14),(2,13)):
            rr=Z.K(I,Z.IntVal(0)) if fixed_full else Z.Array('rank'+str(sid),I,I)
            for k in range(m):
                if fixed_full:
                    real=sorted(fixed['read'])[:14] if sid==1 else [q for q in range(n) if q not in fixed['read']][:13]
                    rr=Z.Store(rr,k,Z.IntVal(real[k]));continue
                r=var(f'rank{sid}_{k}',0,n-1)
                s.add(Z.Select(rr,k)==r)
                choices=[]
                for q in range(n):
                    membership=inbank[q] if sid==1 else Z.Not(inbank[q])
                    count=Z.Sum([Z.If(v,1,0) if sid==1 else Z.If(v,0,1) for v in inbank[:q+1]])
                    choices.append(Z.And(r==q,membership,count==k+1))
                s.add(Z.Or(choices))
            rankarrays.append(rr)
        fam=p['family'];classes=3 if fam==1 else 1
        supplied_params=family_legal(fam,fixed) if fixed_full else None
        keys=[]
        for sid,m in enumerate((14,13)):
            keys.append([(Z.IntVal(supplied_params[sid][c]['u']),Z.IntVal(supplied_params[sid][c]['v'])) if fixed_full else
                         (var(f'u{sid}_{c}',0,m-1),var(f'v{sid}_{c}',0,3) if fam>=3 else Z.IntVal(0)) for c in range(classes)])
        for letter in range(a):
            endpoints=[]
            for sid,m in enumerate((14,13)):
                u,v=keys[sid][letter%classes]
                st=u
                if fam==2:st=u+letter
                order=list(range(6))
                if fam==3:
                    parity=sum(Z.If(v==mask,(letter&mask).bit_count()%2,0) for mask in range(4))
                    order=[Z.If(parity==0,x,y) for x,y in zip(range(6),(0,2,1,4,3,5))]
                if fam==4:
                    rr=(letter+v*(letter//3))%5
                    roster=[Z.IntVal(0)]+[1+(j+rr)%5 for j in range(5)]
                    order=[roster[j] for pair in ((0,5),(1,4),(2,3)) for j in pair]
                endpoints.extend(Z.Select(rankarrays[sid],(st+j)%m) for j in order)
            for q in range(n):
                expr=Z.IntVal(q)
                for j in range(0,4*K,2):
                    expr=Z.If(q==endpoints[j],endpoints[j+1],Z.If(q==endpoints[j+1],endpoints[j],expr))
                v=Z.simplify(expr) if fixed_full else var(f'T{letter}_{q}',0,n-1);T.append(v)
                if not fixed_full:s.add(v==expr,Z.Select(acts,letter*n+q)==v)
        if fixed and 'actions_partial' in fixed:
            for letter,row in fixed['actions_partial'].items():
                for q,v in enumerate(row):s.add(T[int(letter)*n+q]==v)
        if fixed and 'swaps' in fixed:
            for x,y in zip(T,maps(fixed)):s.add(x==y)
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
            if fixed_full:
                rot=Z.simplify(rot)
                assert Z.is_int_value(rot)
                expr=rot if d is None else T[Z.simplify(d).as_long()*n+rot.as_long()]
                v=Z.simplify(expr)
            else:
                v=var(f'path{state}_{c}',0,n-1);s.add(v==expr)
            cache[state,c]=v;prev=v
        return prev
    observations=0
    for b,cipher in enumerate(p['cipher']):
        for t,c in enumerate(cipher):
            if mode=='PURE4' and t>=4:continue
            ix=(plain[b][t]+sum(plain[b][j]+1 for j in range(max(0,t-3),t)))%a
            s.add(pos(histories[b][t],c)==Z.Select(reads,ix));observations+=1
    metric=shrink(p); build=time.monotonic()-tic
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
      class_digest=p['class_digest'],class_count=len(groups),unused_face_names_quotiented=len(absent),
      relax_sat=relax_sat,reason_unknown=s.reason_unknown() if last==Z.unknown else None,
      key=key,plaintext=pt,**metric)
    if status=='UNSAT':result.update(nuisance_upper_count='0',remaining_upper_bits=None,shrink_bits=None,empty_space=True)
    if enumerate_nuisance:result.update(projected_count=len(projected),count_exact=last==Z.unsat)
    return result

if __name__=='__main__':
    import argparse
    ap=argparse.ArgumentParser();ap.add_argument('input');ap.add_argument('output');ap.add_argument('--cap',type=float,default=60);ap.add_argument('--mode',default='JOINT');a=ap.parse_args()
    p=read(a.input);write(a.output,solve(p,a.cap,a.mode,p.get('fixed'),expected=p['class_digest']))
