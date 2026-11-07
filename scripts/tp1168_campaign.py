"""Frozen TC2 synthetic ladder, exact returned-key replay and sealed grades."""
from tp1168_source import *
from tp1168_runner import child
RUNGS=['A','N','C24','C12','M24','R']
UNUSED_HISTORICAL_CODE_LIST=['tp1168_e1.cpp','tp1168_cnf.py','tp1168_common.py','tp1168_models.py','tp1168_source.py','tp1168_runner.py','tp1168_worker.py','tp1168_limit.py','tp1168_campaign.py','tp1168_readability.py','tp1168_fallback.py','n1x995_source.py','n1x995_nulls.py','kc1152_models.py','lfn981_null_kernel.cpp','lfn981_null_detect.cpp']

def freeze():
    clock('stage1_freeze_before')
    assert read(R/'CONTROLS_TCPATH_1168.json')['status']=='PASS'
    assert read(R/'SUPPLIED_KEY_FINAL1168.json')['status']=='PASS'
    if (R/'PROFILE_FIX1168.json').exists():assert read(R/'CONTROLS_TCPATH_profiled_1168.json')['status']=='PASS'
    f=dict(status='FROZEN_BEFORE_FRESH_PLANTS',utc=dt.datetime.now(dt.timezone.utc).isoformat(),model='Exact TC2 COUNT1152; fixed83cycle, reader3a, identity T0; canonical0/2arbitrary-position ascending-maximum insertion swaps; emission before update; reset; exact no-double; free83label naming.',source='Pinned shared-opening natural-prose source with declared copied-window seams, same framing as1165.',key_prior='Independent uniform legal even radius2 endpoints; independent uniform naming.',owner_rule='At least1007/1027 correct; every residual certified by both legal keys re-encrypting their texts to identical ciphertext. Gate>=3/4 and matched nulls unreadable;3/4marginal. If plaintext uniqueness proved, exact required.',rungs=dict(A='Full plaintext and naming supplied; actions unknown.',N='Naming only.',C24='Shared-opening crib min(24,opening) per body, naming hidden.',C12='Shared-opening crib min(12,opening) per body, naming hidden.',M24='Only shared-opening cells up to24 where all nine ciphertext bodies agree, naming hidden; all other crib cells blank.',R='Nothing supplied.'),rung_order=RUNGS,selection='First exact legal key; no language objective; same solver every rung; seal paired plant outputs before grading.',caps=dict(control=120,control_retry=600,ladder=600,R_plant0=900),workers=2,child_memory_GiB=6,implementation=[pin(ROOT/'scripts'/p) for p in ('tp1168_common.py','tp1168_models.py','tp1168_source.py','tp1168_native.cpp','tp1168_worker.py','tp1168_runner.py','tp1168_limit.py','tp1168_campaign.py','tp1168_jobs.py','tp1168_readability.py','tp1168_fallback.py','n1x995_source.py','n1x995_nulls.py','kc1152_models.py')],binary=pin(G/'native'),fallback_E1_binary=pin(ROOT/'generated/tc2_1165/e1'),fallback_E1_build=pin(ROOT/'results/tc2dec_1165_20261107/BUILD_E1_1165.json'),null_binary=pin(G/'null995.dylib'),reservations=pin(R/'RESERVATIONS1168.json'),fallback_sampling=dict(root='First walled hidden rung, both fresh plants; no Eye input.',preEye_samples=16,postEye_samples=64,seed_base=1168200000,seed_rule='base+1000*batch+plantindex',cap_seconds=600,numerical_stop_awake_seconds=12000,selection='Additional fixed Knuth batches use remaining time afterstage4; stop with10minutes forcloseout; no Eye-triggered tuning.'),count_source=pin(ROOT/'results/tc2dec_1165_20261107/COUNTS1165.json'),blinding='Procedural output seals and separate answer files; no OS-enforced blindness claimed.',null_law='Unchanged strict904/759 copy-preserving parent nulls; histograms, opening tree, no-double, detected isomorphs/borders and source-copy pairs preserved.',schedule='Both plants at every runnable rung, even after first cap. Nulls of candidate-powered rungs first. Best1165 E1 first on the first hidden wall, then matched nulls at that wall and R before remaining nulls and legacy walls; all unrun calls explicit. Ladder stops at130minutes; leftover synthetic time goes to first hidden wall Knuth sampling; no unsupported forecast request.')
    write(R/'DECODER_FREEZE1168.json',f);clock('stage1_checkpoint')

