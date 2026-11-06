"""Exact full-domain legality census for the admitted context puzzle rules."""
from m95_1137_admission import *
@lru_cache(None)
def inverse_chart(b,k,n=83):
    row=[0]*n
    for i,x in enumerate(chart(b,k,n)):row[x]=i
    return tuple(row)
@lru_cache(None)
def inverse_context(model,k,b,c,n=83):
    row=[0]*(n-1)
    for i,x in enumerate(context_order(model,k,b,c,n)):row[x]=i
    return tuple(row)
def direct_decode(model,key,ct,n=83,A=27,switch=49):
    if model not in ROUND2:return decode(model,key,ct,n,A,switch)
    k,u,v=key;inv=pow(u,-1,n);M=n-1;mul=multiplier(k,M);im=pow(mul,-1,M);pt=[]
    for bod,row in enumerate(ct):
        s=initial(n,A);word=[]
        for t,g in enumerate(row):
            q,b,c,h,v0,v1,j,d,order,g1,g2,run,align=s
            physical=(inv*(g-v))%n
            z=inverse_chart(bod,k,n)[(physical-align)%n] if t>=switch else physical
            r=(z-q-1)%n
            if r==M:return None
            if model in ['PAIR_INVOLUTION','EUCLID_READER','DIGRAPH_WEAVE']:a=(im*inverse_context(model,k,b,c,n)[r])%M
            elif model=='CONTEXT_SLOPE':a=(pow(multiplier((b+1+k)%4,M),-1,M)*(r-(b+1)*(c+2)))%M
            elif model=='COCHAIN_POLY':a=(im*(r-(b+1)**2-k*(b+1)))%M
            elif model=='COCHAIN_TRIANGLE':a=(im*(r-(b+1)*(b+2)//2-k*((b+1)%3)))%M
            elif model=='LAG_DIFFERENCE':a=(im*r-b+c)%M
            else:a=(im*(r-(b+1)*(1+min(4,run))))%M
            if a>=A:return None
            word.append(a);s=advance(model,k,s,a,physical,z,g,t,bod,n,A,switch)
        pt.append(word)
    return pt
def census(model,ct,label,n=83,A=27,switch=49,cap=60):
    tick=time.monotonic();solutions=[];tested=0;complete=True
    for key in keys(n):
        if tested%128==0 and time.monotonic()-tick>=cap:complete=False;break
        tested+=1;pt=direct_decode(model,key,ct,n,A,switch)
        if pt is not None:solutions.append(dict(key=key,plaintext=pt))
    path=G/f'outputs/{label}.json';write(path,dict(model=model,status='COMPLETE' if complete else 'CAPPED',tested=tested,solutions=solutions))
    rec=dict(model=model,label=label,status='COMPLETE' if complete else 'CAPPED',tested=tested,keys=len(solutions),cap=cap,seconds=time.monotonic()-tick,output=pin(path))
    with (R/'CALLS1137.jsonl').open('a') as f:f.write(json.dumps(rec,sort_keys=True)+'\n')
    return rec,solutions
def control_design(model,index):
    clock('stage3_controls_design_before',model=model)
    rows=[];records=[]
    for case in range(8):
        seed=1137030000+100*index+case;rng=random.Random(seed);n=5 if case%2==0 else 7;A=2;sw=2+case%3
        key=[case%4,1+rng.randrange(n-1),rng.randrange(n)];pt=[[rng.randrange(A) for _ in range(4+case%2)] for _ in range(2)];ct=literal(model,key,pt,n,A,sw)
        assert encode(model,key,pt,n,A,sw)==ct
        expected={tuple(kk):w for kk in keys(n) if (w:=literal_decode(model,kk,ct,n,A,sw)) is not None}
        rec,sol=census(model,ct,f'control_{model}_{case}',n,A,sw,60);actual={tuple(w['key']):w['plaintext'] for w in sol}
        assert rec['status']=='COMPLETE' and actual==expected,(model,case,'CONSUMER_SET_DISAGREEMENT')
        assert all(direct_decode(model,kk,ct,n,A,sw)==decode(model,kk,ct,n,A,sw) for kk in keys(n))
        path=G/f'answers/control_{model}_{case}.json';write(path,dict(model=model,seed=seed,n=n,A=A,switch=sw,key=key,plaintext=pt,ciphertext=ct))
        rows.append(dict(case=case,seed=seed,all_keys=4*n*(n-1),legal_keys=len(sol),exact_sets_equal=True,call=rec,artifact=pin(path)));records.append((ct,sol,n,A,sw))
    full=[]
    for case in range(2):
        seed=1137040000+100*index+case;rng=random.Random(seed);key=[rng.randrange(4),rng.randrange(1,83),rng.randrange(83)];pt=[[rng.randrange(27) for _ in range(l)] for l in L];ct=literal(model,key,pt)
        assert encode(model,key,pt)==ct and not any(x==y for row in ct for x,y in zip(row,row[1:]))
        path=G/f'answers/full_{model}_{case}.json';write(path,dict(model=model,seed=seed,key=key,plaintext=pt,ciphertext=ct))
        rec,sol=census(model,ct,f'full_{model}_{case}',cap=60);assert rec['status']=='COMPLETE' and any(w['key']==key and w['plaintext']==pt for w in sol)
        assert all(literal(model,w['key'],w['plaintext'])==ct for w in sol)
        full.append(dict(case=case,seed=seed,true_key_retained=True,all_keys_reencrypt=True,characters=1027,call=rec,artifact=pin(path)));records.append((ct,sol,83,27,49))
    faults=[]
    for case in range(2):
        ct=copy.deepcopy(records[-1][0]);body=case;at=[0,49][case];ct[body][at+1]=ct[body][at]
        proof=dict(model=model,before_consumer=True,body=body,cells=[at,at+1],proof='Every raw increment is1..82. Within a chart, injectivity preserves inequality. At the49switch a fixed translation fixes the preceding raw site, so it also cannot repeat. A shared affine naming is injective. Thus any adjacent double is impossible for every key and every source.',independent_reduced_exhaustion=all(not any(x==y for x,y in zip(literal(model,[k,1,0],[list(word)],5,2,2)[0],literal(model,[k,1,0],[list(word)],5,2,2)[0][1:])) for k in range(4) for word in itertools.product(range(2),repeat=5)))
        assert proof['independent_reduced_exhaustion'];prem=R/f'FAULT_PREMISE_{model}_{case}_1137.json';write(prem,proof)
        rec,sol=census(model,ct,f'fault_{model}_{case}',cap=60);assert rec['status']=='COMPLETE' and not sol
        faults.append(dict(case=case,premise=pin(prem),call=rec,independently_proved_UNSAT=True))
    return dict(model=model,status='PASS',reduced=rows,full_size=full,faults=faults)
def main():
    clock('stage3_before');models=read(R/'ADMISSION_COMPLETE1137.json')['admitted']
    (R/'SOUNDNESS1137.md').write_text('''# Exact consumer soundness, before controls

For each source context the27readouts are distinct. Round2uses an ordered permutation of82increments or a unit affine rank map, followed by addition of1in F83. Undo the output affine name, the fixed tail-chart translation and permutation, and subtract the previous raw state. The difference must be1..82. Undo the82rank permutation/unit, and accept exactly source ranks0..26. Update only that recovered source history. This inverse is equivalent to forward enumeration of all27source columns; all27224mechanical/naming tuples are enumerated without language pruning. Caps are UNKNOWN. Every reported full key independently re-encrypts all messages. The source alphabet is fixed A27; this checker never claims unrestricted83!naming.

Controls compare complete key/plaintext sets for eight reduced packets per admitted design with a separate forward-prefix source enumerator. Two full-size supplied-key packets per design must retain their true key. Two fault premises are proved before the census call: an adjacent double is impossible because all increments are nonzero and the chart switch fixes its preceding site. A disagreement stops that design as FAILED_CONTROL without stopping the rest.

Admission's241fact intersection uses the same sound local-state-envelope contract as CORESCREEN1133. Its passing tuples are necessary-screen survivors, not a claim of common reachable source trajectories; no exclusion was earned there. MASKSATsurvival has a full literal49-clock projected witness, without treating a whole-state rejoin as necessary. Complete Eye legality will start from every design's full27224tuples and does not assume copied plaintext or natural language.
''')
    rows=[]
    for index,model in enumerate(models):
        try:r=control_design(model,index)
        except AssertionError as e:r=dict(model=model,status='FAILED_CONTROL',reason=repr(e))
        rows.append(r);write(R/'CONTROLS1137.json',dict(rows=rows,passed=[x['model'] for x in rows if x['status']=='PASS']))
    clock('stage3_controls_complete',passed=[x['model'] for x in rows if x['status']=='PASS'])
    checkpoint('stage3 reduced exhaustive full-key and independently impossible fault controls')
if __name__=='__main__':main()
