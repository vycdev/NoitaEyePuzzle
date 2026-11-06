"""Partial-source core certificates: forward C++ and inverse Python searches."""
from m95_1137_consumer import *
from m95_1137_mask_complete import relevant
def build_core():
    subprocess.run(['clang++','-O2','-std=c++17',str(ROOT/'scripts/m95_1137_core.cpp'),'-o',str(G/'core_check')],check=True)
def native_partial(model,observed,label,n=83,A=27,cap=30):
    assert all(len(row)<=49 for row in observed),'CORE_PREFIX_ONLY'
    inp=f'{n} {A} {ROUND2.index(model)} {len(observed)} {cap}\n'+'\n'.join(str(len(row))+' '+' '.join('-1' if x is None else str(x) for x in row) for row in observed)+'\n'
    ip=G/f'inputs/{label}.core.txt';ip.write_text(inp);tick=time.monotonic()
    proc=subprocess.run([str(G/'core_check')],input=inp,text=True,capture_output=True,timeout=cap+30,check=True);out=json.loads(proc.stdout);out['seconds']=time.monotonic()-tick
    if out['status']=='SAT':
        cy=literal(model,out['key'],out['plaintext'],n,A,switch=99)
        assert all(g is None or cy[b][t]==g for b,row in enumerate(observed) for t,g in enumerate(row))
    op=G/f'outputs/{label}.core.json';write(op,out);return out,dict(input=pin(ip),output=pin(op))
