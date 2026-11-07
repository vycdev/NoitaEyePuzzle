"""Frozen TC2 synthetic ladder, exact returned-key replay and sealed grades."""
from tc2_1165_source import *
from tc2_1165_runner import child
RUNGS=['K','A','N','OPEN_L24','OPEN_L12','R']
CODE=['tc2_1165_e1.cpp','tc2_1165_cnf.py','tc2_1165_common.py','tc2_1165_models.py','tc2_1165_source.py','tc2_1165_runner.py','tc2_1165_worker.py','tc2_1165_limit.py','tc2_1165_campaign.py','tc2_1165_readability.py','n1x995_source.py','n1x995_nulls.py','kc1152_models.py','lfn981_null_kernel.cpp','lfn981_null_detect.cpp']

def freeze():
    clock('stage1_freeze_before')
    c1=read(R/'CONTROLS_E1_final_1165.json');c2=read(R/'CONTROLS_CNF_1165.json');assert c1['status']==c2['status']=='PASS'
    race=dict(status='PASS',winner='E1',runner_up='CNF',rule='First full PASS wins: E1 completed first. Both formulations were required and tested; CNF remains available only for capped rungs.',encodings=[dict(engine=e,**{k:read(R/f'CONTROLS_{name}_1165.json')[k] for k in ('status','seconds','solver_seconds','peak_rss_bytes')}) for e,name in [('E1','E1_final'),('CNF','CNF')]])
    write(R/'RACE1165.json',race)
    f=dict(status='FROZEN_BEFORE_SYNTHETIC_PLANTS',utc=dt.datetime.now(dt.timezone.utc).isoformat(),model='TC2 fixed83cycle, reader3a, T0identity, canonical0/2even insertion swaps per other letter, exactno-double, free83label naming, emissionbeforeupdate, resetperbody',radius=2,source='Pure pinned n1x995 source: shared-opening natural corpus windows, nine lengths and18declared copied-window pairs; artificial seams disclosed; not unrestricted independent prose.',key_prior='Independent uniform legal even endpoints via insertion-polynomial sampling and no-double rejection; independent uniform83label naming.',selection='First complete legal SAT key. No language guidance. Every key physically re-encrypts exactly. All plant/null outputs for a rung sealed before grading.',owner_rule='>=1007/1027 correct and all residuals certified by selected/planted legal keys re-encrypting respective texts exactly to identical ciphertext. Exact required if plaintext uniqueness proved. Fresh gate>=3/4;3/4marginal; both matched nulls emit no readable text.',rungs=dict(K='Known key plus complete plaintext; exact physical control.',A='Naming and complete plaintext supplied; actions unknown.',N='Naming supplied; actions and all plaintext unknown.',OPEN_L24='Only min(24,bodyopeninglength) shared-opening plaintext characters supplied; naming unknown.',OPEN_L12='Only min(12,bodyopeninglength) shared-opening plaintext characters supplied; naming unknown.',R='Ciphertext only; naming/actions/plaintext unknown.'),rung_order=RUNGS,winner='E1',runner_up='CNF',caps=dict(control=120,control_rerun=600,ladder=600,R_plant0=900,TC4comparison=900),stage2_deadline_seconds=7800,stage3_deadline_seconds=9000,workers=2,threads_per_solver=1,memory=dict(child_hard_GiB=6,own_child_guard_MiB=5632,z3_managed_MiB=5000,monitor='libproc own child only; retry once then self_report fallback; no setrlimit'),null_law='Unchanged904/759 strict parent null: histograms, openings/forks, no doubles, all detected parent isomorphs/borders and planted source-copy pairs preserved. No new seed substituted.',seeds=read(R/'RESERVATIONS1165.json'),counts=pin(R/'COUNTS1165.json'),race=pin(R/'RACE1165.json'),implementation=[pin(ROOT/'scripts'/p) for p in CODE],build=pin(R/'BUILD_E1_1165.json'),binary=pin(G/'e1'),null_binary=pin(G/'null995.dylib'),readability=pin(R/'READABILITY1165.json'),blinding='Separate input/answer files and procedural single-executor sealing; no OS-level or independent-human blindness claimed.',schedule='Two numerical children at most. Both plants run even when one walls. Winner precedes runner-up; runner-up used only on capped rungs. Matched nulls run for candidate-powered rungs first; remaining nulls and capped-rung comparisons receive remaining stage2time. Every unrun call is enumerated. Leftover time after stage4 goes to synthetic fallback, never a second Eye fit.')
    write(R/'DECODER_FREEZE1165.json',f);clock('stage1_checkpoint')

