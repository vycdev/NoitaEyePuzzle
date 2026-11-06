"""Frozen4+4 pilot, strict nulls, sealed selections and conditional owner gate."""
from fd3b_1153_campaign import *
from fd3b_1153_admin import before,bounded

def phase_arms(mode):
    return active() if mode=='pilot' else read(R/'POWER1153.json')['FULL_POWERED']

def builds():
    from fd3b_1153_nulls import prepare
    prepare()
    (G/'screen_metrics.dylib').write_bytes((G/'metrics125.dylib').read_bytes())

def gen_case(mode,i):
    plantbase=1150100000 if mode=='pilot' else 1150400000
    nullbase=1150150000 if mode=='pilot' else 1150450000
    books=read(R/'SOURCES1153.json')['books'];book=books[i+(0 if mode=='pilot' else 4)]
    pt,prov=prose(plantbase+i,book);assert pt is not None,prov;rows=[]
    for arm in phase_arms(mode):
        codec=arm['codec'];actual=codec.replace('MENU','ENGLISH' if i%2==0 else 'UNIFORM');layer=arm['layer'];key=draw_key(layer,plantbase+i);raw=raw_encode(actual,pt);defined=all(x<83 for x in flat(raw));ct=layer_encode(raw,layer,key) if defined else None;tag=f'{mode}_{codec}_{layer}_{i}'
        ip=G/f'inputs/{tag}.json';ap=G/f'answers/{tag}.json';write(ap,dict(seed=plantbase+i,book=book['book'],plaintext=pt,actual_codec=actual,key=key,source=prov,raw=raw));write(ip,dict(ciphertext=ct,undefined_reason=None if defined else 'QUINARY_PACK_OUTSIDE83'))
        np=None;cert=None
        if defined:
            assert independent_encode(actual,pt,layer,key)==ct;m=metrics(ct);contract=checks(m)|dict(printed_lengths=m['lengths']==L,defined=True);child,cert=make_null(ct,nullbase+i)
            if child is not None:np=G/f'inputs/null_{tag}.json';write(np,dict(ciphertext=child))
        else:m=dict(raw_lengths=list(map(len,raw)),illegal_trigrams=sum(x>=83 for x in flat(raw)));contract=dict(defined=False)
        cp=G/f'outputs/nullcert_{tag}.json';write(cp,cert or dict(status='NO_LEGAL_PARENT',reason='Frozen quinary packing is undefined; no legal strict null can be constructed, and no replacement draw is permitted.'))
        rows.append(dict(codec=codec,layer=layer,case=i,seed=plantbase+i,input=pin(ip),answer=pin(ap),defined=defined,metrics=m,source_contract=contract,source_contract_pass=all(contract.values()),null_seed=nullbase+i,null_input=pin(np) if np else None,null_certificate=pin(cp)))
    write(G/f'outputs/{mode}_case_{i}.json',dict(rows=rows))

def select(codec,layer,ip,op):
    p=read(ip)
    if p['ciphertext'] is None:o=dict(status='UNDEFINED_SOURCE_CONTRACT',reason=p['undefined_reason'])
    else:o=menu_solve(codec,p['ciphertext'],layer,45)
    write(op,o)

def grade_phase(mode):
    from fd3b_1153_readability import assess
    inputseal=R/('PILOT_INPUT_SEAL1153.json' if mode=='pilot' else 'GATE_INPUT_SEAL1153.json')
    outputseal=R/('PILOT_OUTPUT_SEAL1153.json' if mode=='pilot' else 'GATE_OUTPUT_SEAL1153.json')
    frozen(outputseal);calls=read(outputseal)['calls'];rows=[]
    for arm in phase_arms(mode):
        cases=[];nulls=[]
        for r in read(inputseal)['rows']:
            if (r['codec'],r['layer'])!=(arm['codec'],arm['layer']):continue
            a=read(ROOT/r['answer']['path'])
            for kind in ['plant','null']:
                c=next((x for x in calls if x['codec']==r['codec'] and x['layer']==r['layer'] and x['case']==r['case'] and x['kind']==kind),None)
                rec=dict(case=r['case'],status=c['status'] if c else 'NO_LEGAL_PARENT_NULL',source_contract_pass=r['source_contract_pass'])
                if c:
                    o=read(ROOT/c['output']['path'])
                    if o['status']=='SAT':
                        ct=read(ROOT/c['input']['path'])['ciphertext'];assert independent_encode(o['selected_codec'],o['plaintext'],r['layer'],o['key'])==ct
                        rec.update(literal_reencrypts=True,A27_v3=assess(o['plaintext']),selected_codec=o['selected_codec'])
                        if kind=='plant':
                            correct=sum(x==y for ar,br in zip(a['plaintext'],o['plaintext']) for x,y in zip(ar,br));same=list(map(len,a['plaintext']))==list(map(len,o['plaintext']))
                            rec.update(correct=correct,total=1027,selected_characters=sum(map(len,o['plaintext'])),exact_plaintext=o['plaintext']==a['plaintext'],residual_equivalence_certified=True,owner_success=same and correct>=1007)
                if kind=='plant':rec.setdefault('correct',0);rec.setdefault('total',1027);rec.setdefault('owner_success',False);cases.append(rec)
                else:rec['nonreadable']=rec['status']=='UNSAT' or rec['status']=='SAT' and not rec['A27_v3']['accepted_v3'];nulls.append(rec)
        good=sum(c['owner_success'] for c in cases);contract=sum(c['source_contract_pass'] for c in cases);strict=all(n['nonreadable'] for n in nulls) and len(nulls)==4
        passed=good>=3 and contract==4 and strict
        rows.append(dict(codec=arm['codec'],layer=arm['layer'],verdict=('FULL_POWERED' if mode=='pilot' else 'PASS') if passed else 'WALL' if mode=='pilot' else 'FAIL',source_contract_passes=contract,raw_owner_successes=good,owner_success_plants=sum(c['owner_success'] and c['source_contract_pass'] for c in cases),cases=cases,nulls=nulls,first_plant_WALL=not cases[0]['source_contract_pass']))
    if mode=='pilot':write(R/'POWER1153.json',dict(status='COMPLETE',rows=rows,FULL_POWERED=[dict(codec=r['codec'],layer=r['layer']) for r in rows if r['verdict']=='FULL_POWERED']))
    else:write(R/'OWNER_GATE1153.json',dict(status='COMPLETE',rows=rows,Eye_decodes_authorized=sum(r['verdict']=='PASS' for r in rows)))

