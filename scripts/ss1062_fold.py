"""Fresh FOLD4 qualification,pilot,gate and single-use exhaustive Eye tail."""
from ss1062_source import *
from ss1062_nulls import null
from ss1062_check import check_call
import ss1062_oracle as oracle
MODEL='FOLD4'
PILOT_BOOKS=[61016,61017]
GATE_BOOKS=[61000,61021,61025,61029]

def allowed():
    p=read(R/'P1_PILOT1062.json')
    assert p['verdict']=='MARKS_NO_GAIN' or (R/'P1_STAGE4_STATUS1062.json').exists() or (R/'P1_GATE1062.json').exists(),'P1 stages not concluded'

def controls():
    allowed();clock('stage5_fold_controls_before')
    subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts/ss1062_engine.cpp'),'-o',str(G/'engine')],check=True)
    subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts/ss1062_independent.cpp'),'-o',str(G/'independent')],check=True)
    reduced=[];fixtures=[];mutants=[];truths=[]
    quotient=action_quotient_audit(MODEL);assert quotient['canonical_keys']==20169
    small=list(canonical_keys(MODEL,17,5))
    for i in range(12):
        rng=random.Random(1062700000+i);key=list(rng.choice(small));plain=[[rng.randrange(5) for _ in range(n)] for n in [3,2]]
        cipher=oracle.replay(MODEL,key,plain,17,5)
        if i%3==2:cipher[-1][-1]=(cipher[-1][-1]+1)%17
        expected,witnesses=oracle.forward_set(MODEL,cipher)
        out,call=solve(MODEL,cipher,f'fold_reduced_{i}',17,5)
        assert out['keys']==expected and out['witnesses']==witnesses,('COMPLETE_WITNESS_MISMATCH',i)
        check=check_call(call);fixtures.append((cipher,expected,witnesses));reduced.append(dict(case=i,keys=len(expected),call=call,independent=check))
    for fault,name in [(1,'wrong turn/action order'),(2,'missing body reset'),(3,'ignored final observed label')]:
        for i,(cipher,expected,witnesses) in enumerate(fixtures):
            out,call=solve(MODEL,cipher,f'fold_fault_{fault}_{i}',17,5,fault)
            mutants.append(dict(fault=fault,name=name,case=i,caught=out['keys']!=expected or out['witnesses']!=witnesses,
               same_key_set=out['keys']==expected,different_text_witness_set=out['witnesses']!=witnesses,call=call))
    fault_summary=[dict(fault=f,caught=sum(r['caught'] for r in mutants if r['fault']==f),
      key_only_misses=sum(r['same_key_set'] and r['different_text_witness_set'] for r in mutants if r['fault']==f)) for f in [1,2,3]]
    assert all(x['caught'] for x in fault_summary),'FAILED_CONTROL'
    assert fault_summary[0]['key_only_misses']>0,'MISSING_REQUESTED_FAULT_CLASS'
    whole=list(canonical_keys(MODEL))
    for i in range(4):
        rng=random.Random(1062710000+i);key=list(rng.choice(whole));plain=[[rng.randrange(27) for _ in range(n)] for n in L]
        cipher=oracle.replay(MODEL,key,plain);assert encode(MODEL,key,plain)==cipher
        out,call=solve(MODEL,cipher,f'fold_full_truth_{i}',key=key)
        assert out['keys']==[key] and out['plaintext']==plain and oracle.literal_decode(MODEL,key,cipher)==plain
        truths.append(dict(case=i,characters=1027,reencrypted=1027,call=call))
        if i==0:
            tick=time.monotonic();out,price=solve(MODEL,cipher,'fold_whole_domain_price');check=check_call(price)
            assert key in out['keys'];forecast=5*(time.monotonic()-tick)+5
    # Freeze the report-only readability card before either recovery cohort.
    import shutil
    prior=ROOT/'results/marathon82_1061_20261105/generated/books'
    for bid in [11,84]:
        for name in [f'pg{bid}.txt',f'A27_{bid}.txt']:
            if (prior/name).exists():shutil.copyfile(prior/name,G/'books'/name)
    from ss1062_readability import prepare
    prepare()
    write(R/'FOLD_CONTROLS1062.json',dict(status='PASS',fresh_seed_namespace='1062700000and1062710000',reduced=reduced,mutants=mutants,
       fault_summary=fault_summary,truths=truths,quotient=quotient,forecast_parent_plus4null_seconds=forecast,price=price,price_independent=check,
       binary=pin(G/'engine'),independent_binary=pin(G/'independent'),source=pin(ROOT/'scripts/ss1062_engine.cpp'),
       admission='Fresh qualification,not regrading1061. Every reduced complete key-and-text set compared against forward enumeration of every source word/canonical key; full truths physically replay. Wrong-order same-key/different-text cases explicitly required.'))
    clock('stage5_fold_controls_complete',complete_sets=len(reduced),fault_summary=fault_summary,truths=len(truths),forecast=forecast)
    checkpoint('qualify FOLD4 on fresh complete key-and-text controls')

