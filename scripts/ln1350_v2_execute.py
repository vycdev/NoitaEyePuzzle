"""Execute only corrected branches; audit/reuse unchanged full-budget calls."""
from ln1350_lns_v2 import *

def freeze_execution():
    clock('v2_execution_freeze_before');f=read(R/'FREEZE_V2.json');old=read(R/'STAGE2.json');previous={r['tag']:r for r in old['rows']};rerun=[];reuse=[];controls=[]
    for cfg in f['cases']:
        tag=cfg['tag'][:-3];r=previous[tag];assert pin(ROOT/r['output']['path'])==r['output'];out=read(ROOT/r['output']['path']);p=read(ROOT/cfg['packet']);actual=out['config'];assert actual==dict(cfg,tag=tag)
        # The removed break is guarded by a physical certificate. An uncertified
        # full-budget result proves it never executed; all candidate/acceptance
        # rules and random draws are unchanged on this observed branch.
        eligible=out['seconds']>=898 and not certificate(p,out['key'],out['plaintext'])
        if eligible:reuse.append(dict(original=r,new_tag=cfg['tag'],reason='Full900s budget completed; physical-certificate stopping branch never executed',config=cfg))
        else:rerun.append(cfg)
    for r in old['rows']:
        if r['arm']=='control':assert pin(ROOT/r['output']['path'])==r['output'];controls.append(r)
    assert len(controls)==6 and len(reuse)+len(rerun)==7
    dump('V2_EXECUTION_FREEZE',dict(frozen_utc=utc(),corrected_protocol=pin(R/'FREEZE_V2.json'),original_comparison=pin(R/'STAGE2.json'),source=pin(Path(__file__)),rerun=rerun,reuse=reuse,controls=controls,selection_basis='Only whether the corrected early-stop branch actually executed; never character accuracy, LM rank or success preference',algorithm_changed=False,seeds_and_block_rules_changed=False,workers=2,cap_seconds=900,maximum_new_worker_hours=len(rerun)*900/3600,all_reused_output_pins_sealed_before_new_calls=True))
    subprocess.run(['git','add','--','scripts/ln1350_v2_execute.py','scripts/ln1350_check_v2.py'],check=True);checkpoint('freeze reuse of unaffected full-budget trajectories')

def execute():
    clock('v2_execution_before');f=read(R/'FREEZE_V2.json');e=read(R/'V2_EXECUTION_FREEZE.json')
    for receipt in f['unchanged_pins']+[f['source'],e['source'],e['corrected_protocol'],e['original_comparison']]:assert pin(ROOT/receipt['path'])==receipt
    pending=e['rerun'][:];active=[];records=[]
    for item in e['reuse']:
        r=dict(item['original'],tag=item['new_tag'],reused_full_budget=True,source_tag=item['original']['tag']);assert pin(ROOT/r['output']['path'])==r['output'];records.append(r)
    try:
        while pending or active:
            while pending and len(active)<2:
                cfg=pending.pop(0);clock('v2_repeat_'+cfg['tag'],True);assert 14400-clock('v2_repeat_budget')>cfg['cap']+300
                cp=G/'inputs'/(cfg['tag']+'_JOB.json');write(cp,cfg);fd=(G/'tmp'/(cfg['tag']+'_controller.log')).open('w');beg=time.monotonic();c=subprocess.Popen([PY,'-B',str(ROOT/'scripts/ln1350_lns_v2.py'),'full_child',str(cp)],stdout=fd,stderr=subprocess.STDOUT);active.append((c,cfg,fd,beg));event('V2_WORKERS',dict(event='launch',tag=cfg['tag'],pid=c.pid))
            for item in active[:]:
                c,cfg,fd,beg=item
                if c.poll() is None:assert time.monotonic()-beg<cfg['cap']+15;continue
                c.wait();fd.close();active.remove(item);event('V2_WORKERS',dict(event='reap',tag=cfg['tag'],pid=c.pid,returncode=c.returncode,seconds=time.monotonic()-beg));assert c.returncode==0,(cfg['tag'],(G/'tmp'/(cfg['tag']+'_controller.log')).read_text()[-4000:])
                op=G/'outputs'/(cfg['tag']+'_FINAL.json');event('V2_SEALS',dict(tag=cfg['tag'],output=pin(op)));out=read(op);p=read(ROOT/cfg['packet']);pr=projection(p,out['key']);assert pr['text']==out['plaintext'] and abs(pr['objective']-out['objective'])<1e-7
                r=dict(tag=cfg['tag'],arm='lns',seconds=out['seconds'],readability=readability(p,out),iterations=len(out['trace']),output=pin(op),reused_full_budget=False)
                if not cfg['tag'].startswith('null'):
                    ap=next(r['answer']['path'] for r in read(R/'REPLAY.json')['rows'] if r['state']['path']==cfg['state']);r.update(grade(p,read(ROOT/ap),out))
                records.append(r);write(R/(cfg['tag']+'_FINAL.json'),r);print(json.dumps(r),flush=True)
            if active:time.sleep(1)
    finally:
        for c,cfg,fd,beg in active:c.wait(timeout=cfg['cap']+20);fd.close()
    controls=e['controls'];en=[r for r in records if not r['tag'].startswith('null')];null=next(r for r in records if r['tag'].startswith('null'));l=sum(r['certified'] for r in en);c=sum(r['certified'] for r in controls);go=l>=2 and c<l and not null['readability']['readable']
    dump('STAGE2_V2',dict(status='GO' if go else 'STOP',lns_certified=l,control_certified=c,lns_recovery_threshold=sum(r['certified'] and r['correct']>=1007 for r in en),control_recovery_threshold=sum(r['certified'] and r['correct']>=1007 for r in controls),runs_per_arm=6,null=null,rows=records+controls,protocol_version=2,rerun_count=len(e['rerun']),unaffected_reuse_count=len(e['reuse']),reuse_proof=pin(R/'V2_EXECUTION_FREEZE.json'),original_preserved=pin(R/'STAGE2.json'),awake_seconds=clock('v2_execution_after')));checkpoint('corrected full-budget result '+('GO' if go else 'STOP'))

if __name__=='__main__':globals()[sys.argv[1]]()
