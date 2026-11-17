"""Correct the1350 loop: always anneal after refilling; use the full budget.
The first frozen protocol/results remain immutable. No row/name rule, seed,
family, LM, refill cap or native annealer changes. Controls are reused unchanged.
"""
from ln1350_lns import *

def full_child(config_path):
    beg=time.monotonic();cfg=read(config_path);p=read(ROOT/cfg['packet']);current=read(ROOT/cfg['state']);initial=projection(p,current['key'])
    current.update(plaintext=initial['text'],objective=initial['objective'],reader_hits=initial['reader_hits'],crib_hits=initial['crib_hits'],lm=lm_score(initial['text'],p['language']))
    best=current;bestcert=None;rng=random.Random(cfg['seed']);iteration=0;trace=[]
    try:
        import ctypes
        ctypes.CDLL(None).pthread_set_qos_class_self_np(9,0)
    except (AttributeError,OSError):pass
    def remain():return cfg['cap']-(time.monotonic()-beg)
    def retain(out):
        nonlocal best,bestcert
        if out['objective']>best['objective']:best=out
        if certificate(p,out['key'],out['plaintext']) and (bestcert is None or out['lm']>bestcert['lm']):bestcert=out
    retain(current)
    while remain()>2:
        B,N=block(p,current,rng,iteration);tag=cfg['tag']+f'_i{iteration:02d}';sp=G/'inputs'/(tag+'_state.json');write(sp,current)
        rcfg=dict(tag=tag,packet=cfg['packet'],state=str(sp.relative_to(ROOT)),B=B,N=N,cap=min(20.,max(2.,remain()-61.)),seed=cfg['seed']+iteration)
        op=G/'outputs'/(tag+'.json');timed_native([str(G/'refill'),str(serialize(rcfg)),str(op),'keys'],tag,rcfg['cap'])
        data=read(op) if op.exists() else {};obj=data.get('certified_best') or data.get('best');accepted=False
        if obj:
            proposal=asout(obj)
            if proposal['objective']>current['objective']:current=proposal;accepted=True
        retain(current)
        rec=dict(iteration=iteration,B=B,N=N,status=data.get('status'),prefix_completions=data.get('prefix_completions',0),certified_completions=data.get('certified_completions',0),accepted=accepted,objective=current['objective'],seconds=time.monotonic()-beg)
        trace.append(rec);event('V2_TRACE',dict(tag=cfg['tag'],**rec))
        # Required continuation happens even when a refill already certified.
        if remain()>2:
            current=anneal(p,current,tag+'_anneal',min(60.,remain()-1),cfg['seed']+10000+iteration);retain(current)
        iteration+=1
    chosen=bestcert if bestcert is not None else best
    result=dict(chosen,seconds=time.monotonic()-beg,trace=trace,readability=readability(p,chosen),config=cfg,protocol_version=2)
    assert result['seconds']<=cfg['cap']+.25;write(G/'outputs'/(cfg['tag']+'_FINAL.json'),result)

def freeze_v2():
    clock('v2_freeze_before');old=read(R/'FREEZE.json')
    for receipt in old['sources']+[old['binary'],old['refill_binary']]:assert pin(ROOT/receipt['path'])==receipt
    cases=[dict(c,tag=c['tag']+'_v2') for c in old['cases'] if c['arm']=='lns']
    dump('FREEZE_V2',dict(frozen_utc=utc(),corrects=pin(R/'FREEZE.json'),reason='v1 stopped at a physical certificate before the requested60s continuation; a selected986/1027 readable certificate is below the recovery threshold. Preserve v1; remove only early stopping and retain best physical certificate through the whole budget.',cases=cases,control_specs=[c for c in old['cases'] if c['arm']=='control'],workers=2,numerical_threads=1,cap_seconds=900,refill_cap_seconds=20,anneal_seconds=60,stop_on_physical_certificate=False,source=pin(ROOT/'scripts/ln1350_lns_v2.py'),unchanged_pins=old['sources']+[old['binary'],old['refill_binary']],unchanged='Same initial keys, inputs, RNG seeds, row/name block rules, k schedule, objective, LM, exact refill and native annealer; no rowpool or new truth-dependent choice',selection='Retain highest-LM physical certificate if any; otherwise best unchanged1298 objective. No answer access in workers.',controls='Reuse the unchanged900s continuation outputs with the same saved starts and new seeds; seal their receipts before v2 solving',success=old['success'],readability=old['readability'],maximum_additional_worker_hours=7*900/3600,development_only=True,no_fresh_validation_claim=True))
    subprocess.run(['git','add','--','scripts/ln1350_lns_v2.py'],check=True);checkpoint('freeze correction requiring full LNS budget')