def frozen(phase):
    allowed();clock(f'stage5_fold_{phase}_freeze_before')
    assert read(R/'FOLD_CONTROLS1062.json')['status']=='PASS'
    if phase=='gate':assert read(R/'FOLD_PILOT1062.json')['status']=='PILOT_PASS'
    books=PILOT_BOOKS if phase=='pilot' else GATE_BOOKS;meta=read(R/'SOURCE_PREFLIGHT1062.json');byid={b['book']:b for b in meta['books']}
    assert all(not byid[b]['hash_overlap_prior'] and byid[b]['language']=='English' for b in books)
    assert not set(books)&set(read(R/'RESERVATIONS1062.json')['forbidden_union'])
    f=dict(model=MODEL,phase=phase,before_generation=True,books=books,source_books=[byid[b] for b in books],
      controls=pin(R/'FOLD_CONTROLS1062.json'),readability_card=pin(R/'READABILITY_CARD1062.json'),binary=pin(G/'engine'),independent_binary=pin(G/'independent'),
      code=[pin(ROOT/'scripts'/n) for n in ['ss1062_common.py','ss1062_models.py','ss1062_deck.py','ss1062_source.py','ss1062_oracle.py','ss1062_engine.cpp','ss1062_independent.cpp','ss1062_nulls.py','ss1062_check.py','ss1062_fold.py','ss1062_readability.py']],
      per_call_cap_seconds=60,workers=1,framing=L,alphabet=ALPH,canonical_keys=20169,plants=4,nulls=4,
      source_law='Frozen1061natural-window source law.36exact opening forks and18shifted34character source copies; same Eye lengths. Explicit window seams. No49-cell Eye rejoin conditioning,source/key redraw or claim of literal whole-document prose.',
      seeds='1062800000+i source,1062810000+i key,1062820000+i null' if phase=='pilot' else '1062830000+i source,1062840000+i key,1062850000+i null',
      selection='Lexicographically first legal canonical key; full legal key/text census.No crib,LM,source identity,offset or plaintext reaches solver.',
      success=('4of4' if phase=='pilot' else 'atleast3of4')+'owner recoveries:>=98%correct,each residual certified by exact independent same-ciphertext legal key/text replay; unique plaintext classes need exact. All9 messages reencryption. Nulls0legal emissions.',
      seal='All8primary and8independent output packets sealed before evaluator answers reopened; same-executor procedural separation,not OS-enforced/human blindness.')
    write(R/f'FOLD_{phase.upper()}_FREEZE1062.json',f);checkpoint(f'freeze fresh FOLD4 {phase} before source/key generation')

