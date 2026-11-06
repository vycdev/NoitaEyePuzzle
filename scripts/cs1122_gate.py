"""Fresh crib-conditioned owner gate; never opens the actual Eye packet."""
from cs1122_evaluate import *
GATE_IDS=sorted(r['uid'] for r in read(R/'MEMBERS1122.json'))
def freeze():
    clock('stage3_before');pilot=read(R/'PILOT1122.json');assert pilot['gate_authorized'];rung=pilot['selected_rung']
    write(R/'GATE_FREEZE1122.json',dict(status='FROZEN_BEFORE_FRESH_GATE_SOURCE_OR_PLANTS',prior_pilot_gate_sketch='The pilot precursor mentioned8trialmembers. This fresh pre-generation gate freezes all40members to match the actual-input family; no gate sources, plants or outcomes have been accessed.',key_prior='Uniform40member draw; common random naming and balanced shuffled9/9/9map; one distinct reserved prose book per case.',source_candidates=GATE_CANDIDATES,runtime_files=[pin(ROOT/'scripts'/name) for name in ['cs1122_common.py','cs1122_solver.py','cs1122_sources.py','cs1122_language.py','cs1122_evaluate.py','cs1122_select.py']],rung=rung,shape=SHAPES[RUNGS.index(rung)],members=GATE_IDS,models=pin(R/'MEMBERS1122.json'),selection_adapter=pin(ROOT/'scripts/cs1122_select.py'),grading_adapter=pin(ROOT/'scripts/cs1122_evaluate.py'),controller=pin(Path(__file__)),plants=list(range(1122400000,1122400004)),nulls=list(range(1122450000,1122450004)),true_seconds=60,null_seconds=10,node_cap=10000000,solver=pin(ROOT/'scripts/cs1122_native.cpp'),binary=pin(G/'cribshare'),source_law=pin(ROOT/'scripts/cs1122_sources.py'),selector=pin(ROOT/'results/free_select_1076_20261105/SELECTOR1076.json'),scorer=pin(ROOT/'results/free_select_1076_20261105/SCORER1076.json'),selected='Unchanged SELECTOR1076maximum across every complete canonical key in all40trialmembers; exact ties resolved by text,uid,naming,map.',success='At least3/4cases:all40member searches decisive, planted key retained, selected text>=98%correct, every residual certified by exact reencryption under a legal key in the frozen40member puzzle model; planted and selected keys must reencrypt all nine messages exactly. All4null parents and all40trialmembers must have complete readable-free key sets. Empty qualifies; capped never qualifies. Owner98%plusprovenequivalence rule unchanged.',conditional_Eye='A pass authorizes only one actual-input run with the same solver, crib rung, budgets, menus, nulls and selector. FREEZE1122must be pushed before the sole Eye read.',pilot=pin(R/'PILOT1122.json'),Eye_reads=0))
    checkpoint('stage3 freeze fresh crib-conditioned owner gate before sources')
def inputs():
    clock('stage3_sources_before');f=read(R/'GATE_FREEZE1122.json');sources=[];attempts=[]
    for book in GATE_CANDIDATES:
        try:sources.append(fetch(book));print('GATE_SOURCE',book,sources[-1]['title'],flush=True)
        except Exception as ex:attempts.append(dict(book=book,error=repr(ex)))
        if len(sources)==4:break
    assert len(sources)==4
    members={r['uid']:r for r in read(R/'MEMBERS1122.json')};cases=[];nulls=[]
    for i in range(4):
        clock('stage3_parent_before',case=i);seed=1122400000+i;uid=random.Random(seed).choice(GATE_IDS);a=fragmented(members[uid]['model'],seed,[sources[i]['book']]);a['member_uid']=uid
        ans=G/f'gate/answer{i}.json';write(ans,a);p=G/f'gate/plant{i}.json';crib=[r[:n] for r,n in zip(a['plaintext'],f['shape'])];write(p,dict(ciphertext=a['ciphertext'],crib=crib,seed=seed))
        cases.append(dict(case=i,seed=seed,packet=pin(p),answer=pin(ans),parent_qualifies=True,books=a['books'],joins=BOUNDS[1:]))
    prepare_nulls()
    for i in range(4):
        parent=read(ROOT/cases[i]['packet']['path']);ct,cert=strict_null(parent['ciphertext'],1122450000+i);p=G/f'gate/null{i}.json';write(p,dict(ciphertext=ct,crib=parent['crib'],certificate=cert));nulls.append(dict(case=i,seed=1122450000+i,packet=pin(p),changes=cert['changes'],certificate=cert))
    write(R/'GATE_SOURCES1122.json',dict(books=sources,used_ids=[r['book'] for r in sources],attempts=attempts));res=read(R/'RESERVATIONS1122.json');res['used_ids']+= [r['book'] for r in sources];write(R/'RESERVATIONS1122.json',res)
    write(R/'GATE_INPUT_SEAL1122.json',dict(cases=cases,nulls=nulls,before_calls=True,qualifying49mask=True,separation='Same-executor procedural seal, no operating-system isolation. Outputs pushed before answers opened.'))
    clock('stage3_inputs_sealed',plants=4,nulls=4);checkpoint('stage3 seal fresh four gate plants and four matched nulls')
