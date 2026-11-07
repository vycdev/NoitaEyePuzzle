"""Frozen TC4 puzzle crib ladder; serial children and sealed selections."""
from tc1159_source import *
from tc1159_runner import child
ENGINE='tc1159_native'
RUNGS=[dict(id='R0a',length='full',cap=600,fixed_naming=True),dict(id='R0',length='full',cap=900),dict(id='OPEN_L24',length=24,cap=900,opening=True),dict(id='OPEN_L12',length=12,cap=900,opening=True),dict(id='R1_L12',length=12,cap=900)]
CODE=['tc1159_e1.cpp','tc1159_build.py','tc1159_common.py','tc1159_models.py','tc1159_source.py','tc1159_runner.py','tc1159_campaign.py','n1x995_source.py','n1x995_nulls.py','kc1152_models.py','lfn981_null_kernel.cpp','lfn981_null_detect.cpp']

def freeze():
    clock('stage1_decoder_freeze_before')
    assert read(R/'CONTROLS_E1_1159.json')['status']=='PASS'
    assert read(R/'BLOCK3_CONTROLS1159.json')['status']=='PASS'
    assert read(R/'DEVELOPMENT1159.json')['status']=='COMPLETE'
    assert read(R/'DEVELOPMENT1159.json')['rows'][0]['status']=='SAT'
    f=dict(status='FROZEN_BEFORE_GENERATION',utc=dt.datetime.now(dt.timezone.utc).isoformat(),model='TC4_FIXED83CYCLE_READER3a_T0ID_FREE83NAMING',mechanics='A27=abcdefghijklmnopqrstuvwxyz followed by space; S(p)=p+1mod83; reader[a]=3a; T0=id; each other action any even permutation of transposition radius<=4; canonical unique insertion swaps with0/2/4 active pairs; exact Ta^-1(3a-1) outside reader bank; emit before update; per-body reset; all1027cells.',solver='E1 finite-site QF_BV, one7bit state per site/clock with sparse local swap equalities; no arrays, source windows or language score.',key_prior='Independent uniform legal even endpoints through insertion-polynomial coefficient sampling with exact no-double rejection; uniform83label naming.',source='Pinned pure n1x995 source: natural corpus windows, known shared-opening trie and copied-window segments with joins disclosed; exact9lengths and18copy pairs. Not unrestricted uninterrupted prose.',implementation=[pin(ROOT/'scripts'/p) for p in CODE],native_build=pin(R/'BUILD_E1_1159.json'),native_binary=pin(G/'e1_1159'),controls=pin(R/'CONTROLS_E1_1159.json'),block3_controls=pin(R/'BLOCK3_CONTROLS1159.json'),null_build=pin(R/'NULL_BUILD1159.json'),null_binary=pin(G/'null995.dylib'),development=pin(R/'DEVELOPMENT1159.json'),reservations=pin(R/'RESERVATIONS1159.json'),rungs=RUNGS,pilot_seeds=[1159100000,1159100001],pilot_null_seeds=[1159150000,1159150001],gate_seeds=list(range(1159400000,1159400004)),gate_null_seeds=list(range(1159450000,1159450004)),structured_arm=dict(naming='BLOCK3',rung=dict(id='BLOCK3_R0',length='full',cap=900,naming_model='BLOCK3'),condition='Both OPEN rungs wall or neither is powered within stage2 budget. Matched sources/actions reuse1159100000-1; only naming changes, uniformly within fixed numeric triples, seed+20000. No gate transfer to free naming.'),memory=dict(child_budget_MiB=6144,z3_managed_allocation_limit_MiB=5000,solver_max_memory_MiB=5000,rss_guard_MiB=5632,rss_poll_seconds=.5,threads=1,macos_rlimit_as_supported=False,macos_rlimit_data_supported=False,rss='Exact per-child blocking wait4 peak; memory limits are managed Z3 allocation and solver limits; parent watchdog also monitors only its own child RSS.'),selection='First complete legal SAT key; independent physical re-encryption before output; seal all outputs in each rung before grading.',owner_rule='At least1007/1027 correct; any residual certified by legal selected and planted keys re-encrypting respective complete texts exactly to same ciphertext. Unique-plaintext models require exact. Fresh gate>=3of4 plus no readable matched-null outputs;3of4is marginal.',rung_rule='FULL_POWERED requires both plants owner-pass and both nulls UNSAT or CAPPED without any witness. A first-plant CAP makes only that rung WALL, skips its second plant/nulls, then proceeds to next rung. SAT below threshold is NOT_POWERED. R1L12 runs only if OPENL12walls. L* is shortest powered OPEN rung only.',caps='Solver budget includes model build; parent5s grace only for final output/reaping. Stage2 ends140min after start. All numerical workers serial.',blinding='Procedural single-executor sealing, not OS isolation or independent human blinding. Solver child receives only ciphertext, permitted crib, optional naming information and public domains. Answers are separate and never supplied as actions.')
    write(R/'DECODER_FREEZE1159.json',f);clock('stage1_decoder_freeze_checkpoint')