def check_freeze():
    f=read(R/'DECODER_FREEZE1165.json')
    for p in f['implementation']:assert pin(ROOT/p['path'])==p,('FROZEN_CODE_CHANGED',p['path'])
    assert pin(G/'e1')==f['binary'] and pin(G/'null995.dylib')==f['null_binary'];return f

def null_case(kind,seed,name):
    inp=read(G/f'inputs/{kind}.json');meta=read(G/f'inputs/{kind}_meta.json')
    got,rec=child('NULL',dict(parent=inp['ciphertext'],seed=seed,pairs=meta['pairs'],cap=30),name+'_build',30)
    assert got['status']=='PASS',('STRICT_NULL_GENERATION',got)
    write(G/f'inputs/{name}.json',dict(ciphertext=got['ciphertext']));return dict(input=pin(G/f'inputs/{name}.json'),certificate=pin(G/f'outputs/{name}_build.json'),receipt=rec)

def prepare():
    clock('stage2_before');f=check_freeze();res=read(R/'RESERVATIONS1165.json');rows=[]
    for i,seed in enumerate(res['pilot_seeds']):
        make_packet(seed,res['roles']['pilot'][i],'pilot'+str(i));rows.append(null_case('pilot'+str(i),res['pilot_null_seeds'][i],'pilot_null'+str(i)))
    write(R/'PILOT_INPUT_SEAL1165.json',dict(inputs=[pin(G/f'inputs/{k}{i}.json') for i in range(2) for k in ('pilot','pilot_null')],nulls=rows,generated_after_decoder_freeze=True))
    print('PILOTS_GENERATED',flush=True)

def rung_packet(kind,rung,cap):
    p=read(G/f'inputs/{kind}.json');truthkind=kind.replace('_null','');truth=read(G/f'answers/{truthkind}.json');pt=truth['source']['plaintext'];p.update(radius=2,cap=cap)
    if rung in ('K','A'):p['crib']=pt
    elif rung.startswith('OPEN_'):
        length=int(rung[6:]);p['crib']=[row[:min(length,OPEN[b])] for b,row in enumerate(pt)]
    if rung=='K':p['fixed_key']=truth['key']
    elif rung in ('A','N'):p['fixed_q']=truth['key']['q']
    return p

def call(engine,rung,kind,cap,tag=None):
    check_freeze();clock('synthetic_call_before',engine=engine,rung=rung,kind=kind,cap=cap)
    tag=tag or f'{engine}_{rung}_{kind}';got,rec=child(engine,rung_packet(kind,rung,cap),tag,cap)
    row=dict(tag=tag,engine=engine,rung=rung,kind=kind,status=got['status'],reason=got['reason'],seconds=rec['seconds'],solver_seconds=got.get('seconds'),peak_rss_bytes=max(rec['peak_rss_bytes'],rec.get('wait4_ru_maxrss_bytes') or 0),witnesses=len(got.get('keys',[])),input=rec['input'],output=rec['output'],seal=pin(G/f'outputs/{tag}_seal.json'),progress=got.get('progress',{}),receipt=rec)
    write(R/f'CALL_{tag}.json',row);return row

def pair(jobs):
    assert len(jobs)<=2
    processes=[]
    for e,r,k,cap,tag in jobs:
        stream=(G/f'tmp/controller_{tag}.log').open('w');proc=subprocess.Popen([sys.executable,__file__,'single',e,r,k,str(cap),tag],stdout=stream,stderr=subprocess.STDOUT);processes.append((proc,stream,tag))
    for proc,stream,tag in processes:
        code=proc.wait();stream.close();assert code==0,('CALL_WRAPPER_ERROR',tag,code,(G/f'tmp/controller_{tag}.log').read_text()[-1500:])
    return [read(R/f'CALL_{tag}.json') for _,_,_,_,tag in jobs]

def grade(row):
    knd=row['kind'];parent=knd.replace('_null','');got=read(ROOT/row['output']['path']);ct=read(ROOT/row['input']['path'])['ciphertext']
    if not got.get('keys'):return dict(correct=None,total=1027,selected=False,owner_pass=False,readable=False)
    from tc2_1165_readability import score
    k=got['keys'][0];assert legal(k['T'],radius=2) and physical(k['plaintext'],k['T'],k['q'])==ct
    out=dict(selected=True,total=1027,readable=bool(score(k['plaintext'])['accepted_v3']),A27_v3=score(k['plaintext']),exact_reencryption=True)
    if '_null' in knd:return dict(out,correct=None,owner_pass=False)
    truth=read(G/f'answers/{parent}.json');original=truth['key'];assert physical(truth['source']['plaintext'],original['T'],original['q'])==ct and legal(original['T'],radius=2)
    count=sum(x==y for r,a in zip(k['plaintext'],truth['source']['plaintext']) for x,y in zip(r,a));return dict(out,correct=count,exact=count==1027,owner_pass=count>=1007,equivalent_residuals_certified=True,certificate='Both legal keys re-encrypt respective complete1027character texts exactly to identical ciphertext.')

