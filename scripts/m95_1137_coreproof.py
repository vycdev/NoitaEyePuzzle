"""Exact reachable physical-edge relations, including the chart boundary.

No Eye payload import. Unary projections and all241committed edge facts are
intersected over the whole parameter class at once. DP uses83bit integers.
"""
from m95_1137_consumer import *
ONE={'COCHAIN_POLY','COCHAIN_TRIANGLE'}
def reset_context(model):return (-1,) if model in ONE else (-1,0) if model=='RUN_EDGE' else (-1,-1)
def contexts(model,A=27):
    if model in ONE:return [(a,) for a in range(A)]
    if model=='RUN_EDGE':return [(a,r) for a in range(A) for r in range(1,5)]
    return list(itertools.product(range(A),repeat=2))
def state_context(model,ctx,n,A):
    s=list(initial(n,A));s[0]=0;s[1]=ctx[0]
    if model=='RUN_EDGE':s[11]=ctx[1]
    elif model not in ONE:s[2]=ctx[1]
    return tuple(s)
def next_context(model,ctx,a):
    if model in ONE:return (a,)
    if model=='RUN_EDGE':return a,min(4,ctx[1]+1) if a==ctx[0] else 1
    return a,ctx[0]
@lru_cache(None)
def edges_from(model,k,ctx,n=83,A=27):
    s=state_context(model,ctx,n,A)
    return tuple((emit(model,k,s,a,1,0,n,A,switch=99)[1],next_context(model,ctx,a)) for a in range(A))
def rotate(bits,d,n):
    d%=n;return ((bits<<d)|(bits>>(n-d)))&((1<<n)-1) if d else bits
def dp_saturation(model,k,startctx,startq,limit,n=83,A=27,record=False):
    ALL=(1<<n)-1;reach={startctx:1<<startq};full=contexts(model,A);edge_sources=[0]*n;sat=None;layers=[]
    for t in range(limit):
        nxt={}
        for ctx,bits in reach.items():
            for delta,nc in edges_from(model,k,ctx,n,A):
                if record and t>=1:edge_sources[delta]|=bits
                nxt[nc]=nxt.get(nc,0)|rotate(bits,delta,n)
        reach=nxt;layers.append(dict(outputs=t+1,contexts=len(reach),reachable=sum(x.bit_count() for x in reach.values())))
        if all(reach.get(ctx,0)==ALL for ctx in full):
            sat=t+1
            if record and sat<limit:
                for ctx in full:
                    for delta,nc in edges_from(model,k,ctx,n,A):edge_sources[delta]=ALL
            break
    return dict(saturated_after=sat,layers=layers,contexts=len(full),q_per_context=n,all_states=len(full)*n),edge_sources
def exact_relations(model,k,n=83,A=27,lengths=L,switch=49):
    prefix,origins=dp_saturation(model,k,reset_context(model),n-1,switch,n,A,True)
    assert prefix['saturated_after'] is not None and prefix['saturated_after']<switch-1,(model,k,'PREFIX_NOT_SATURATED')
    ds=sorted({d for ctx in contexts(model,A) for d,nc in edges_from(model,k,ctx,n,A)})
    tailctx=(0,) if model in ONE else (0,4) if model=='RUN_EDGE' else (0,0)
    tail,_=dp_saturation(model,k,tailctx,0,min(lengths)-switch-2,n,A,False)
    assert tail['saturated_after'] is not None,(model,k,'TAIL_NOT_SATURATED')
    maps={};before=np.zeros((n,n),dtype=bool)
    for d,bits in enumerate(origins):
        for x in range(n):
            if bits>>x&1:before[x,(x+d)%n]=True
    maps[0,0]=before
    for body in range(1,len(lengths)):
        C=chart(body,k,n);boundary=np.zeros((n,n),dtype=bool);inside=np.zeros((n,n),dtype=bool)
        # At48every(q,context)exists. Hence exactly these boundary pairs.
        for x in range(n):
            for d in ds:boundary[x,(C[(x+d)%n]+x-C[x])%n]=True
        # For each fixed q48, a fixed starting source context can reach all
        # raw(q,context)within the tail. Translation covariance of the raw
        # recurrence makes the saturation independent of q48. Thus both the
        # lower witness set and the universal upper set are exactly this union.
        for align in {x-C[x] for x in range(n)}:
            for x in range(n):
                for d in ds:inside[(C[x]+align)%n,(C[(x+d)%n]+align)%n]=True
        maps[0,body]=boundary;maps[body,body]=inside
    assert all(not mat.diagonal().any() for mat in maps.values())
    cert=dict(k=k,prefix=prefix,tail=tail,increment_support=ds,relation_sizes={str(ctx):int(mat.sum()) for ctx,mat in maps.items()},proof='Exact reset83bitDPsaturates every legal source-history context and raw position before48. Before49relations include all transient paths plus every saturated increment. At48->49the shifted body chart fixes the raw predecessor; all48states are reachable. For each q48, tail recurrence is translation covariant and saturates all raw/history states with a fixed allowed starting context; hence every enumerated tail edge is witnessed within the shortest body. No old ring equations, copy assumptions or raw Eye input.')
    return maps,cert
