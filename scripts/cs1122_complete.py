"""Finish only original scheduled crib controls using unspent Stage2 time."""
from cs1122_pilot import *
def freeze():
    clock('stage2_completion_freeze_before')
    write(R/'COMPLETION_FREEZE1122.json',dict(status='FROZEN_PRE_ANSWER_SCHEDULING_SUPPLEMENT',reason='The task authorizes Stage2through6600awake seconds and requires all planned wrong-crib/null calls. The initial2000second per-rung scheduling allowance is retained as the original result. Use otherwise unspent Stage2time to finish unstarted original calls; no new crib, source, seed, model, search budget or positive recovery attempt. This supplements control coverage and cannot improve the already-capped true-crib recovery score at18characters.',old_protocol=pin(R/'PILOT_FREEZE1122.json'),absolute_cutoff_seconds=6600,per_call_seconds=10,node_cap=10000000,source_law=pin(ROOT/'scripts/cs1122_sources.py'),solver=pin(ROOT/'scripts/cs1122_native.cpp'),binary=pin(G/'cribshare'),allowed='Only original wrong/null tasks that were TIME_LIMIT and have no output. Never rerun a completed/capped call. No true-crib retries. All added outputs must be pushed before any answer opening. Original partial seals stay byte-for-byte intact.',answers_opened=False,Eye_reads=0))
    checkpoint('stage2 freeze completion of original controls within authorized Stage2 time')
def calls():
    clock('stage2_completion_before');f=read(R/'COMPLETION_FREEZE1122.json')
    for k in ['source_law','solver','binary']:assert sha(ROOT/f[k]['path'])==f[k]['sha256']
    original=output_seal('PILOT_OUTPUT_SEAL1122.json');seal=read(R/'PILOT_INPUT_SEAL1122.json');members={r['uid']:r['model'] for r in read(R/'MEMBERS1122.json')};added=[];remaining=[]
    # Cover every matched null first, then remaining original wrong guesses.
    # This fixed kind/case/index/uid order never consults an answer or outcome.
    tasks=sorted(original['skips'],key=lambda r:(r['kind']!='null',r['rung'],r['case'],r['crib_index'],r['uid']))
    for skip in tasks:
        rung=skip['rung'];kind=skip['kind'];i=skip['case'];ci=skip['crib_index'];uid=skip['uid'];assert kind in ['wrong','null'],'No positive retry is allowed'
        if (datetime.datetime.now(datetime.timezone.utc)-START).total_seconds()+12>6540:remaining.append(skip);continue
        inp=read(ROOT/seal['cases'][i]['crib_inputs'][str(rung)]['path']);entry=inp[kind][ci];ct=read(ROOT/seal['nulls' if kind=='null' else 'cases'][i]['packet']['path'])['ciphertext'];label=f'pilot_r{rung}_{kind}{i}_c{ci}_u{uid}';assert not (G/'calls'/f'{label}.json').exists()
        r=run(members[uid],ct,label,seconds=10,cap=10000000,allkeys=True,crib=entry['crib']);added.append(dict(rung=rung,kind=kind,case=i,crib_index=ci,uid=uid,menu_kind=entry.get('kind'),menu_index=entry.get('index'),result=compact(r),scheduling_supplement=True));write(G/'pilot/completion_progress.json',dict(rows=added,remaining=remaining));print('COMPLETION',len(added),rung,kind,i,ci,uid,r['status'],r['nodes'],round(r['wall_seconds'],3),flush=True)
    full=G/'seals/COMPLETION_OUTPUT_SEAL1122.json';write(full,dict(rows=original['rows']+added,skips=remaining,initial_skips=original['skips'],completion_rows=added,before_answer_evaluation=True,initial_seal=pin(R/'PILOT_OUTPUT_SEAL1122.json')))
    write(R/'COMPLETION_OUTPUT_SEAL1122.json',dict(output=pin(full),original_calls=len(original['rows']),added_calls=len(added),total_calls=len(original['rows'])+len(added),remaining_skips=len(remaining),before_answer_evaluation=True,original_true_crib_calls_unchanged=True))
    clock('stage2_completion_outputs_sealed',added=len(added),remaining=len(remaining));checkpoint('stage2 seal remaining scheduled short-crib controls before answers')
if __name__=='__main__':dict(freeze=freeze,calls=calls)[sys.argv[1]]()