def phase(phase):
    allowed();clock(f'stage5_fold_{phase}_before');prefix='FOLD_'+phase.upper();f=read(R/f'{prefix}_FREEZE1062.json')
    for p in f['code']:assert sha(ROOT/p['path'])==p['sha256']
    assert not (R/f'{prefix}_INPUT_SEAL1062.json').exists(),'COHORT_ALREADY_CONSUMED'
    base=1062800000 if phase=='pilot' else 1062830000;entries=[];keys=list(canonical_keys(MODEL))
    for i in range(4):
        plain,src=plant(f['books'][i%len(f['books'])],base+i);key=list(random.Random(base+10000+i).choice(keys));ct=encode(MODEL,key,plain);assert ct==oracle.replay(MODEL,key,plain)
        ff=facts(ct);assert ff['doubles']==0 and ff['copies']==18 and ff['forks']==36 and ff['labels']==83,ff
        ip=G/f'inputs/fold_{phase}_{i}.json';ap=G/f'answers/fold_{phase}_{i}.json';np=G/f'inputs/fold_{phase}_{i}_null.json'
        write(ip,dict(ciphertext=ct));write(ap,dict(plaintext=plain,key=key,source=src));child,cert=null(ct,base+20000+i);write(np,dict(ciphertext=child));cp=R/f'{prefix}_NULL_{i}_1062.json';write(cp,cert)
        entries.append(dict(case=i,input=pin(ip),answer=pin(ap),null=pin(np),facts=ff,certificate=pin(cp)))
    write(R/f'{prefix}_INPUT_SEAL1062.json',dict(entries=entries,generated_before_any_solver=True))
    outputs=[]
    for kind in ['null','input']:
        for e in entries:
            clock(f'stage5_fold_{phase}_before_call',case=e['case'],kind=kind)
            ct=read(ROOT/e[kind]['path'])['ciphertext'];out,call=solve(MODEL,ct,f'fold_{phase}_{e["case"]}_{kind}');check=check_call(call)
            outputs.append(dict(case=e['case'],kind=kind,call=call,independent=check,keys=len(out['keys'])))
    write(R/f'{prefix}_OUTPUT_SEAL1062.json',dict(outputs=outputs,all_outputs_sealed_before_answer_reveal=True))
    grades=[]
    for e in entries:
        ans=read(ROOT/e['answer']['path']);ct=read(ROOT/e['input']['path'])['ciphertext'];rec=next(o for o in outputs if o['case']==e['case'] and o['kind']=='input');out=read(ROOT/rec['call']['output']['path'])
        assert ans['key'] in out['keys'];plain=out['plaintext'];selected=out['selected_key'];total=sum(map(len,ans['plaintext']));correct=sum(x==y for a,b in zip(plain,ans['plaintext']) for x,y in zip(a,b));classes=set()
        for w in out['witnesses']:
            assert oracle.replay(MODEL,w['key'],w['plaintext'])==ct;classes.add(tuple(map(tuple,w['plaintext'])))
        assert oracle.replay(MODEL,ans['key'],ans['plaintext'])==ct
        valid=oracle.replay(MODEL,selected,plain)==ct;exact=correct==total
        grades.append(dict(case=e['case'],correct=correct,total=total,accuracy=correct/total,exact=exact,legal_keys=len(out['keys']),plaintext_classes=len(classes),
          valid_reencryption=valid,residual_equivalence_certified=valid,pass_owner=valid and correct/total>=.98 and (len(classes)>1 or exact),
          certificate='Planted and selected lawful keys independently encrypt every1027cell identically. All legal plaintext classes exhaustively enumerated; if class count1 exact text required.'))
    passes=sum(g['pass_owner'] for g in grades);null_keys=sum(o['keys'] for o in outputs if o['kind']=='null');threshold=4 if phase=='pilot' else 3
    write(R/f'{prefix}1062.json',dict(status=phase.upper()+'_PASS' if passes>=threshold and null_keys==0 else phase.upper()+'_FAIL',owner_passes=passes,exact=sum(g['exact'] for g in grades),null_emissions=null_keys,null_readable=0 if not null_keys else 'EMISSION_BLOCKS',grades=grades,outputs=pin(R/f'{prefix}_OUTPUT_SEAL1062.json')))
    clock(f'stage5_fold_{phase}_complete',passes=passes,null_emissions=null_keys);checkpoint(f'complete sealed FOLD4 {phase} and independent full census checks')

def eye_freeze():
    clock('stage5_fold_eye_freeze_before');assert read(R/'FOLD_GATE1062.json')['status']=='GATE_PASS'
    f=read(R/'FOLD_GATE_FREEZE1062.json');assert read(R/'FOLD_CONTROLS1062.json')['forecast_parent_plus4null_seconds']<1500
    write(R/'FOLD_EYE_FREEZE1062.json',dict(code=f['code'],model=MODEL,gate=pin(R/'FOLD_GATE1062.json'),gate_freeze=pin(R/'FOLD_GATE_FREEZE1062.json'),binary=f['binary'],independent_binary=f['independent_binary'],
       packet_sha256=PACKET_SHA,domain=20169,nulls=4,null_seeds='1062900000+i',caps=dict(primary=60,independent=60,total=1500),
       rule='All4actual-parent nulls searched independently and sealed/pushed before exactly1parent primary full20169census+1independent verification.0legal-null-emission requirement. First legal Eye witness triggers inspection; report every text,raw card and exact replay. No tuning/retries.' ))
    checkpoint('freeze single-use FOLD4 Eye tail after fresh passing owner gate')

