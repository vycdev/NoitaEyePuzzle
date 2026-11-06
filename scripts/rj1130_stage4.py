"""Reduced exact naming checks, sealed full pilots, pushed freeze, Eye legality."""
from rj1130_sources import *
from rj1130_free_sat import *
CAP=600
# All11 have four feasible settings. Select the seven-distinct-action design:
# exact source-action deduplication is the cheapest sound free-name SAT target.
CHOSEN=['STABLE_EXTRACT']

def run(m,packet,label,cap=CAP):
    ip=G/f'inputs/{label}.json';write(ip,dict(ciphertext=packet));op=G/f'outputs/{label}.stdout';ep=G/f'outputs/{label}.stderr';start=time.monotonic();timed=False
    with op.open('w')as out,ep.open('w')as err:
        try:subprocess.run([sys.executable,str(ROOT/'scripts/rj1130_free_sat.py'),m,str(ip),label,str(cap)],stdout=out,stderr=err,check=True,timeout=cap+15)
        except subprocess.TimeoutExpired:timed=True
    obj=read(G/f'outputs/{label}.json')if not timed else dict(status='CAPPED',reason='own_child_watchdog',keys=0,witnesses=[],settings=[])
    for w in obj['witnesses']:assert literal_free_legal(m,w['mechanical'],w['naming'],packet)
    rec=dict(label=label,cap=cap,seconds=time.monotonic()-start,input=pin(ip),stdout=pin(op),stderr=pin(ep),output=pin(G/f'outputs/{label}.json')if not timed else None)
    return obj,rec

def controls():
    subprocess.run(['clang++','-O2','-std=c++17','-dynamiclib',str(ROOT/'scripts/rj1130_free_oracle.cpp'),'-o',str(G/'free_oracle.dylib')],check=True)
    rows=[]
    for i in range(6):
        m=CHOSEN[0];n=5;A=2;rng=random.Random(1130120000+i);naming=list(range(n));rng.shuffle(naming);k=i%4
        pt=[[rng.randrange(A)for _ in range(6+i%3)],[rng.randrange(A)for _ in range(5+i%2)]];base=encode(m,[k,1,0],pt,n,A);ct=[[naming[g]for g in r]for r in base]
        expected={(kk,tuple(nm))for kk in range(4)for nm in itertools.permutations(range(n))if literal_free(m,kk,nm,ct,n,A)is not None}
        o=enumerate_free(m,ct,f'free_reduced_{i}',20,n,A,verify_clauses=True);actual={(w['mechanical'],tuple(w['naming']))for w in o['witnesses']};assert o['status']=='COMPLETE'and actual==expected
        rows.append(dict(case=i,seed=1130120000+i,n=n,A=A,status='PASS',full480naming_tuples=True,keys=len(actual),all_sets_equal=True,verified_nogoods=o['verified_clauses']))
    faults=[]
    for c in range(2):
        bad=[[c,c]];premise=all(not(set(u[:27])&set(range(27)))for k in range(4)for u in actions(CHOSEN[0],k));assert premise
        # Small fault packets still have full83! naming, unlike reduced tests.
        o=enumerate_free(CHOSEN[0],bad,f'free_fault_{c}',30)
        assert o['status']=='COMPLETE'and not o['keys']
        faults.append(dict(case=c,premise='Safety wrapper pulls every reader from its disjoint complement; immediate repeated glyph impossible for all83!namings.',premise_proved_before_call=premise,status='PASS',settings=o['settings']))
    write(R/'FREE_CONTROLS1130.json',dict(status='PASS',reduced=rows,proven_faults=faults))

def pilot():
    clock('stage4_before');controls()
    counts=collections.Counter(r['model']for r in read(R/'REJOIN1130.json')['rows']if r['strong']['status']=='FEASIBLE')
    write(R/'PILOT_FREEZE1130.json',dict(before_fresh_plants=True,selected=CHOSEN,feasible_settings=dict(counts),selection='All11tie at4feasible settings. Select one (at most3permitted): STABLE_EXTRACT has only7distinct action tables, reducing decoder-theory work. One complete9packet arm at600s fits remaining stage budget; no outcome selection.',domain='All83!shared bijective initial namings and4mechanical settings; no source/copy/language constraints.',cap_seconds=CAP,per_setting_budget='Equal quarters of600s including solver construction; one thread.',plant_seeds=[1130200000+100*MODELS.index(m)+c for m in CHOSEN for c in range(2)],null_seeds=[1130250000+100*MODELS.index(m)+c for m in CHOSEN for c in range(2)],files=[pin(ROOT/'scripts'/s)for s in ['rj1130_free_sat.py','rj1130_free_oracle.cpp','rj1130_stage4.py']],power_rule='Both blind plants return true full naming among physically legal solutions. Capped calls without truth found fail power; invariant membership is not recovery. No input/seed/key redraw.',null_law=pin(ROOT/'scripts/m86_1084_nulls.py'),sealing='Generate input and answers in distinct owned directories. Solver subprocess receives only ciphertext path and does not read answers. Seal entire solver output before evaluator loads answer for grading. Controller and author know model/generator; no process-ACL isolation claim.'))
    checkpoint('stage4 free naming solver controls and sealed pilot freeze')
    pilots=[]
    for m in CHOSEN:
        d=MODELS.index(m);inputs=[]
        for c in range(2):
            p=plant(m,c,1130200000+100*d+c,free=True);ap=G/f'answers/free_pilot_{m}_{c}.json';write(ap,p)
            ip=G/f'inputs/free_pilot_{m}_{c}.json';write(ip,dict(ciphertext=p['ciphertext']));inputs.append((c,ip,ap))
        # Both plant outputs are sealed before any grading.
        sealed=[]
        for c,ip,ap in inputs:
            clock('free_pilot_before',model=m,case=c);o,rec=run(m,read(ip)['ciphertext'],f'free_pilot_{m}_{c}');sealed.append((c,ap,o,rec));write(G/f'outputs/free_pilot_{m}_{c}.seal.json',dict(output=rec['output'],sealed_utc=dt.datetime.now(dt.timezone.utc).isoformat()))
        pr=[];nr=[]
        for c,ap,o,rec in sealed:
            p=read(ap);true=any(w['mechanical']==p['key']['mechanical']and w['naming']==p['key']['naming']for w in o['witnesses']);pr.append(dict(case=c,seed=p['seed'],status=o['status'],true_naming_found=true,legal_keys_found=o['keys'],call=rec))
            seed=1130250000+100*d+c
            try:
                nc,prov=strict_null(p['ciphertext'],seed);np=G/f'inputs/free_pilot_null_{m}_{c}.json';write(np,dict(ciphertext=nc,provenance=prov));clock('free_pilot_null_before',model=m,case=c);no,nrec=run(m,nc,f'free_pilot_null_{m}_{c}');nr.append(dict(case=c,seed=seed,status=no['status'],legal_keys_found=no['keys'],call=nrec,packet=pin(np)))
            except (ValueError,RuntimeError)as e:nr.append(dict(case=c,seed=seed,status='NULL_LAW_INFEASIBLE',failure=True,reason=str(e),no_redraw=True))
        pilots.append(dict(model=m,POWERED=all(r['true_naming_found']for r in pr),plants=pr,nulls=nr));write(R/'FREE_PILOT1130.json',dict(rows=pilots))
    clock('stage4_pilot_complete');checkpoint('stage4 sealed free naming pilot grades')