def ladder():
    clock('stage2_ladder_before');f=check_freeze();rows=[];runner=[];nulls=[]
    def enough(cap):return (dt.datetime.now(dt.timezone.utc)-START).total_seconds()+cap+20<7800
    def save():write(R/'LADDER1165.json',dict(status='IN_PROGRESS',rows=rows,runner_up=runner,nulls=nulls,Lstar=None))
    for rung in RUNGS:
        caps=[120,120] if rung=='K' else [900,600] if rung=='R' else [600,600]
        if not enough(max(caps)):rows.append(dict(rung=rung,status='UNRUN_STAGE2_TIME_LIMIT',plants=[]));save();continue
        calls=pair([('E1',rung,'pilot'+str(i),caps[i],f'E1_{rung}_pilot{i}') for i in range(2)])
        if rung=='K':
            for i,c in enumerate(calls):
                if c['status']=='CAPPED':calls[i]=pair([('E1',rung,'pilot'+str(i),600,f'E1_{rung}_pilot{i}_retry')])[0]
        grades=[grade(c) for c in calls];assert all(c['status'] not in ('UNSAT','ERROR') for c in calls),('WRONG_PLANT_VERDICT',calls)
        row=dict(rung=rung,plants=calls,grades=grades,status='WALL' if any(c['status']=='CAPPED' for c in calls) else 'CANDIDATE_POWERED' if all(g['owner_pass'] for g in grades) else 'NOT_POWERED');rows.append(row);save()
        if row['status']=='CANDIDATE_POWERED' and enough(600):
            nr=pair([('E1',rung,'pilot_null'+str(i),600,f'E1_{rung}_pilot_null{i}') for i in range(2)])
            ng=[grade(c) for c in nr];nulls.append(dict(engine='E1',rung=rung,calls=nr,grades=ng));row['status']='FULL_POWERED' if all(not g['readable'] for g in ng) else 'NULL_READABLE';save()
        clock('stage2_rung_checkpoint',rung=rung,status=row['status'],correct=[g['correct'] for g in grades])
    # The runner-up is used only where the winner capped. Both plants are retained.
    for row in rows:
        if row['status']!='WALL':continue
        rung=row['rung']
        if not enough(600):runner.append(dict(rung=rung,status='UNRUN_STAGE2_TIME_LIMIT',plants=[]));save();continue
        calls=pair([('CNF',rung,'pilot'+str(i),600,f'CNF_{rung}_pilot{i}') for i in range(2)]);grades=[grade(c) for c in calls]
        assert all(c['status'] not in ('UNSAT','ERROR') for c in calls),('WRONG_RUNNER_PLANT_VERDICT',calls)
        rr=dict(rung=rung,plants=calls,grades=grades,status='WALL' if any(c['status']=='CAPPED' for c in calls) else 'CANDIDATE_POWERED' if all(g['owner_pass'] for g in grades) else 'NOT_POWERED');runner.append(rr);save()
        if rr['status']=='CANDIDATE_POWERED' and enough(600):
            nr=pair([('CNF',rung,'pilot_null'+str(i),600,f'CNF_{rung}_pilot_null{i}') for i in range(2)]);ng=[grade(c) for c in nr];nulls.append(dict(engine='CNF',rung=rung,calls=nr,grades=ng));rr['status']='FULL_POWERED' if all(not g['readable'] for g in ng) else 'NULL_READABLE';save()
        clock('stage2_runner_checkpoint',rung=rung,status=rr['status'],horizons=[c['progress'].get('solved_prefix_horizon_per_body') for c in calls])
    # All remaining winner-null diagnostics use exactly the plant's600second budget.
    done={(r['engine'],r['rung']) for r in nulls}
    for row in rows:
        rung=row['rung']
        if ('E1',rung) in done:continue
        if not enough(600):nulls.append(dict(engine='E1',rung=rung,status='UNRUN_STAGE2_TIME_LIMIT',calls=[]));save();continue
        nr=pair([('E1',rung,'pilot_null'+str(i),600,f'E1_{rung}_pilot_null{i}') for i in range(2)]);nulls.append(dict(engine='E1',rung=rung,calls=nr,grades=[grade(c) for c in nr]));save()
    # Only naming-unknown, plaintext-unknown rungs can be L*.
    order={'OPEN_L24':24,'OPEN_L12':12,'R':0};powered=[r for r in rows+runner if r['status']=='FULL_POWERED' and r['rung'] in order];best=min(powered,key=lambda r:order[r['rung']]) if powered else None
    result=read(R/'LADDER1165.json');result.update(status='COMPLETE',rows=rows,runner_up=runner,nulls=nulls,Lstar=best['rung'] if best else None,selected_gate=best,gate_eligible=bool(best),scope='Caps are UNKNOWN. Missing correct counts denote no selected text, never zero correct characters. Null caps produce no readable output but are not rejections.')
    write(R/'LADDER1165.json',result);clock('stage2_ladder_checkpoint',Lstar=result['Lstar'])

