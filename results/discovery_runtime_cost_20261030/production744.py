"""Stage2-4 controller: serial caps, pre-grading seals, exact saved identities."""
import os,resource,statistics,subprocess,sys,time
from runtime744 import *
from controls744 import accept_stamp

def run(tag,stem,cap,path='direct'):
    clock(stem+'_before');w=time.monotonic();c0=resource.getrusage(resource.RUSAGE_CHILDREN)
    proc=subprocess.Popen([PYTHON,'-B',str(ROOT/'solver744.py'),str(tag),stem,str(cap-1),path],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
    timeout=False
    try:stdout,stderr=proc.communicate(timeout=cap)
    except subprocess.TimeoutExpired:
        timeout=True;proc.terminate()
        try:stdout,stderr=proc.communicate(timeout=2)
        except subprocess.TimeoutExpired:proc.kill();stdout,stderr=proc.communicate()
    c1=resource.getrusage(resource.RUSAGE_CHILDREN);wholecpu=c1.ru_utime+c1.ru_stime-c0.ru_utime-c0.ru_stime
    (ROOT/f'generated/solver/{stem}.log').write_text(stdout+stderr)
    p=ROOT/f'generated/solver/{stem}.output.json';completefile=p.exists()
    if not p.exists():
        progress=ROOT/f'generated/solver/{stem}.progress.json'
        out=json.loads(progress.read_text()) if progress.exists() else dict(classes=[],complete=False,layers={},seconds=0,cpu=0,active='interpreter_imports')
        out.update(complete=False,final_status='UNKNOWN',censored=True,whole_wall=time.monotonic()-w,whole_cpu=wholecpu)
        # Snapshot costs are lower bounds; unresolved elapsed remains explicit.
        out['unattributed_wall_bound']=[0,max(0,time.monotonic()-w-out['seconds'])]
        out['unattributed_cpu_bound']=[0,max(0,wholecpu-out['cpu'])];save(str(p.relative_to(ROOT)),out)
    else:out=json.loads(p.read_text())
    if proc.returncode and not timeout:raise RuntimeError(stderr)
    row=dict(tag=tag,stem=stem,path=path,cap=cap,complete=out['complete'],classes=len(out['classes']),wall=time.monotonic()-w,cpu=wholecpu,layers=out['layers'],timeout=timeout,output=str(p.relative_to(ROOT)),sha256=digest(p),first_class=min((v['found_seconds'] for v in out['classes']),default=None),first_class_cpu=min((v['found_cpu'] for v in out['classes']),default=None),exhaustion=out['seconds'] if out['complete'] else None,exhaustion_cpu=out['cpu'] if out['complete'] else None,active_at_cap=out.get('active') if not out['complete'] else None,unattributed_wall_bound=out.get('unattributed_wall_bound'),unattributed_cpu_bound=out.get('unattributed_cpu_bound'),peak_memory_bytes=out.get('peak_memory_bytes'))
    for v in out['classes']:accept_stamp(dict(replay_done=v['replay_done'],found_seconds=v['found_seconds'],pipeline_seconds=out['seconds']))
    # A durable input-only seal exists before any evaluator/catalogue read.
    save(f'generated/solver/{stem}.seal.json',dict(output=row['output'],sha256=row['sha256'],utc=clock(stem+'_sealed')['utc']))
    print(stem,'complete',row['complete'],'classes',row['classes'],'wall',round(row['wall'],3),flush=True)
    return row

def grade(row):
    assert digest(ROOT/row['output'])==row['sha256'];out=read(row['output']);tag=row['tag'];p=read(f'generated/solver/packet{tag}.input.json');ans=read(f'generated/evaluator/packet{tag}.answer.json');truth=canon(x for body in ans['plaintext'] for x in body);A=p['params']['a'];L=len(truth);grades=[]
    for i,r in enumerate(out['classes']):
        tx=[];at=0
        for n in p['params']['lengths']:tx.append(list(r['plaintext'][at:at+n]));at+=n
        assert physical(r['key'],tx)==p['ciphertext']
        correct=aligned_correct(truth,r['plaintext'],A)
        grades.append(dict(index=i,correct=correct,total=L,G=str(Fraction(correct,L)),useful=gate(correct,L),plant=tuple(r['plaintext'])==truth,seconds=r['found_seconds'],cpu=r['found_cpu']))
    firstuse=next((r for r in grades if r['useful']),None);plant=next((r for r in grades if r['plant']),None)
    row.update(grades=grades,first_useful=firstuse['seconds'] if firstuse else None,first_useful_cpu=firstuse['cpu'] if firstuse else None,plant_class=plant['seconds'] if plant else None,plant_class_cpu=plant['cpu'] if plant else None,after_useful_share=(row['exhaustion']-firstuse['seconds'])/row['exhaustion'] if row['complete'] and firstuse else None,after_useful_cpu_share=(row['exhaustion_cpu']-firstuse['cpu'])/row['exhaustion_cpu'] if row['complete'] and firstuse else None)
    return row

def stage2():
    before=clock('stage2_before');rows=[]
    for tag in range(463000000,463000012):
        if clock('stage2_check')['awake_seconds']-before['awake_seconds']>2000:break
        r=run(tag,f'direct_tiny_{tag}',120);r['identity']=canonical(read(r['output']))==reference(tag);assert r['identity'],('LEGAL_CLASS_EXCLUDED_OR_IDENTITY_FAILED',tag)
        rows.append(r);save('STAGE2_ROWS.json',rows)
    from run744 import run as legacy
    # Same raw pinned code under both process representations, with calibrations.
    speed=[]
    for tag in [463000000,463000006]:
        direct=next(r for r in rows if r['tag']==tag)
        candidates=[r for r in read('FACTORIAL_ROWS.json') if r['tag']==tag and r['code']=='555' and not r['instrumentation']]
        old=statistics.median(r['layers']['cnf_translation']['cpu']+r['layers']['ortools_construction']['cpu'] for r in candidates)
        new=sum(direct['layers'].get(k,{}).get('cpu',0) for k in ['cnf_translation','direct_model_construction'])
        speed.append(dict(tag=tag,legacy_encoding_cpu=old,direct_encoding_cpu=new,gain=old/new))
    accepted=len(rows)==12 and all(r['identity'] for r in rows) and statistics.median(r['gain'] for r in speed)>=2
    save('STAGE2_RESULT.json',dict(status='ACCEPTED' if accepted else 'DROPPED',path='direct' if accepted else 'pinned',speed=speed,rows=rows,post_hoc=True,checkpoint=clock('stage2_checkpoint')))

def freeze_controls():
    from worker744 import adapter
    c=adapter('555');seedrows=[]
    for tag in range(463000000,463000008):
        packet=read(f'generated/solver/packet{tag}.input.json');raw,ans=c.history().old.plant(packet['params'],tag)
        assert raw['ciphertext']==packet['ciphertext'];seedrows.append(dict(tag=tag,input_identical=True))
    save('SEED_REPLAY.json',dict(rows=seedrows,status='PASS'))
    physical_count=0
    for tag in range(463000000,463000012):
        p=read(f'generated/solver/packet{tag}.input.json');out=read(f'generated/solver/direct_tiny_{tag}.output.json')
        from solver270 import legal
        for r in out['classes']:
            text=c.history().split(r['plaintext'],p['params']['lengths']);assert legal(r['key']) and physical(r['key'],text)==p['ciphertext'];physical_count+=1
    save('PREPRODUCTION_PHYSICAL.json',dict(status='PASS',witnesses=physical_count))
    checks=read('CONTROL_CHECKLIST.json');assert read('DETECTION_CONTROL.json')['status']=='PASS';assert read('STAGE2_RESULT.json')['status']=='ACCEPTED';assert read('LEGACY_FULL_IDENTITY.json')['status']=='PASS';assert read('STAGE1_RESULT.json')['factorial_complete']
    checks['entries'] += [dict(name=n,role='VERDICT',status='DONE',receipt=r,sha256=digest(ROOT/r)) for n,r in [('detection_attribution','DETECTION_CONTROL.json'),('tiny_catalogue_identity','STAGE2_RESULT.json'),('physical_replay','PREPRODUCTION_PHYSICAL.json'),('seed_replay','SEED_REPLAY.json'),('all_relied_on_paths_full12_identity','LEGACY_FULL_IDENTITY.json'),('direct_finite_relations','DIRECT_IR_IDENTITY.json')]]
    save('PRODUCTION_PROTOCOL.json',dict(path='direct',N9_pilots=[555000000,555000001],pilot_cap=900,N9_saved_tags=[732100000,732100001,732100002,732100003,732100008,732100009,732100010,732100011],saved_cap='min(600,max(300,3*median pilot whole-pipeline wall))',N9_stage_cap=3000,N11_tags=list(range(744400000,744400008)),N11_N=11,N11_scale=4,N11_A=3,N11_m=2,N11_stage_cap=3000,N11_cap='(3000-generation-and-replay-reserve)/8, equal for all packets',grading='all outputs sealed before answers; exact global alphabet alignment; integer98% gate',frozen_discovery_labels=True,weights=0,files={p.name:digest(p) for p in ROOT.glob('*.py')},repair_rule='two no-value fixes; two logic fixes; third fails; legal exclusion immediate failure',checkpoint=clock('preproduction_freeze')))
    checks['entries'].append(dict(name='preproduction_freeze',role='VERDICT',status='DONE',receipt='PRODUCTION_PROTOCOL.json',sha256=digest(ROOT/'PRODUCTION_PROTOCOL.json')));checks['pending_verdict']=[];checks['status']='DONE';checks['checkpoint']=clock('all_controls_done_before_stage3');save('CONTROL_CHECKLIST.json',checks)

def stage3():
    start=clock('stage3_before');timing=read('STAGE_TIMING.json') if (ROOT/'STAGE_TIMING.json').exists() else {};start=timing.get('stage3_before',start);assert read('CONTROL_CHECKLIST.json')['status']=='DONE';path=read('STAGE2_RESULT.json')['path'];rows=[]
    for tag in [555000000,555000001]:
        remaining=3000-(clock('pilot_allocation')['awake_seconds']-start['awake_seconds'])
        if remaining<901:
            raise TimeoutError('Stage3 cannot grant both frozen900s pilot caps after preproduction controls')
        rows.append(run(tag,f'pilot_N9_{tag}',900,path));save('N9_UNGRADED_ROWS.json',rows)
    save('N9_PILOT_OUTPUT_SEAL.json',dict(rows=rows,checkpoint=clock('N9_pilots_all_sealed')))
    for r in rows:
        grade(r)
        if r['complete']:r['catalogue_identity']=canonical(read(r['output']))==reference(r['tag']);assert r['catalogue_identity']
    save('N9_PILOT_ROWS.json',rows)
    if not any(r['first_class'] is not None for r in rows):
        save('STAGE3.json',dict(label='DISCOVERY_CAPPED_AT_N9',rows=rows,checkpoint=clock('stage3_checkpoint')));save('STAGE4.json',dict(label='NOT_RUN',blocker='Neither N9 pilot reached a first legal class'));return
    cap=min(600,max(300,3*statistics.median(r['wall'] for r in rows)));saved=[]
    # The pinned 16 saved packets span SHARED/TAIL but have no language field.
    from setup744 import pin
    pins=read('COPY_PINS.json');base=ROOT.parents[1]/'results/root_tie_scale_audit_20261030'
    for tag in read('PRODUCTION_PROTOCOL.json')['N9_saved_tags']:
        for suffix,dest in [('input','solver'),('answer','evaluator'),('catalogue','references')]:
            src=base/f'generated/packets/{tag}.{suffix}.json';name=f'generated/{dest}/'+(f'packet{tag}.{suffix}.json' if suffix!='catalogue' else f'{tag}.json');pins.append(pin(src,name))
    save('COPY_PINS.json',pins)
    for tag in read('PRODUCTION_PROTOCOL.json')['N9_saved_tags']:
        remain=3000-(clock('stage3_case_allocation')['awake_seconds']-start['awake_seconds'])
        if remain<cap+5:saved.append(dict(tag=tag,status='NOT_RUN',blocker='Stage3 3000-second limit; full frozen per-case cap unavailable'));continue
        r=run(tag,f'saved_N9_{tag}',cap,path);saved.append(r);save('N9_SAVED_UNGRADED_ROWS.json',saved)
    save('N9_SAVED_OUTPUT_SEAL.json',dict(rows=saved,checkpoint=clock('N9_saved_all_sealed')))
    for r in saved:
        if r.get('status')=='NOT_RUN':continue
        grade(r);cat=read(f'generated/references/{r["tag"]}.json')
        ref=dict(complete=True,classes=sorted([dict(plaintext=x['plaintext'],source=str(Fraction(x['A_weight'])/Fraction(x['class_mass']))) for x in cat['rows'] if Fraction(x['A_weight'])>0],key=lambda x:x['plaintext']))
        if r['complete']:r['catalogue_identity']=canonical(read(r['output']))==ref;assert r['catalogue_identity'],('savedN9 identity',r['tag'])
    save('N9_SAVED_ROWS.json',saved);save('STAGE3.json',dict(label='REACHED_FIRST_CLASS',pilot=rows,saved=saved,saved_cap=cap,checkpoint=clock('stage3_checkpoint')))

def stage4():
    if read('STAGE3.json')['label']=='DISCOVERY_CAPPED_AT_N9':return
    begin=clock('stage4_before');save('PILOT_PLAN.json',dict(tags=list(range(744400000,744400008)),N=11,scale=4,A=3,m=2,source='738 frozen stage4 make_case',equal_cap=True,stage_cap=3000,reserve=40,checkpoint=begin))
    from worker744 import adapter
    c=adapter('738');generated=[]
    for tag in range(744400000,744400008):
        p,ct,ans=c.history().make_case(11,4,tag);save(f'generated/solver/packet{tag}.input.json',dict(tag=tag,params=p,ciphertext=ct));save(f'generated/evaluator/packet{tag}.answer.json',ans);generated.append(dict(tag=tag,input_sha256=digest(ROOT/f'generated/solver/packet{tag}.input.json')))
    cap=(3000-(clock('N11_equal_allocation')['awake_seconds']-begin['awake_seconds'])-40)/8
    save('N11_INPUT_SEAL.json',dict(rows=generated,cap=cap,checkpoint=clock('N11_inputs_sealed')));rows=[]
    for tag in range(744400000,744400008):rows.append(run(tag,f'main_N11_{tag}',cap));save('N11_UNGRADED_ROWS.json',rows)
    save('N11_OUTPUT_SEAL.json',dict(rows=rows,checkpoint=clock('N11_all_outputs_sealed_before_grading')))
    for r in rows:grade(r)
    regen=[]
    for tag in range(744400000,744400008):
        p,ct,ans=c.history().make_case(11,4,tag);assert dict(tag=tag,params=p,ciphertext=ct)==read(f'generated/solver/packet{tag}.input.json');assert ans==read(f'generated/evaluator/packet{tag}.answer.json');regen.append(dict(tag=tag,input_and_answer_identical=True))
    save('N11_SEED_REPLAY.json',dict(rows=regen,status='PASS'))
    n9=read('N9_PILOT_ROWS.json')+[r for r in read('N9_SAVED_ROWS.json') if 'grades' in r]
    save('N11_ROWS.json',rows);save('STAGE4.json',dict(label=discovery(rows,n9),rows=rows,cap=cap,checkpoint=clock('stage4_checkpoint')))
if __name__=='__main__':{'stage2':stage2,'freeze':freeze_controls,'stage3':stage3,'stage4':stage4}[sys.argv[1]]()