def check_freeze():
    f=read(R/'DECODER_FREEZE1159.json')
    for p in f['implementation']:assert pin(ROOT/p['path'])==p,('FROZEN_CODE_CHANGED',p['path'])
    assert pin(G/'e1_1159')==f['native_binary'] and pin(R/'BUILD_E1_1159.json')==f['native_build']
    assert pin(G/'null995.dylib')==f['null_binary']
    return f

def null_case(parent_kind,seed,name):
    meta=read(G/f'inputs/{parent_kind}_meta.json');ip=G/f'inputs/{name}_request.json';op=G/f'outputs/{name}_build.json'
    write(ip,dict(parent=read(G/f'inputs/{parent_kind}.json')['ciphertext'],seed=seed,pairs=meta['pairs']))
    r,rec=child('tc1159_source.py',['null',ip,op],30,op,name+'_build')
    assert r['status']=='PASS',('STRICT_NULL_GENERATION',r['status'])
    write(G/f'inputs/{name}.json',dict(ciphertext=r['ciphertext']));return pin(op)

def call(kind,rung,truth_kind=None):
    check_freeze();clock('stage2_or3_call_before',kind=kind,rung=rung['id'])
    base=read(G/f'inputs/{kind}.json');truth=read(G/f'answers/{truth_kind or kind}.json');pt=truth['source']['plaintext']
    length=rung['length']
    base['crib']=pt if length=='full' else [row[:min(length,OPEN[b]) if rung.get('opening') else length] for b,row in enumerate(pt)]
    if rung.get('fixed_naming'):base['fixed_q']=truth['key']['q']
    if rung.get('naming_model'):base['naming_model']=rung['naming_model']
    base['cap']=rung['cap'];name=rung['id']+'_'+kind;ip=G/f'inputs/{name}.json';op=G/f'outputs/{name}.json';assert not ip.exists();write(ip,base)
    r,receipt=child(ENGINE,[ip,op],rung['cap']+5,op,name)
    seal=G/f'outputs/{name}_seal.json';write(seal,dict(output=pin(op),utc=dt.datetime.now(dt.timezone.utc).isoformat(),before_grading=True))
    row=dict(name=name,status=r['status'],reason=r['reason'],seconds=r['seconds'],nodes=r.get('nodes'),progress=r.get('progress',{}),witnesses=len(r['keys']),input=pin(ip),output=pin(op),seal=pin(seal),receipt=receipt)
    print('LADDER_CALL',name,r['status'],r['seconds'],receipt['peak_rss_bytes']/2**20,flush=True)
    return row

def grade(rec,kind):
    r=read(ROOT/rec['output']['path']);truth=read(G/f'answers/{kind}.json');ct=read(G/f'inputs/{kind}.json')['ciphertext']
    if not r['keys']:return dict(correct=None,total=1027,owner_pass=False,selected=False)
    k=r['keys'][0];assert legal(k['T']) and sorted(k['q'])==list(range(83))
    assert physical(k['plaintext'],k['T'],k['q'])==ct==encode(k['plaintext'],pulls(k['T']),k['q'])
    original=truth['key'];assert legal(original['T']) and physical(truth['source']['plaintext'],original['T'],original['q'])==ct
    count=sum(x==y for row,answer in zip(k['plaintext'],truth['source']['plaintext']) for x,y in zip(row,answer))
    return dict(correct=count,total=1027,exact=count==1027,owner_pass=count>=1007,equivalent=True,selected=True,certificate='Both legal complete keys physically re-encrypt respective complete1027character texts exactly to the same packet.',reencryption_cells=2054)

def trial(rung,prefix='pilot',stage_deadline=140*60):
    rows=[];nulls=[]
    for i in range(2):
        remaining=stage_deadline-(dt.datetime.now(dt.timezone.utc)-START).total_seconds()
        if remaining<rung['cap']+15:
            return dict(status='NOT_RUN_STAGE_TIME_LIMIT' if not rows else 'INCOMPLETE_STAGE_TIME_LIMIT',rung=rung,plants=rows,nulls=nulls,grades=[],blocker='Explicit stage2 deadline; no remaining full frozen call budget.')
        row=call(prefix+str(i),rung);rows.append(row)
        if row['status'] in ('UNSAT','ERROR'):raise RuntimeError(('WRONG_POSITIVE_VERDICT',row))
        if i==0 and row['status']=='CAPPED':
            return dict(status='WALL',rung=rung,plants=rows,grades=[dict(correct=None,total=1027,owner_pass=False,selected=False)],nulls=[],second_plant='NOT_RUN_FIRST_PLANT_WALL',null_status='NOT_RUN_RUNG_ALREADY_WALLED')
    for i in range(2):
        remaining=stage_deadline-(dt.datetime.now(dt.timezone.utc)-START).total_seconds()
        if remaining<rung['cap']+15:return dict(status='INCOMPLETE_STAGE_TIME_LIMIT',rung=rung,plants=rows,nulls=nulls,grades=[],blocker='Explicit stage2 deadline before matched-null call.')
        nulls.append(call(prefix+'_null'+str(i),rung,truth_kind=prefix+str(i)))
    write(G/f'outputs/{rung["id"]}_{prefix}_all_sealed.json',dict(plants=rows,nulls=nulls,before_grading=True))
    grades=[grade(row,prefix+str(i)) for i,row in enumerate(rows)]
    good=all(g['owner_pass'] for g in grades) and all(r['status'] in ('UNSAT','CAPPED') and r['witnesses']==0 for r in nulls)
    return dict(status='FULL_POWERED' if good else 'NOT_POWERED',rung=rung,plants=rows,grades=grades,nulls=nulls)