def check_freeze():
    f=read(R/'DECODER_FREEZE1168.json')
    for p in f['implementation']:assert pin(ROOT/p['path'])==p,('FROZEN_CODE_CHANGED',p['path'])
    assert pin(G/'native')==f['binary'];return f

def null_case(kind,seed,name):
    inp=read(G/f'inputs/{kind}.json');meta=read(G/f'inputs/{kind}_meta.json')
    got,rec=child('NULL',dict(parent=inp['ciphertext'],seed=seed,pairs=meta['pairs'],cap=30),name+'_build',30)
    assert got['status']=='PASS',('STRICT_NULL_GENERATION',got)
    write(G/f'inputs/{name}.json',dict(ciphertext=got['ciphertext']));return dict(input=pin(G/f'inputs/{name}.json'),certificate=pin(G/f'outputs/{name}_build.json'),receipt=rec)

def prepare():
    clock('stage2_before');f=check_freeze();res=read(R/'RESERVATIONS1168.json');rows=[]
    for i,seed in enumerate(res['pilot_seeds']):
        make_packet(seed,res['roles']['pilot'][i],'pilot'+str(i));rows.append(null_case('pilot'+str(i),res['pilot_null_seeds'][i],'pilot_null'+str(i)))
    write(R/'PILOT_INPUT_SEAL1168.json',dict(inputs=[pin(G/f'inputs/{k}{i}.json') for i in range(2) for k in ('pilot','pilot_null')],nulls=rows,generated_after_decoder_freeze=True))
    print('PILOTS_GENERATED',flush=True)

def rung_packet(kind,rung,cap):
    p=read(G/f'inputs/{kind}.json');truthkind=kind.replace('_null','');truth=read(G/f'answers/{truthkind}.json');pt=truth['source']['plaintext'];p.update(radius=2,cap=cap)
    if rung=='A':p['crib']=pt
    elif rung in ('C24','C12'):
        length=int(rung[1:]);p['crib']=[row[:min(length,OPEN[b])] for b,row in enumerate(pt)]
    elif rung=='M24':
        parent=p['ciphertext'];same=[t for t in range(24) if len({row[t] for row in parent})==1]
        p['crib']=[[row[t] if t in same else None for t in range(min(24,OPEN[b]))] for b,row in enumerate(pt)]
    if rung in ('A','N'):p['fixed_q']=truth['key']['q']
    return p

def call(engine,rung,kind,cap,tag=None):
    frozen=check_freeze()
    if engine=='E1':
        assert pin(ROOT/frozen['fallback_E1_binary']['path'])==frozen['fallback_E1_binary']
        library=read(ROOT/frozen['fallback_E1_build']['path'])['z3_library'];assert hashlib.sha256(Path(library['path']).read_bytes()).hexdigest()==library['sha256'],'FROZEN_E1_LIBRARY_CHANGED'
    clock('synthetic_call_before',engine=engine,rung=rung,kind=kind,cap=cap)
    tag=tag or f'{engine}_{rung}_{kind}';got,rec=child(engine,rung_packet(kind,rung,cap),tag,cap)
    for key in got.get('keys',[]):assert legal(key['T'],radius=2) and physical(key['plaintext'],key['T'],key['q'])==rung_packet(kind,rung,cap)['ciphertext']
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
    from tp1168_readability import score
    k=got['keys'][0];assert legal(k['T'],radius=2) and physical(k['plaintext'],k['T'],k['q'])==ct
    out=dict(selected=True,total=1027,readable=bool(score(k['plaintext'])['accepted_v3']),A27_v3=score(k['plaintext']),exact_reencryption=True)
    if '_null' in knd:return dict(out,correct=None,owner_pass=False)
    truth=read(G/f'answers/{parent}.json');original=truth['key'];assert physical(truth['source']['plaintext'],original['T'],original['q'])==ct and legal(original['T'],radius=2)
    count=sum(x==y for r,a in zip(k['plaintext'],truth['source']['plaintext']) for x,y in zip(r,a));return dict(out,correct=count,exact=count==1027,owner_pass=count>=1007,equivalent_residuals_certified=True,certificate='Both legal keys re-encrypt respective complete1027character texts exactly to identical ciphertext.')

