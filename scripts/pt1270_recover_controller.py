"""Conservative bounded closeout after an owned-child shutdown failure.

The frozen fitting code is unchanged. A completed CAPPED/no-key terminal
file is never promoted to success after abnormal exit. An interrupted sibling
gets only its unspent inclusive budget, restarting the identical input; both
attempts remain explicit. No extra fit time or positive gate credit is granted.
"""
from pt1270_campaign import *

def main():
    clock('controller_repair',True);verify_freeze()
    events=[json.loads(v) for v in (R/'CHILDREN.jsonl').read_text().splitlines()]
    launched={r['tag']:r for r in events if r['event']=='launch'}
    reaps={r['tag']:r for r in events if r['event']=='reap'}
    aborted=next(r for r in events if r['event']=='emergency_reap' and r['tag']=='ladder_75_FI_none')
    tag='ladder_75_FI_none';initial_seconds=(dt.datetime.fromisoformat(aborted['utc'])-dt.datetime.fromisoformat(launched[tag]['utc'])).total_seconds()
    remaining=max(0,600-initial_seconds);assert 0<remaining<150
    original=read(G/'inputs'/(tag+'.json'))
    assert not (G/'outputs'/(tag+'.json')).exists()
    true=read(G/'outputs/ladder_75_FI_true.json')
    assert true['status']=='CAPPED' and not true['keys']
    dump('CONTROLLER_FAULT',dict(utc=utc(),frozen_code_unchanged=True,true_case=dict(status='CAPPED',returncode=reaps['ladder_75_FI_true']['returncode'],terminal=pin(G/'outputs/ladder_75_FI_true.json'),log=pin(G/'outputs/ladder_75_FI_true.log')),untied_initial_seconds=initial_seconds,untied_remaining_budget=remaining,policy='Preserve all original artifacts. Spend only remaining case budget by identical-input restart; no positive frozen credit from either abnormal attempt.',reason='Pinned exact Timer.cancel does not join an already firing interrupt thread before solver deletion; daemon stderr shutdown race. Original batch asserted on nonzero exit and killed its waiting sibling.'))
    out,continuation=launch(tag+'_remaining',original,cap=remaining)
    # This implementation failure cannot create positive recovery credit.
    # Retain any observed key in the continuation artifact, never conceal it.
    for k in out.get('keys',[]):model.verify(original,k)
    combined=dict(status='CAPPED',reason='OWN_CONTROLLER_ABORT_THEN_IDENTICAL_INPUT_RESTART_WITH_REMAINING_BUDGET',keys=[],seconds=initial_seconds+continuation['seconds'],complete=False,initial_seconds=initial_seconds,continuation=continuation,uncredited_observed_continuation_keys=len(out.get('keys',[])))
    write(G/'outputs'/(tag+'.json'),combined)
    calls=[]
    for name in ('ladder_75_EN_true','ladder_75_EN_none','ladder_75_shuffle','ladder_75_FI_true','ladder_75_FI_none'):
        op=G/'outputs'/(name+'.json');value=read(op);sec=combined['seconds'] if name==tag else reaps[name]['seconds']
        calls.append(dict(tag=name,status=value['status'],certificates=0,seconds=sec,input=pin(G/'inputs'/(name+'.json')),output=pin(op),log=pin(G/'outputs'/(name+'.log')),process_fault=name.startswith('ladder_75_FI'),returncode=reaps.get(name,{}).get('returncode')))
    seal('ladder_75',calls)
    # Seal continuation before opening any rung evaluator answers as well.
    dump('SEAL_CONTROLLER_REPAIR',dict(utc=utc(),before_answer_grading=True,calls=[continuation],files=[pin(p) for p in sorted((G/'outputs').glob(tag+'_remaining.*')) if p.is_file()]))
    grades=[]
    for lang in ('EN','FI'):
        for kind in ('true','none'):grades.append(grade('ladder_75_'+lang+'_'+kind,'ladder_75_'+lang))
    grades.append(grade('ladder_75_shuffle','ladder_75_EN',True))
    tied=sum(r['graded_certificates']>0 for r in grades if r['tag'].endswith('_true'))
    untied=sum(r['graded_certificates']>0 for r in grades if r['tag'].endswith('_none'))
    assert tied==0 and untied==0
    row=dict(fraction=.75,known_counts=[math.floor(.75*n) for n in L],tied=tied,untied=untied,null_legal=0,passed=False,grades=grades,calls=calls,controller_fault=pin(R/'CONTROLLER_FAULT.json'),untied_remaining_attempt=continuation,baseline_limitation='FI no-tie total budget split475.39s plus remaining restart; not an uninterrupted comparison. No positive recovery credit.')
    dump('LADDER',dict(utc=utc(),rows=[row],lowest_passing=None))
    checkpoint('STAGE3_75',dict(tied=tied,untied=untied,null_legal=0,passed=False,technical_fault=pin(R/'CONTROLLER_FAULT.json')))
    dump('CONTROLLER_REPAIR',dict(utc=utc(),initial_seconds=initial_seconds,remaining_seconds=remaining,continuation=continuation,total_seconds=combined['seconds'],uncredited_observed_continuation_keys=len(out.get('keys',[])),frozen_code_unchanged=True,ladder_closed=True))
    print('Ladder closed: tied0/2, untied0/2, shuffle UNSAT. Controller fault retained; no positive gate credit.',flush=True)
if __name__=='__main__':main()