def execute_phase(mode):
    for i in range(4):
        c=bounded('fd3b_1153_stage3.py',['gen_case',mode,str(i)]);assert c['status']=='DONE',c
    rows=[x for i in range(4) for x in read(G/f'outputs/{mode}_case_{i}.json')['rows']]
    prefix='PILOT' if mode=='pilot' else 'GATE'
    write(R/f'{prefix}_INPUT_SEAL1153.json',dict(status='SEALED_BEFORE_SOLVING',rows=rows))
    checkpoint(mode+' commit input and answer hashes before ciphertext only selection')
    calls=[]
    for r in rows:
        for kind,p in [('plant',r['input']),('null',r['null_input'])]:
            if p is None:continue
            op=G/f'outputs/{mode}_{r["codec"]}_{r["layer"]}_{r["case"]}_{kind}.json'
            c=bounded('fd3b_1153_stage3.py',['select',r['codec'],r['layer'],ROOT/p['path'],op]);assert c['status']=='DONE',c
            calls.append(dict(codec=r['codec'],layer=r['layer'],case=r['case'],kind=kind,input=p,output=pin(op),status=read(op)['status']))
    write(R/f'{prefix}_OUTPUT_SEAL1153.json',dict(status='SEALED_BEFORE_ANSWER_GRADING',calls=calls))
    checkpoint(mode+' commit all selected outputs before answer grading')
    c=bounded('fd3b_1153_stage3.py',['grade_phase',mode]);assert c['status']=='DONE',c
    checkpoint(mode+' per plant accuracy exact equivalence and strict null verdicts')

def run():
    before('stage3_before')
    c=bounded('fd3b_1153_stage3.py',['builds']);assert c['status']=='DONE',c
    c=bounded('fd3b_1153_readability.py');assert c['status']=='DONE',c
    freeze() # Inherited unchanged1150model/source/pilot settings, committed.
    execute_phase('pilot')
    power=read(R/'POWER1153.json')
    if power['FULL_POWERED']:
        write(R/'GATE_PROTOCOL1153.json',dict(status='FROZEN_BEFORE_FRESH_GATE',arms=power['FULL_POWERED'],books='Transferred1150books4..7, unexposed inpilot',plant_seeds=list(range(1150400000,1150400004)),null_seeds=list(range(1150450000,1150450004)),solver=pin(ROOT/'scripts/fd3b_1153_stage3.py'),budget_seconds=45,owner_rule=read(R/'PINS1153.json')['owner_rule']))
        checkpoint('freeze fresh owner gate after FULL_POWERED pilot')
        execute_phase('gate')
    else:
        write(R/'OWNER_GATE1153.json',dict(status='NOT_AUTHORIZED_AFTER_FIRST_PLANT_WALLS',Eye_decodes_authorized=0,rows=[dict(codec=r['codec'],layer=r['layer'],gate='NOT_RUN',reason='First plant violates frozen emitted source contract; all4pilot cases retained, no replacement draw.') for r in power['rows']],gate_seeds_reserved_unused=list(range(1150400000,1150400004)),gate_null_seeds_reserved_unused=list(range(1150450000,1150450004))))
    counts=read(R/'COUNTGATE1153.json')['unknown_tree_menus']
    write(R/'PRICED_DRAFT1153.json',dict(status='PILOT_WALLS_NO_GATE_CREDIT',rows=[dict(codec=r['codec'],layer=r['layer'],paid_key_count=next(c['paid_key_count'] for c in counts if (c['codec'],c['layer'])==(r['codec'],r['layer'])),per_case_solver_seconds=45,pilot_correct=[x['correct'] for x in r['cases']],source_contract_passes=r['source_contract_passes'],first_plant_WALL=r['first_plant_WALL'],conditioning=pin(R/'CONDITIONING1153.json'),next_requirement='A prospective natural source law emitting exact1027printed framing; preserve frozen source and never repair or redraw these pilot cases.') for r in power['rows']]))
    before('stage3_complete');checkpoint('stage3 pilot WALL priced drafts and owner gate not authorized')

if __name__=='__main__':
    op=sys.argv[1];args=sys.argv[2:]
    if op=='gen_case':gen_case(args[0],int(args[1]))
    else:globals()[op](*args)