def ladder():
    clock('stage2_ladder_before');check_freeze();rows=[];runner=[];nulls=[]
    def enough(cap):return (dt.datetime.now(dt.timezone.utc)-START).total_seconds()+cap+20<7800
    def save():write(R/'LADDER1168.json',dict(status='IN_PROGRESS',rows=rows,runner_up=runner,nulls=nulls,Lstar=None))
    def null_pair(engine,rung):
        if any(r['engine']==engine and r['rung']==rung for r in nulls):return
        if not enough(600):nulls.append(dict(engine=engine,rung=rung,status='UNRUN_STAGE2_TIME_LIMIT',calls=[]));save();return
        calls=pair([(engine,rung,'pilot_null'+str(i),600,f'{engine}_{rung}_pilot_null{i}') for i in range(2)]);nulls.append(dict(engine=engine,rung=rung,calls=calls,grades=[grade(c) for c in calls]));save()
    def evaluate(engine,rung):
        caps=[900,600] if rung=='R' and engine=='TCPATH' else [600,600]
        if not enough(max(caps)):return dict(rung=rung,engine=engine,status='UNRUN_STAGE2_TIME_LIMIT',plants=[])
        calls=pair([(engine,rung,'pilot'+str(i),caps[i],f'{engine}_{rung}_pilot{i}') for i in range(2)]);grades=[grade(c) for c in calls];assert all(c['status'] not in ('UNSAT','ERROR') for c in calls),('WRONG_PLANT_VERDICT',calls)
        row=dict(rung=rung,engine=engine,plants=calls,grades=grades,status='WALL' if any(c['status']=='CAPPED' for c in calls) else 'CANDIDATE_POWERED' if all(g['owner_pass'] for g in grades) else 'NOT_POWERED')
        if row['status']=='CANDIDATE_POWERED':
            null_pair(engine,rung);nr=next(r for r in nulls if r['engine']==engine and r['rung']==rung)
            row['status']='FULL_POWERED' if len(nr['calls'])==2 and all(not g['readable'] for g in nr['grades']) else 'NULL_READABLE_OR_UNRUN'
        clock('stage2_rung_checkpoint',engine=engine,rung=rung,status=row['status'],correct=[g['correct'] for g in grades]);return row
    for rung in RUNGS:rows.append(evaluate('TCPATH',rung));save()
    # One legacy comparison at the first hidden wall; matched controls take
    # precedence over repeating all historical generic-solver walls.
    first=next((r['rung'] for r in rows if r['rung'] in ('C24','C12','M24','R') and r['status']=='WALL'),None)
    if first:runner.append(evaluate('E1',first));save()
    for rung in list(dict.fromkeys(([first] if first else [])+['R','A','N','C12','M24','C24'])):null_pair('TCPATH',rung)
    for row in rows:
        if row['status']!='WALL' or row['rung']==first:continue
        runner.append(evaluate('E1',row['rung']));save()
    order={'C24':24,'C12':12,'M24':2,'R':0};powered=[r for r in rows+runner if r['status']=='FULL_POWERED' and r['rung'] in order];best=min(powered,key=lambda r:order[r['rung']]) if powered else None
    result=dict(status='COMPLETE',rows=rows,runner_up=runner,nulls=nulls,Lstar=best['rung'] if best else None,selected_gate=best,gate_eligible=bool(best),scope='Caps UNKNOWN; NA correct counts mean no selected text. Every unrun plant/null explicitly counted. Same600s null budget whenever attempted; candidate-powered controls precede diagnostics.')
    write(R/'LADDER1168.json',result);clock('stage2_ladder_checkpoint',Lstar=result['Lstar'])