def eye():
    clock('stage5_fold_eye_before');f=read(R/'FOLD_EYE_FREEZE1062.json')
    assert not (R/'FOLD_EYE_ACCESS1062.json').exists()
    for p in f['code']:assert sha(ROOT/p['path'])==p['sha256']
    rel=str((R/'FOLD_EYE_FREEZE1062.json').relative_to(ROOT));assert subprocess.check_output(['git','hash-object',rel],text=True).strip()==subprocess.check_output(['git','rev-parse','origin/main:'+rel],text=True).strip()
    write(R/'FOLD_EYE_ACCESS1062.json',dict(status='STARTED',utc=dt.datetime.now(dt.timezone.utc).isoformat(),packet_prior_read='Stage1ciphertext-only screen; no prior1062key fit'))
    raw=(G/'inputs/framed_eye.json').read_bytes();assert hashlib.sha256(raw).hexdigest()==PACKET_SHA;ct=json.loads(raw)['ciphertext'];nulls=[];tick=time.monotonic()
    for i in range(4):
        clock('stage5_fold_eye_before_null',case=i);child,cert=null(ct,1062900000+i);cp=R/f'FOLD_EYE_NULL_{i}_1062.json';write(cp,cert)
        out,call=solve(MODEL,child,f'fold_eye_null_{i}');check=check_call(call);nulls.append(dict(case=i,keys=len(out['keys']),call=call,independent=check,certificate=pin(cp)))
    write(R/'FOLD_EYE_NULL_SEAL1062.json',dict(nulls=nulls,all_before_parent=True));checkpoint('seal FOLD4 actual-parent nulls before single Eye census')
    if any(n['keys'] for n in nulls):
        write(R/'FOLD_EYE1062.json',dict(status='BLOCKED_NULL_EMISSION',nulls=nulls,parent_calls=0));return
    clock('stage5_fold_eye_before_parent');out,call=solve(MODEL,ct,'fold_eye_parent');check=check_call(call);witnesses=[]
    if out['witnesses']:
        from ss1062_readability import features
        for w in out['witnesses']:
            assert oracle.replay(MODEL,w['key'],w['plaintext'])==ct;card=features(w['plaintext']);texts=[''.join(ALPH[x] for x in row) for row in w['plaintext']]
            print('EYE_TEXT',texts,'CARD',card,flush=True);witnesses.append(dict(key=w['key'],plaintext=texts,card=card,reencrypted=1027))
    write(R/'FOLD_EYE1062.json',dict(status='LEGAL_WITNESS_REVIEW' if witnesses else 'EYE_EMPTY',parent_calls=1,canonical_keys=20169,legal_keys=len(out['keys']),witnesses=witnesses,nulls=nulls,null_emissions=0,
       primary=call,independent=check,seconds=time.monotonic()-tick,readable=sum(w['card']['accepted_v3'] for w in witnesses),interpretation='Finite frozen FOLD4 recipe only. Empty parent/null supplies no contrast,no A83family exclusion,no SIGNAL.'))
    write(R/'FOLD_EYE_ACCESS1062.json',dict(status='COMPLETE',utc=dt.datetime.now(dt.timezone.utc).isoformat(),packet_sha256=PACKET_SHA));clock('stage5_fold_eye_complete',keys=len(out['keys']))
    checkpoint('complete single exhaustive FOLD4 Eye run and physical verification')

if __name__=='__main__':
    action=sys.argv[1]
    if action=='controls':controls()
    elif action in ['pilotfreeze','gatefreeze']:frozen(action.replace('freeze',''))
    elif action in ['pilot','gate']:phase(action)
    elif action=='eyefreeze':eye_freeze()
    elif action=='eye':eye()
