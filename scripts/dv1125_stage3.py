"""Fresh sealed natural-prose pilot of the whole unknown-codebook loop."""
from dv1125_sources import *
def pushed(p):
    b=subprocess.check_output(['git','show','origin/main:'+str(p.relative_to(ROOT))],cwd=ROOT);assert hashlib.sha256(b).hexdigest()==sha(p),'NOT_PUSHED'
def inputs():
    clock('stage3_inputs_before');assert read(R/'CONTROLS1125.json')['status']=='PASS';native_detector_build();language();books=fresh_sources();rows=[]
    for case,b in enumerate(books):
        seed=1125200000+case;rng=random.Random(seed);D=rng.sample(range(1,83),27);P=permutation(D);q=rng.randrange(83);sig=rng.sample(range(83),83)
        pt,prov,copies=source_join(D,P,q,seed,(ROOT/b['normalized']['path']).read_text());ct=encode(D,P,q,pt,sig)
        try:nul,cert=strict_null(ct,1125250000+case)
        except ValueError as e:nul=None;cert=json.loads(str(e))
        except RuntimeError as e:nul=None;cert=dict(status='NULL_BUILD_ATTEMPT_CAP',seed=1125250000+case,error=str(e),no_redraw=True)
        ans=G/f'answers/pilot{case}.json';ip=G/f'inputs/pilot_plant{case}.json';np_=G/f'inputs/pilot_null{case}.json'
        write(ans,dict(seed=seed,D=D,P=P,q=q,naming=sig,plaintext=pt,provenance=prov,copies=copies));write(ip,dict(ciphertext=ct));write(np_,dict(ciphertext=nul,status=cert.get('status','CONSTRUCTED')))
        write(R/f'NULLCERT_pilot{case}_1125.json',cert)
        rows.append(dict(case=case,seed=seed,book=b['book'],plant=pin(ip),null=pin(np_),answer=pin(ans),source=pin(ROOT/b['normalized']['path']),null_status=cert.get('status','CONSTRUCTED')))
    write(R/'PILOT1125.json',dict(cases=rows,rung='G1',packet_budget_seconds=360,master_call_cap=120,census_cap=25,extractor_cap=60,seeds=list(range(1125200000,1125200004)),null_seeds=list(range(1125250000,1125250004)),master_seed_facts=[],source_law='Inherited1054/1076verbatim prose windows/copies, disclosed first49joins; one randomG1codebook per seed, no redraw.',success='>=3/4plants converge to a complete census retaining the planted full key and select>=98%with residual equivalence and exact reencryption;>=3/4strictnulls masterUNSAT or COMPLETE without readableSELECTOR1076candidate. All caps and infeasible nulls fail.',before_calls=True,separation='Same-executor procedural separation; no OS or independent-human blindness.'))
    clock('stage3_inputs_sealed');checkpoint('stage3 seal four plant and four strict-null inputs before loop calls')
def run():
    clock('stage3_calls_before');pushed(R/'PILOT1125.json');rows=[]
    for case in read(R/'PILOT1125.json')['cases']:
        for kind in ['plant','null']:
            label=f'pilot_{kind}{case["case"]}';ip=ROOT/case[kind]['path'];x=read(ip)
            if x['ciphertext'] is None:
                obj=dict(verdict=x['status'],iterations=[],iteration_count=0,timing=dict(master=0,census=0,extractor=0),seconds=0,target=None,learned_fact_count=0);write(G/f'outputs/{label}.loop.json',obj);rec=None
            else:
                rec=child(label+'_loop',[sys.executable,str(ROOT/'scripts/dv1125_loop.py'),str(ip),label,'360'],360)
                obj=rec['result'] if rec['status']=='RETURNED' else dict(verdict=rec['status'],iterations=[],iteration_count=0,timing={},seconds=rec['seconds'],target=None)
                write(G/f'outputs/{label}.sealed.json',obj)
            rows.append(dict(case=case['case'],kind=kind,output=pin(G/f'outputs/{label}.loop.json') if (G/f'outputs/{label}.loop.json').exists() else pin(G/f'outputs/{label}.sealed.json'),verdict=obj['verdict'],iteration_count=obj.get('iteration_count',0),seconds=obj.get('seconds'),timing=obj.get('timing'),child=pin(G/f'outputs/{label}_loop.child.json') if rec else None))
            write(R/'PILOT_CALLS1125.json',dict(rows=rows));clock('stage3_call_complete',label=label,verdict=obj['verdict'])
    write(R/'OUTPUT_SEAL1125.json',dict(rows=rows,all_outputs_before_answers=True));checkpoint('stage3 seal every pilot loop output before grading')
def grade():
    clock('stage3_grade_before');pushed(R/'OUTPUT_SEAL1125.json');rows=[];seal=read(R/'OUTPUT_SEAL1125.json')
    for case in read(R/'PILOT1125.json')['cases']:
        pc=next(r for r in seal['rows'] if r['case']==case['case'] and r['kind']=='plant');nc=next(r for r in seal['rows'] if r['case']==case['case'] and r['kind']=='null')
        plant=read(ROOT/pc['output']['path']);nul=read(ROOT/nc['output']['path']);ans=read(ROOT/case['answer']['path']);ct=read(ROOT/case['plant']['path'])['ciphertext'];target=plant.get('target');true=False;correct=0;reencrypt=False
        aw=dict(key=ans['q'],naming=ans['naming'],text=ans['plaintext']);assert literal_reencrypt(ans['P'],ans['D'],ct,aw)
        if target:
            c=target['census'];w=c.get('selected')
            for line in (ROOT/c['key_file']).read_text().splitlines():
                k=json.loads(line);assert literal_reencrypt(target['P'],target['D'],ct,k)
                true |= target['D']==ans['D'] and k==aw
            if w:
                correct=sum(a==b for a,b in zip(sum(ans['plaintext'],[]),sum(w['text'],[])));reencrypt=literal_reencrypt(target['P'],target['D'],ct,w)
        plant_ok=bool(target) and true and correct>=math.ceil(.98*sum(L)) and reencrypt
        null_target=nul.get('target');readable=False
        if null_target:
            w=null_target['census'].get('selected');readable=bool(w) and bool(features(w['text'])['accepted_v3'])
        null_ok=nul['verdict']=='CLASS_DEAD' or (nul['verdict']=='OPEN' and not readable)
        rows.append(dict(case=case['case'],plant_verdict=plant['verdict'],true_key_retained=true,correct=correct,total=sum(L),selected_reencrypts=reencrypt,residuals_certified=reencrypt,plant_success=plant_ok,null_verdict=nul['verdict'],null_readable=readable,null_success=null_ok,plant_iterations=pc['iteration_count'],null_iterations=nc['iteration_count'],plant_timing=pc['timing'],null_timing=nc['timing']))
    np_=sum(r['plant_success'] for r in rows);nn=sum(r['null_success'] for r in rows);power=np_>=3 and nn>=3
    write(R/'POWER1125.json',dict(verdict='POWERED' if power else 'DERIVE_WALL',POWERED=power,plant_successes=np_,null_successes=nn,rows=rows,owner_gate_credit=0,Eye_packet_imports=0,Eye_loop_authorized=power))
    clock('stage3_complete',verdict='POWERED' if power else 'DERIVE_WALL');checkpoint('stage3 pilot grading and measured loop anatomy')
if __name__=='__main__':globals()[sys.argv[1]]()