def train():
    clock('stage2_TC4comparison_before');lad=read(R/'LADDER1168.json')
    if not lad.get('Lstar'):
        write(R/'TC4_COMPARISON1168.json',dict(status='UNRUN_NO_POWERED_NAMING_HIDDEN_RUNG',recovery_credit=0));return
    prior=read(ROOT/'results/tcdec3_1159_20261107/DEVELOPMENT1159.json');pinrow=next(r['input'] for r in prior['rows'] if r['component']=='naming_supplied');source=ROOT/pinrow['path']
    if not source.exists():source=Path('/Users/vycdev/code/NoitaEyePuzzle')/pinrow['path']
    raw=source.read_bytes();assert hashlib.sha256(raw).hexdigest()==pinrow['sha256'];packet=json.loads(raw);ct=packet['ciphertext'];full=packet['crib'];rung=lad['Lstar'];p=dict(ciphertext=ct,radius=2,cap=900)
    if rung in ('C24','C12'):p['crib']=[row[:min(int(rung[1:]),OPEN[b])] for b,row in enumerate(full)]
    elif rung=='M24':
        same=[t for t in range(24) if len({row[t] for row in ct})==1];p['crib']=[[row[t] if t in same else None for t in range(min(24,OPEN[b]))] for b,row in enumerate(full)]
    got,rec=child('TCPATH',p,'TC4_TRAIN_selected_rung',900)
    for key in got.get('keys',[]):assert legal(key['T'],radius=2) and physical(key['plaintext'],key['T'],key['q'])==ct
    write(R/'TC4_COMPARISON1168.json',dict(status=got['status'],seconds=rec['seconds'],peak_rss_bytes=max(rec['peak_rss_bytes'],rec.get('wait4_ru_maxrss_bytes') or 0),source_pin=pinrow,exposed_TRAIN=True,rung=rung,recovery_credit=0,scope='TC2 radius2 solver at selected rung on exposed TC4-generated comparison packet; not a TC4-family recovery claim.',progress=got.get('progress',{})))
    clock('stage2_TC4comparison_checkpoint',status=got['status'])

def gate():
    clock('stage3_before');lad=read(R/'LADDER1168.json')
    if not lad.get('gate_eligible'):
        write(R/'OWNER_GATE1168.json',dict(status='NOT_RUN_NO_POWERED_RUNG',plants_attempted=0,nulls_attempted=0,reason='No naming-unknown plaintext-unknown rung FULL_POWERED on both pilot plants. No owner gate credit.'));clock('stage3_checkpoint',gate='NOT_RUN');return
    best=lad['selected_gate'];engine=best['plants'][0]['engine'];rung=best['rung'];res=read(R/'RESERVATIONS1168.json')
    write(R/'GATE_FREEZE1168.json',dict(engine=engine,rung=rung,cap=600,seeds=res['gate_seeds'],nullseeds=res['gate_null_seeds'],decoder=pin(R/'DECODER_FREEZE1168.json'),owner_rule=read(R/'DECODER_FREEZE1168.json')['owner_rule']))
    subprocess.run([sys.executable,str(ROOT/'scripts/tp1168_checkpoint.py'),'freeze powered fresh owner gate'],check=True)
    for i,seed in enumerate(res['gate_seeds']):make_packet(seed,res['roles']['gate'][i],'gate'+str(i));null_case('gate'+str(i),res['gate_null_seeds'][i],'gate_null'+str(i))
    rows=[];nr=[]
    for k in ('gate','gate_null'):
        for lo in (0,2):
            if (dt.datetime.now(dt.timezone.utc)-START).total_seconds()+610>=9300:
                write(R/'OWNER_GATE1168.json',dict(status='INCOMPLETE_STAGE3_TIME_LIMIT',plants=rows,nulls=nr,reason='Explicit150minute stage3deadline.'));return
            got=pair([(engine,rung,k+str(i),600,f'{engine}_{rung}_{k}{i}') for i in range(lo,lo+2)]);(rows if k=='gate' else nr).extend(got)
    write(R/'GATE_OUTPUT_SEAL1168.json',dict(plants=rows,nulls=nr,all8sealed_before_grading=True));grades=[grade(c) for c in rows];ng=[grade(c) for c in nr];passes=sum(g['owner_pass'] for g in grades);good=passes>=3 and all(not g['readable'] for g in ng)
    write(R/'OWNER_GATE1168.json',dict(status='PASS' if good else 'FAIL',passes=passes,marginal=passes==3,gate_kind='CIPHERTEXT_ONLY' if rung=='R' else 'WEAKER_OPENING_CRIB',rung=rung,engine=engine,grades=grades,null_grades=ng,plants=rows,nulls=nr));clock('stage3_checkpoint',gate='PASS' if good else 'FAIL')
if __name__=='__main__':
    mode=sys.argv[1]
    if mode=='single':call(sys.argv[2],sys.argv[3],sys.argv[4],int(sys.argv[5]),sys.argv[6])
    else:globals()[mode]()