def train():
    clock('stage2_TC4comparison_before');f=check_freeze()
    prior=read(ROOT/'results/tcdec3_1159_20261107/DEVELOPMENT1159.json');p=next(r['input'] for r in prior['rows'] if r['component']=='naming_supplied')
    source=ROOT/p['path']
    if not source.exists():source=Path('/Users/vycdev/code/NoitaEyePuzzle')/p['path']
    raw=source.read_bytes();assert hashlib.sha256(raw).hexdigest()==p['sha256'];packet=json.loads(raw);packet.update(radius=4,cap=900)
    got,rec=child('E1',packet,'TC4_TRAIN_naming',900)
    if got.get('keys'):
        k=got['keys'][0];assert legal(k['T'],radius=4) and physical(k['plaintext'],k['T'],k['q'])==packet['ciphertext']
    write(R/'TC4_COMPARISON1165.json',dict(status=got['status'],seconds=rec['seconds'],peak_rss_bytes=max(rec['peak_rss_bytes'],rec['wait4_ru_maxrss_bytes']),receipt=rec,source_pin=p,exposed_TRAIN=True,plaintext_supplied=True,naming_supplied=True,recovery_credit=0,progress=got.get('progress',{})))
    clock('stage2_TC4comparison_checkpoint',status=got['status'])

def gate():
    clock('stage3_before');lad=read(R/'LADDER1165.json')
    if not lad.get('gate_eligible'):
        write(R/'OWNER_GATE1165.json',dict(status='NOT_RUN_NO_POWERED_RUNG',plants_attempted=0,nulls_attempted=0,reason='No naming-unknown plaintext-unknown rung FULL_POWERED on both pilot plants. No owner gate credit.'));clock('stage3_checkpoint',gate='NOT_RUN');return
    best=lad['selected_gate'];engine=best['plants'][0]['engine'];rung=best['rung'];res=read(R/'RESERVATIONS1165.json')
    write(R/'GATE_FREEZE1165.json',dict(engine=engine,rung=rung,cap=600,seeds=res['gate_seeds'],nullseeds=res['gate_null_seeds'],decoder=pin(R/'DECODER_FREEZE1165.json'),owner_rule=read(R/'DECODER_FREEZE1165.json')['owner_rule']))
    subprocess.run([sys.executable,str(ROOT/'scripts/tc2_1165_checkpoint.py'),'freeze powered fresh owner gate'],check=True)
    for i,seed in enumerate(res['gate_seeds']):make_packet(seed,res['roles']['gate'][i],'gate'+str(i));null_case('gate'+str(i),res['gate_null_seeds'][i],'gate_null'+str(i))
    rows=[];nr=[]
    for k in ('gate','gate_null'):
        for lo in (0,2):
            if (dt.datetime.now(dt.timezone.utc)-START).total_seconds()+610>=9000:
                write(R/'OWNER_GATE1165.json',dict(status='INCOMPLETE_STAGE3_TIME_LIMIT',plants=rows,nulls=nr,reason='Explicit150minute stage3deadline.'));return
            got=pair([(engine,rung,k+str(i),600,f'{engine}_{rung}_{k}{i}') for i in range(lo,lo+2)]);(rows if k=='gate' else nr).extend(got)
    write(R/'GATE_OUTPUT_SEAL1165.json',dict(plants=rows,nulls=nr,all8sealed_before_grading=True));grades=[grade(c) for c in rows];ng=[grade(c) for c in nr];passes=sum(g['owner_pass'] for g in grades);good=passes>=3 and all(not g['readable'] for g in ng)
    write(R/'OWNER_GATE1165.json',dict(status='PASS' if good else 'FAIL',passes=passes,marginal=passes==3,rung=rung,engine=engine,grades=grades,null_grades=ng,plants=rows,nulls=nr));clock('stage3_checkpoint',gate='PASS' if good else 'FAIL')
if __name__=='__main__':
    mode=sys.argv[1]
    if mode=='single':call(sys.argv[2],sys.argv[3],sys.argv[4],int(sys.argv[5]),sys.argv[6])
    else:globals()[mode]()