def run_v2():
    clock('v2_search_before');f=read(R/'FREEZE_V2.json')
    for receipt in f['unchanged_pins']+[f['source']]:assert pin(ROOT/receipt['path'])==receipt
    # The original frozen comparison must finish and seal every control first.
    original=read(R/'STAGE2.json');controls=[r for r in original['rows'] if r['arm']=='control'];assert len(controls)==6
    for r in controls:assert pin(ROOT/r['output']['path'])==r['output']
    dump('V2_CONTROL_SEALS',dict(sealed_utc=utc(),rows=controls,unchanged_from_v1=True))
    pending=f['cases'][:];active=[];records=[]
    try:
        while pending or active:
            while pending and len(active)<2:
                cfg=pending.pop(0);clock('v2_worker_'+cfg['tag'],True);assert 14400-clock('v2_worker_budget')>cfg['cap']+300
                cp=G/'inputs'/(cfg['tag']+'_JOB.json');write(cp,cfg);fd=(G/'tmp'/(cfg['tag']+'_controller.log')).open('w');beg=time.monotonic();c=subprocess.Popen([PY,'-B',__file__,'full_child',str(cp)],stdout=fd,stderr=subprocess.STDOUT);active.append((c,cfg,fd,beg));event('V2_WORKERS',dict(event='launch',tag=cfg['tag'],pid=c.pid))
            for item in active[:]:
                c,cfg,fd,beg=item
                if c.poll() is None:assert time.monotonic()-beg<cfg['cap']+15;continue
                c.wait();fd.close();active.remove(item);event('V2_WORKERS',dict(event='reap',tag=cfg['tag'],pid=c.pid,returncode=c.returncode,seconds=time.monotonic()-beg));assert c.returncode==0,(cfg['tag'],(G/'tmp'/(cfg['tag']+'_controller.log')).read_text()[-4000:])
                op=G/'outputs'/(cfg['tag']+'_FINAL.json');event('V2_SEALS',dict(tag=cfg['tag'],output=pin(op)));out=read(op);p=read(ROOT/cfg['packet']);pr=projection(p,out['key']);assert pr['text']==out['plaintext'] and abs(pr['objective']-out['objective'])<1e-7
                row=dict(tag=cfg['tag'],arm='lns',seconds=out['seconds'],readability=readability(p,out),iterations=len(out['trace']),output=pin(op))
                if not cfg['tag'].startswith('null'):
                    answer=next(r['answer']['path'] for r in read(R/'REPLAY.json')['rows'] if r['state']['path']==cfg['state']);row.update(grade(p,read(ROOT/answer),out))
                write(R/(cfg['tag']+'_FINAL.json'),row);records.append(row);print(json.dumps(row),flush=True)
            if active:time.sleep(1)
    finally:
        for c,cfg,fd,beg in active:c.wait(timeout=cfg['cap']+20);fd.close()
    en=[r for r in records if not r['tag'].startswith('null')];null=next(r for r in records if r['tag'].startswith('null'));l=sum(r['certified'] for r in en);c=sum(r['certified'] for r in controls);go=l>=2 and c<l and not null['readability']['readable']
    dump('STAGE2_V2',dict(status='GO' if go else 'STOP',lns_certified=l,control_certified=c,lns_recovery_threshold=sum(r['certified'] and r['correct']>=1007 for r in en),control_recovery_threshold=sum(r['certified'] and r['correct']>=1007 for r in controls),runs_per_arm=6,null=null,rows=records+controls,protocol_version=2,original_preserved=pin(R/'STAGE2.json'),awake_seconds=clock('v2_search_after')));checkpoint('corrected full-budget comparison '+('GO' if go else 'STOP'))

if __name__=='__main__':
    if sys.argv[1]=='full_child':full_child(sys.argv[2])
    else:globals()[sys.argv[1]]()