def inverse_source(model,key,s,g,t,n=83,A=27):
    k,u,v=key;M=n-1;q,b,c,h,v0,v1,j,d,order,g1,g2,run,align=s
    z=(pow(u,-1,n)*(g-v))%n;r=(z-q-1)%n
    if r==M:return None
    im=pow(multiplier(k,M),-1,M)
    if model in ['PAIR_INVOLUTION','EUCLID_READER','DIGRAPH_WEAVE']:a=(im*inverse_context(model,k,b,c,n)[r])%M
    elif model=='CONTEXT_SLOPE':a=(pow(multiplier((b+1+k)%4,M),-1,M)*(r-(b+1)*(c+2)))%M
    elif model=='COCHAIN_POLY':a=(im*(r-(b+1)**2-k*(b+1)))%M
    elif model=='COCHAIN_TRIANGLE':a=(im*(r-(b+1)*(b+2)//2-k*((b+1)%3)))%M
    elif model=='LAG_DIFFERENCE':a=(im*r-b+c)%M
    else:a=(im*(r-(b+1)*(1+min(4,run))))%M
    return (a,z) if a<A else None
def inverse_partial(model,observed,n=83,A=27,cap=90):
    tick=time.monotonic();nodes=0;tested=0
    for key in keys(n):
        if tested%128==0 and time.monotonic()-tick>cap:return dict(status='CAPPED',tested=tested,nodes=nodes,seconds=time.monotonic()-tick)
        tested+=1;texts=[];good=True
        for body,row in enumerate(observed):
            states={relevant(model,initial(n,A)):(initial(n,A),[])}
            for t,g in enumerate(row):
                nxt={}
                for s,word in states.values():
                    if g is None:
                        opts=[]
                        for a in range(A):p,z=emit(model,key[0],s,a,t,body,n,A,key[1],key[2],99);opts.append((a,z,(key[1]*p+key[2])%n))
                    else:
                        z=inverse_source(model,key,s,g,t,n,A);opts=[] if z is None else [(z[0],z[1],g)]
                    for a,z,glyph in opts:
                        ns=advance(model,key[0],s,a,z,z,glyph,t,body,n,A,99);nxt.setdefault(relevant(model,ns),(ns,word+[a]));nodes+=1
                states=nxt
                if not states:good=False;break
            if not good:break
            texts.append(next(iter(states.values()))[1])
        if good:return dict(status='SAT',key=key,plaintext=texts,tested=tested,nodes=nodes,seconds=time.monotonic()-tick)
    return dict(status='UNSAT',tested=tested,nodes=nodes,seconds=time.monotonic()-tick)
def controls(models):
    build_core();rows=[]
    for i,model in enumerate(models):
        for case,n in enumerate([5,7]):
            A=2;rng=random.Random(1137050000+100*i+case);pt=[[rng.randrange(A) for _ in range(5)]];key=[case%4,1,case];ct=literal(model,key,pt,n,A,99)
            partial=[[g if t!=2 else None for t,g in enumerate(ct[0])]]
            exhaustive_keys=[]
            for kk in keys(n):
                options=[literal(model,kk,[list(word)],n,A,99)[0] for word in itertools.product(range(A),repeat=5)]
                if any(all(g is None or cy[t]==g for t,g in enumerate(partial[0])) for cy in options):exhaustive_keys.append(kk)
            expected=bool(exhaustive_keys)
            out,pins=native_partial(model,partial,f'core_control_{model}_{case}',n,A,15);inv=inverse_partial(model,partial,n,A,30)
            assert out['status']==inv['status']==('SAT' if expected else 'UNSAT')
            bad=[[ct[0][0],ct[0][0]]];fault,pf=native_partial(model,bad,f'core_fault_{model}_{case}',n,A,15)
            exhaustive=True
            for kk in keys(n):
                for word in itertools.product(range(A),repeat=2):
                    cy=literal(model,kk,[list(word)],n,A,99)[0]
                    exhaustive &= all(x!=y for x,y in zip(cy,cy[1:]))
            assert exhaustive and fault['status']=='UNSAT'
            rows.append(dict(model=model,case=case,n=n,A=A,all_keys=4*n*(n-1),complete_literal_source_words=2**5,partial_exists=expected,exhaustive_key_count=len(exhaustive_keys),native=out,inverse=inv,fault=fault,artifacts=[pins,pf]))
    write(R/'CORE_CHECKER_CONTROLS1137.json',dict(status='PASS',rows=rows,code=pin('scripts/m95_1137_core.cpp'),binary=pin(G/'core_check')))
def minimal_core(model,ct):
    clock('stage4_core_before',model=model);prefix=None;initialcalls=[]
    for H in range(7, min(49,len(ct[0]))+1):
        observed=[ct[0][:H]];out,pins=native_partial(model,observed,f'{model}_prefix{H}',cap=30);initialcalls.append(dict(H=H,status=out['status'],artifacts=pins))
        if out['status']=='UNSAT':prefix=observed;break
        if out['status']=='CAPPED':return dict(model=model,status='CAPPED_CORE',initialcalls=initialcalls)
    if prefix is None:return dict(model=model,status='CAPPED_CORE',reason='No first49E1UNSATprefix; full-packet DEADremains valid, broader core extraction needs a larger priced run.',initialcalls=initialcalls)
    current=copy.deepcopy(prefix);trials=[]
    for t in range(len(current[0])-1,-1,-1):
        trial=copy.deepcopy(current);trial[0][t]=None;out,pins=native_partial(model,trial,f'{model}_delete{t}',cap=30)
        trials.append(dict(deleted=t,status=out['status'],artifacts=pins))
        if out['status']=='UNSAT':current=trial
        elif out['status']=='CAPPED':return dict(model=model,status='CAPPED_MINIMALITY',candidate=current,initialcalls=initialcalls,trials=trials)
    final,pf=native_partial(model,current,f'{model}_final_core',cap=30);assert final['status']=='UNSAT'
    independent=inverse_partial(model,current,cap=90)
    if independent['status']!='UNSAT':return dict(model=model,status='CAPPED_INDEPENDENT_CORE' if independent['status']=='CAPPED' else 'FAILED_CONTROL',core=current,independent=independent,artifacts=pf)
    deletions=[]
    for t,g in enumerate(current[0]):
        if g is None:continue
        trial=copy.deepcopy(current);trial[0][t]=None;out,pins=native_partial(model,trial,f'{model}_minimality{t}',cap=30);assert out['status']=='SAT'
        # An explicit independently re-encrypted legal key/path for every
        # one-cell deletion certifies minimality, without a naming quotient.
        deletions.append(dict(deleted=t,key=out['key'],plaintext=out['plaintext'],artifacts=pins))
    atoms=[[0,t,g] for t,g in enumerate(current[0]) if g is not None]
    return dict(model=model,status='DELETION_MINIMAL_INDEPENDENTLY_CHECKED',atoms=atoms,size=len(atoms),core=current,full_key_domain=27224,native_UNSAT=final,inverse_UNSAT=independent,one_cell_deletion_witnesses=deletions,initialcalls=initialcalls,trials=trials,final_artifacts=pf,scope='All four mechanical values and6806affine names; unknown removed cells branch over all27source letters. No crib, language, copied-source or observed-history assumption.')
if __name__=='__main__':
    clock('stage3_core_checker_controls_before');controls(read(R/'CENSUS_DESIGNS1137.json')['models']);clock('stage3_core_checker_controls_complete');checkpoint('stage3 qualify independent forward core checker on reduced exhaustive packets')