def finite_relations(model,k,n,A,H,sw):
    mats={c:np.zeros((n,n),dtype=bool) for c in [(0,0),(0,1),(1,1)]}
    for body in range(2):
        states={(n-1,reset_context(model),0,-1)}
        for t in range(H):
            new=set()
            for q,ctx,align,previous in states:
                for delta,nc in edges_from(model,k,ctx,n,A):
                    raw=(q+delta)%n;physical=(chart(body,k,n)[raw]+align)%n if t>=sw else raw
                    if t:mats[0 if t-1<sw else body,0 if t<sw else body][previous,physical]=True
                    al=(physical-chart(body,k,n)[raw])%n if t==sw-1 else align;new.add((raw,nc,al,physical))
            states=new
    return mats
def controls(models):
    rows=[]
    for model in models:
        for case,n in enumerate([5,7]):
            A=2;H=5;sw=2;k=case;actual=finite_relations(model,k,n,A,H,sw);expected={ctx:np.zeros((n,n),dtype=bool) for ctx in actual}
            for body in range(2):
                for word in itertools.product(range(A),repeat=H):
                    cy=literal(model,[k,1,0],[[]]*body+[list(word)],n,A,sw)[body]
                    for t in range(H-1):expected[0 if t<sw else body,0 if t+1<sw else body][cy[t],cy[t+1]]=True
            assert all(np.array_equal(actual[c],expected[c]) for c in actual),(model,case)
            rows.append(dict(model=model,case=case,n=n,A=A,all_source_words_per_body=2**H,all_three_chart_context_relations_equal=True))
    return rows
def main():
    clock('stage2_exact_core_before');old=read(R/'ADMISSION_COMPLETE1137.json');models=old['admitted'];ctrl=controls(models)
    suffix='_FINAL' if (R/'EXACT_CORESCREEN1137.json').exists() else ''
    ctrlpath=R/f'EXACT_CORE_REDUCED{suffix}1137.json'
    write(ctrlpath,dict(rows=ctrl,disagreements=0,before_full_core_calls=True))
    facts=read(ROOT/'results/derive_1125_20261106/CORE_INPUTS1125.json')['union_facts'];kk=np.array(list(keys()),dtype=np.int16)
    pos=np.array([[(pow(int(u),-1,83)*(g-int(v)))%83 for g in range(83)] for k,u,v in kk],dtype=np.int16);rows=[]
    for model in models:
        clock('stage2_exact_core_design_before',model=model);rels=[];certs=[]
        unary_F=[f_support(model,k) for k in range(4)];assert all(x['status']=='SAT' for x in unary_F)
        admission=next(r for r in old['rows'] if r['id']==model);invariant_replay=[]
        for c in admission['invariant_cases']:
            obj=read(ROOT/c['artifact']['path']);ms,_=measures(obj['ciphertext'],COPIES);assert ms==obj['metrics'] and all(inv_checks(ms).values())
            invariant_replay.append(dict(case=c['case'],unchanged=True,pass_1054=True))
        for k in range(4):m,c=exact_relations(model,k);rels.append(m);certs.append(c)
        ok=np.ones(len(kk),dtype=bool);after=[]
        # The unary projection and every binary fact are solved jointly over
        # the full class. There is no independent score for each member.
        unary=np.ones(len(kk),dtype=bool)
        for f in facts:
            g,h,c,d=f['edge'];allowed=np.empty(len(kk),dtype=bool);ua=np.empty(len(kk),dtype=bool)
            for k in range(4):
                ix=kk[:,0]==k;mat=rels[k][c,d];allowed[ix]=mat[pos[ix,g],pos[ix,h]];ua[ix]=mat.any(axis=1)[pos[ix,g]]&mat.any(axis=0)[pos[ix,h]]
            unary&=ua;ok&=allowed;after.append(int(ok.sum()))
        kp=G/f'{model}_exact_core_keys.json';write(kp,kk[ok].astype(int).tolist())
        mask_replay=[]
        if ok.any():
            for witness in admission.get('completion_mask',admission['mask']):
                assert witness['status']=='SAT'
                cy=literal(model,[witness['k'],1,0],witness['plaintext'],switch=99);assert cy==witness['ciphertext'] and [x==y for x,y in zip(*cy)]==MASK
                mask_replay.append(dict(k=witness['k'],literal49mask=True))
        rows.append(dict(model=model,status='DEAD_241_CORE' if not ok.any() else 'OPEN_EXACT_EDGE_SCREEN',facts=241,unary_endpoint_facts=482,unary_survivors=int(unary.sum()),domain=27224,survivors=int(ok.sum()),after_each_fact=after,certificates=certs,keys=pin(kp),exact_individual_reachability=True,joint_whole_packet_feasibility=False,final_order=['UNARY_F','1054','EXACT_CORESCREEN241','LITERAL_MASKSAT49'],F=unary_F,invariant_replay=invariant_replay,mask_replay=mask_replay))
    write(R/f'EXACT_CORESCREEN{suffix}1137.json',dict(rows=rows,controls=pin(ctrlpath),Eye_reads=0,scope='Exact per-edge reachability and joint parameter intersection across all241facts; no common-source trajectory assumed. The later whole-packet census is still necessary.'))
    write(R/'CENSUS_DESIGNS1137.json',dict(models=[r['model'] for r in rows if r['survivors']],core_dead=[r['model'] for r in rows if not r['survivors']],all_admission=old['admitted'],key_domain_per_census=27224))
    clock('stage2_exact_core_complete');checkpoint('stage2 exact reachable physical relations and joint241fact class inversion')
if __name__=='__main__':main()
