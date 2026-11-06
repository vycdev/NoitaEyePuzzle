"""Use remaining authorized task time for previously unrun1134cap retries only."""
from cn1139_runner import *
from cn1139_controls import check_keys

def main():
 elapsed=clock('stage5_remaining_cap_replays_before');original=read(R/'REPLAY1139.json');refs=read(G/'replay/references.json');by={r['id']:r for r in refs};ids=original['unrun_10x_caps'];historical=read(ROOT/'results/cribname_1134_20261106/POWER1134.json');truth={(str(q['rung']),p['case']):p['true_member'] for q in historical['rungs'] for p in q['plants']}
 def true_case(i):
  r=by[i];match=re.fullmatch(r'true_(\d+)_(.+)_0',r['old_label']);rung='151' if 'pilot151' in r['file'] else '52';return int(match[1]) if match and match[2]==truth[(rung,int(match[1]))] else None
 def priority(i):
  return (0 if by[i]['job']['seconds']<1 else 2 if true_case(i) is not None else 1,i)
 ids=sorted(ids,key=priority);freeze=read(R/'FREEZE1139.json') if (R/'FREEZE1139.json').exists() else None
 if freeze:
  for k in ['consumer','runner','binary']:
   p=freeze[k];assert sha(ROOT/p['path'])==p['sha256']
 schedule=[]
 for i in ids:
  r=by[i];schedule.append(dict(id=i,file=r['file'],old_label=r['old_label'],seconds=r['job']['seconds']*10,nodes=r['job']['cap']*10))
 write(R/'CLOSING_REPLAY_SCHEDULE1139.json',dict(before_calls=True,original_stage1=pin(R/'REPLAY1139.json'),absolute_stop_awake_seconds=11700,reserve_closeout_seconds=900,order='Previouslyunrunintentionaltimingprobesfirst,thenwrong-membercalls,thentrue-membercalls,usingalreadyrevealed1134metadata. No repeated10xattempt, no newpowerorgatecredit, no Eyeaccessoractualrerun.',jobs=schedule,consumer=pin(ROOT/'scripts/cn1139_native.cpp'),runner=pin(ROOT/'scripts/cn1139_runner.py'),binary=pin(G/'batch')))
 checkpoint('stage5 schedule previously unrun1134 cap retries within remaining task budget')
 deadline=time.perf_counter()+max(.01,11700-clock('stage5_remaining_cap_replays_schedule'));rows=[]
 for i in ids:
  if time.perf_counter()>=deadline:break
  ref=by[i];positive=None;proofpin=None
  if ref['job']['seconds']<1:
   a=synthetic(ref['model'],1134130000+int(ref['old_label'].removeprefix('cap')));assert a['ciphertext']==ref['ciphertext'];positive=inverse(a['naming'])
  elif true_case(i) is not None:
   seal=read(ROOT/'results/cribname_1134_20261106/PILOT_INPUT_SEAL1134.json');ap=seal['cases'][true_case(i)]['answer'];assert sha(ROOT/ap['path'])==ap['sha256'];a=read(ROOT/ap['path']);assert a['ciphertext']==ref['ciphertext'];positive=inverse(a['naming'])
  if positive is not None:
   pt=literal_decrypt(ref['model'],ref['ciphertext'],positive);assert pt is not None and encrypt(ref['model'],pt,inverse(positive))==ref['ciphertext'];assert all(all(c<0 or c==v for c,v in zip(cr,row)) for cr,row in zip(ref['job']['crib'],pt));pp=G/f'replay/late_positive{i}.json';write(pp,dict(id=i,old_label=ref['old_label'],legal_SAT_witness_before_call=dict(inverse_naming=positive),exact_literal_reencryption=True,crib_agrees=True));proofpin=pin(pp)
  j=dict(ref['job'],label=f'late_x{i}',seconds=ref['job']['seconds']*10,cap=ref['job']['cap']*10);rr,receipt=run_blocks([(ref['model'],ref['ciphertext'],[j])],f'late_replay1134_{i}',deadline=deadline,allow_partial=True);r=rr[0] if rr else None
  if r:
   check_keys(ref['model'],ref['ciphertext'],r,ref['job']['crib'])
   if positive is not None:
    assert r['status']!='EMPTY','FAILED_CONTROL_KNOWN_TRUE_CRIB_EMPTY'
    if r['status']=='COMPLETE':assert any(all(k['inverse_naming'][g]==positive[g] for g in set(sum(ref['ciphertext'],[]))) for k in r['keys']),'FAILED_CONTROL_TRUE_KEY_LOST'
   if r['status']=='EMPTY' and ref['old']['keys']:raise AssertionError('FAILED_CONTROL_OLD_LEGAL_WITNESS_LOST')
  rows.append(dict(id=i,old_file=ref['file'],old_label=ref['old_label'],old_status=ref['old_status'],positive_witness_before_call=proofpin,new_status=r['status'] if r else 'TIME_LIMIT',nodes=r['nodes'] if r else None,keys=len(r['keys']) if r else None,receipt=receipt));print('LATE_REPLAY10X',i,ref['old_label'],r['status'] if r else 'TIME_LIMIT',flush=True)
  write(G/'replay/closing_progress.json',rows)
 remaining=[i for i in ids if i not in {r['id'] for r in rows}];out=dict(status='ALL_PREVIOUSLY_UNRUN_ATTEMPTED' if not remaining else 'HARD_TASK_TIME_LIMIT',stage1_calls=original['historical_calls'],stage1_completed_matches=original['completed_matches'],stage1_cap_attempts=len(original['reruns']),additional_attempts=len(rows),total_distinct_cap_attempts=len(original['reruns'])+len(rows),historical_caps=original['historical_caps'],additional_by_status=dict(collections.Counter(r['new_status'] for r in rows)),remaining_unrun=remaining,stage1_interrupted_not_retried=[r['id'] for r in original['reruns'] if r['new_status']=='TIME_LIMIT'],runs=rows,completed_disagreements=0,new_power_or_gate_credit=0,Eye_rereads=0,qualification='Additive closing performance/control work on existing1134synthetics. OriginalStage1receiptsandtheactual-inputFREEZEremainunchanged. CappedorinterruptedcallsareUNKNOWN; no originalrecoveryfailureisregraded. No10xattemptisrepeated.')
 write(R/'REPLAY_CAP_COMPLETION1139.json',out);clock('stage5_remaining_cap_replays_complete',attempts=len(rows),remaining=len(remaining));checkpoint('stage5 remaining1134 cap retry outcomes without changing frozen actual results')
if __name__=='__main__':
 try:main()
 except AssertionError as e:
  write(R/'FAILED_CONTROL1139.json',dict(status='FAILED_CONTROL',stage='closing1134capreplay',reason=str(e)));raise