def calls():
    clock('stage3_calls_before');f=read(R/'GATE_FREEZE1122.json');seal=read(R/'GATE_INPUT_SEAL1122.json');members={r['uid']:r['model'] for r in read(R/'MEMBERS1122.json')};rows=[];skips=[]
    for kind,key,seconds in [('true','cases',60),('null','nulls',10)]:
        for i,packet in enumerate(seal[key]):
            x=read(ROOT/packet['packet']['path'])
            for uid in GATE_IDS:
                if (datetime.datetime.now(datetime.timezone.utc)-START).total_seconds()+seconds+2>8400:
                    skips.append(dict(kind=kind,case=i,uid=uid,reason='TIME_LIMIT: full gate cap cannot fit8400awake seconds'));continue
                r=run(members[uid],x['ciphertext'],f'gate_{kind}{i}_u{uid}',seconds=seconds,cap=10000000,allkeys=True,crib=x['crib']);rows.append(dict(rung=f['rung'],kind=kind,case=i,crib_index=0,uid=uid,result=compact(r)));print('GATE',kind,i,uid,r['status'],r['nodes'],round(r['wall_seconds'],3),flush=True)
    write(R/'GATE_OUTPUT_SEAL1122.json',dict(rows=rows,skips=skips,before_answers_opened=True));clock('stage3_outputs_sealed',calls=len(rows),skips=len(skips));checkpoint('stage3 seal all gate outputs before planted-answer evaluation')
def grade():
    clock('stage3_gate_evaluation_before');f=read(R/'GATE_FREEZE1122.json')
    for k in ['solver','binary','source_law','selector','scorer','models','selection_adapter','grading_adapter','controller']:assert sha(ROOT/f[k]['path'])==f[k]['sha256']
    for dep in f['runtime_files']:assert sha(ROOT/dep['path'])==dep['sha256']
    seal=read(R/'GATE_INPUT_SEAL1122.json');outputs=read(R/'GATE_OUTPUT_SEAL1122.json');rows=outputs['rows'];members={r['uid']:r['model'] for r in read(R/'MEMBERS1122.json') if r['uid'] in GATE_IDS}
    for p in seal['cases']+seal['nulls']:assert sha(ROOT/p['packet']['path'])==p['packet']['sha256']
    for r in rows:
        for k in ['input','output']:assert sha(ROOT/r['result'][k]['path'])==r['result'][k]['sha256']
    plants=grade_plants(seal,rows,members,f['rung'],phase='gate');nulls=[]
    for i,p in enumerate(seal['nulls']):
        ct=read(ROOT/p['packet']['path'])['ciphertext'];rr=[r for r in rows if r['kind']=='null' and r['case']==i];choice=next(v for v in read(R/'GATE_SELECTION_SEAL1122.json')['nulls'] if v['case']==i);artifact=choice['selection'];assert sha(ROOT/artifact['path'])==artifact['sha256'];selected_data=read(ROOT/artifact['path']);selected=selected_data['selected'];readable=selected_data['readable_candidates'];complete=len(rr)==40 and all(r['result']['status'] in ['COMPLETE','EMPTY'] for r in rr)
        nulls.append(dict(case=i,all40_decisive=complete,empty_calls=sum(r['result']['status']=='EMPTY' for r in rr),readable_candidates=readable,readable_free=complete and readable==0,selected=artifact))
    success=sum(p['gate_success'] for p in plants);passed=success>=3 and all(n['readable_free'] for n in nulls) and not outputs['skips']
    write(R/'GATE1122.json',dict(status='PASS' if passed else 'FAIL',passed=passed,rung=f['rung'],plants=plants,successes=success,nulls=nulls,Eye_authorized=passed,owner_rule_unchanged=True,readability='A27v3withunchangedSELECTOR1076; joined-source readability is reported independently of source correctness.',Eye_reads=0))
    clock('stage3_complete',passed=passed,successes=success);checkpoint('stage3 grade fresh owner gate exact equivalence and matched nulls')
if __name__=='__main__':dict(freeze=freeze,inputs=inputs,calls=calls,grade=grade)[sys.argv[1]]()