def ladder():
    clock('stage2_before');memory('stage2');f=check_freeze();res=read(R/'RESERVATIONS1159.json')
    for i,seed in enumerate(f['pilot_seeds']):
        make_packet(seed,res['roles']['pilot'][i],'pilot'+str(i));null_case('pilot'+str(i),f['pilot_null_seeds'][i],'pilot_null'+str(i))
        make_packet(seed,res['roles']['pilot'][i],'structured'+str(i),'BLOCK3');null_case('structured'+str(i),f['pilot_null_seeds'][i],'structured_null'+str(i))
    rows=[];open12_wall=False
    for rung in f['rungs']:
        if rung['id']=='R1_L12' and not open12_wall:row=dict(status='NOT_RUN_OPEN_L12_NOT_WALL',rung=rung)
        else:row=trial(rung)
        if rung['id']=='OPEN_L12':open12_wall=row['status']=='WALL'
        rows.append(row);write(R/'LADDER1159.json',dict(status='IN_PROGRESS',rows=rows))
        clock('stage2_rung_checkpoint',rung=rung['id'],status=row['status'])
    powered=[r for r in rows if r['status']=='FULL_POWERED' and r['rung'].get('opening')]
    structured=None
    if not powered:structured=trial(f['structured_arm']['rung'],'structured')
    eligible=min(powered,key=lambda r:r['rung']['length']) if powered else None
    report=dict(status='COMPLETE',rows=rows,structured=structured,Lstar=eligible['rung']['length'] if eligible else None,gate_eligible=eligible is not None,selected_gate=eligible,interpretation='Every capped search is UNKNOWN. R0/fulltext components earn no unknown-plaintext recovery credit. Structured arm cannot transfer power to free naming.')
    write(R/'LADDER1159.json',report)
    write(R/'RESERVATIONS1159_USAGE.json',dict(used_ids=res['roles']['pilot'],reserved_ids=res['reserved_ids'],train_reused_from1154=True,gate_generated=False))
    clock('stage2_checkpoint',Lstar=report['Lstar'],gate_eligible=report['gate_eligible'])

def gate():
    clock('stage3_before');memory('stage3');f=check_freeze();lad=read(R/'LADDER1159.json')
    if not lad['gate_eligible']:
        write(R/'OWNER_GATE1159.json',dict(status='NOT_RUN',plants_attempted=0,nulls_attempted=0,reason='No powered OPEN rung; L* unknown.',request_draft='NOT_READY: capped or memory-bound calls provide no supported completion forecast within10x their caps. No long job submitted.'));clock('stage3_checkpoint',status='NO_GATE');return
    rung=lad['selected_gate']['rung'];res=read(R/'RESERVATIONS1159.json');rows=[];nulls=[]
    write(R/'GATE_FREEZE1159.json',dict(rung=rung,decoder=pin(R/'DECODER_FREEZE1159.json'),seeds=f['gate_seeds'],null_seeds=f['gate_null_seeds'],success=f['owner_rule']))
    for i,seed in enumerate(f['gate_seeds']):
        if (dt.datetime.now(dt.timezone.utc)-START).total_seconds()+2*(rung['cap']+15)>170*60:
            write(R/'OWNER_GATE1159.json',dict(status='INCOMPLETE_STAGE3_TIME_LIMIT',rows=rows,nulls=nulls,plants_attempted=len(rows),reason='No remaining full frozen plant/null call pair budget before explicit170minute stage3 deadline; no gate pass inferred.'))
            clock('stage3_checkpoint',status='INCOMPLETE_STAGE3_TIME_LIMIT');return
        make_packet(seed,res['roles']['gate'][i],'gate'+str(i));null_case('gate'+str(i),f['gate_null_seeds'][i],'gate_null'+str(i))
        rows.append(call('gate'+str(i),rung));nulls.append(call('gate_null'+str(i),rung,truth_kind='gate'+str(i)))
    write(R/'GATE_OUTPUT_SEAL1159.json',dict(plants=rows,nulls=nulls,all8sealed_before_grading=True))
    grades=[grade(r,'gate'+str(i)) for i,r in enumerate(rows)];passes=sum(g['owner_pass'] for g in grades)
    good=passes>=3 and all(r['status'] in ('UNSAT','CAPPED') and r['witnesses']==0 for r in nulls)
    write(R/'OWNER_GATE1159.json',dict(status='PASS' if good else 'FAIL',passes=passes,grades=grades,rows=rows,nulls=nulls,marginal=passes==3,rung=rung))
    clock('stage3_checkpoint',status='PASS' if good else 'FAIL',passes=passes)

if __name__=='__main__':globals()[sys.argv[1]]()