def eye():
    clock('stage4_freezeB_before')
    assert read(R/'FREE_CONTROLS1130.json')['status']=='PASS'
    assert read(R/'FREE_CERTIFICATES1130.json')['status']=='PASS'
    assert read(R/'FREE_RECHECK1130.json')['status']=='PASS'
    write(R/'FREEZE1130B.json',dict(before_Eye_arm=True,parent_freeze=pin(R/'FREEZE1130.json'),pilot_freeze=pin(R/'PILOT_FREEZE1130.json'),pilot=pin(R/'FREE_PILOT1130.json'),operators=CHOSEN,all4mechanical_settings=True,all83factorialnamings=True,cap_seconds=CAP,Eye_parent_null_seeds=list(range(1130300000,1130300004)),presentation_change=pin(R/'PRESENTATION_CHANGE1130.json'),independent_checks=pin(R/'FREE_CERTIFICATES1130.json'),presentation_recheck=pin(R/'FREE_RECHECK1130.json'),input_reuse='Reuse only step1130 single authenticated import; no new raw access.',verdicts=dict(DEAD='EverymechanicalSATmodel exhausts, no naming survives; independent nogood replay and UNSATcheck required before certified exclusion.',OPEN='Complete positive key count; allkeys independently reencrypt.',CAPPED='Any setting incomplete, even if no legalkey found. Counts are lowerbounds only.',REQUEST_DRAFT_1130_READY='Only powered capped runs with measured supported completion estimate <=40h; never submit.'),language_rule='Legality oracle alone; do not print or score fitted Eye decodes before a fresh owner gate passes.',files=[pin(ROOT/'scripts'/s)for s in ['rj1130_free_sat.py','rj1130_free_oracle.cpp','rj1130_stage4.py','rj1130_free_check.cpp','rj1130_free_certificate.py']]))
    checkpoint('FREEZE1130B free naming Eye arm after sealed pilot')
    rel=str((R/'FREEZE1130B.json').relative_to(ROOT));assert subprocess.check_output(['git','show','origin/main:'+rel])==(R/'FREEZE1130B.json').read_bytes()
    ct=read(G/'inputs/EYE_INPUT.json')['ciphertext'];nulls=read(R/'EYE_NULLS1130.json')['rows'];rows=[]
    for m in CHOSEN:
        clock('free_Eye_before',model=m);o,rec=run(m,ct,f'free_Eye_{m}');nr=[]
        for p in nulls:
            if p['status']!='GENERATED':nr.append(dict(case=p['case'],status=p['status']));continue
            clock('free_Eye_null_before',model=m,case=p['case']);nc=read(ROOT/p['packet']['path'])['ciphertext'];no,nrec=run(m,nc,f'free_Eye_null_{m}_{p["case"]}');nr.append(dict(case=p['case'],seed=p['seed'],status='CAPPED'if no['status']!='COMPLETE'else'OPEN'if no['keys']else'DEAD',legal_keys_found=no['keys'],key_count_kind=no.get('key_count_kind','lower_bound'),call=nrec))
        status='CAPPED'if o['status']!='COMPLETE'else'OPEN'if o['keys']else'DEAD';powered=next(p['POWERED']for p in read(R/'FREE_PILOT1130.json')['rows']if p['model']==m)
        rows.append(dict(model=m,status=status,legal_keys_found=o['keys'],key_count_kind=o.get('key_count_kind','lower_bound'),call=rec,POWERED=powered,nulls=nr,request_draft_ready=False,request_reason='No powered completion-time estimate; learned-candidate rate is not a bound on remaining search.'));write(R/'FREE_EYE1130.json',dict(rows=rows))
    clock('stage4_complete');checkpoint('stage4 free naming Eye and matched null verdicts')
if __name__=='__main__':
    if sys.argv[1]=='pilot':pilot()
    elif sys.argv[1]=='eye':eye()
