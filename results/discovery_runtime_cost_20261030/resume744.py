"""Resume after loop restart, preserving completed rows and all final deadlines."""
from runtime744 import *
import controls744,ircheck744,production744,run744

def main():
    begin=clock('stage2_resumed_before');timing=dict(stage1_status='INCOMPLETE_AT_ORIGINAL_CONTROLLER_CUTOFF',stage1_blocker='Loop tool-session restart and inherited conservative per-run stage reserve. Mandatory missing cells are delayed preproduction controls; no production starts before full controls.',stage2_before=begin)
    save('STAGE_TIMING.json',timing)
    controls744.controls();ircheck744.main();production744.stage2()
    run744.resume_factorial()
    rows=read('FACTORIAL_ROWS.json');plan=read('STAGE1_PLAN.json')['factorial']
    for tag in range(463000000,463000012):
        for cell in plan['order']:
            code,state=cell.split('_')
            if any(r['tag']==tag and r['code']==code and r['instrumentation']==(state=='on') and r.get('identity') for r in rows):continue
            now=clock('remaining_identity_allocation')
            if now['awake_seconds']-begin['awake_seconds']>=1900 and 'stage3_before' not in timing:
                timing['stage2_checkpoint']=now;timing['stage3_before']=clock('stage3_preproduction_controls_before');save('STAGE_TIMING.json',timing)
            if 'stage3_before' in timing and now['awake_seconds']-timing['stage3_before']['awake_seconds']>1050:
                raise TimeoutError('Stage3 preproduction control budget exhausted; no production authorized')
            r=run744.run(code,state=='on',tag,f'identity_{tag}_{cell}',200);r['identity_only']=True;rows.append(r);save('FACTORIAL_ROWS.json',rows);print(r['stem'],r.get('cpu'),r['identity'],flush=True)
    assert all(r['identity'] for r in rows)
    save('LEGACY_FULL_IDENTITY.json',dict(status='PASS',cells={cell:sorted({r['tag'] for r in rows if r['code']==cell.split('_')[0] and r['instrumentation']==(cell.split('_')[1]=='on') and r['identity']}) for cell in plan['order']},checkpoint=clock('all_legacy_full12_identity_done')))
    run744.summarize_factorial();production744.freeze_controls()
    if 'stage3_before' not in timing:timing['stage2_checkpoint']=clock('stage2_controls_checkpoint');timing['stage3_before']=clock('stage3_preproduction_controls_before')
    save('STAGE_TIMING.json',timing);production744.stage3();production744.stage4()
    import scale744
    scale744.main();print('RESEARCH_FINISHED',flush=True)
if __name__=='__main__':main()
