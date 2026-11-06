"""Finish the one prescribed1134ten-times retry interrupted by Stage1's clock."""
from cn1139_runner import *
from cn1139_controls import check_keys

def main():
 clock('stage5_interrupted_replay_before');old=read(R/'REPLAY1139.json');interrupted=[r for r in old['reruns'] if r['new_status']=='TIME_LIMIT'];assert len(interrupted)==1;rid=interrupted[0]['id'];ref=read(G/'replay/references.json')[rid];assert ref['id']==rid and ref['old_status']=='CAPPED';f=read(R/'FREEZE1139.json')
 for k in ['consumer','runner','binary']:
  p=f[k];assert sha(ROOT/p['path'])==p['sha256']
 match=re.fullmatch(r'true_(\d+)_(.+)_0',ref['old_label']);assert match;case=int(match[1]);seal=read(ROOT/'results/cribname_1134_20261106/PILOT_INPUT_SEAL1134.json');ap=seal['cases'][case]['answer'];assert sha(ROOT/ap['path'])==ap['sha256'];a=read(ROOT/ap['path']);assert a['model']['actions']==ref['model']['actions'] and a['ciphertext']==ref['ciphertext'];key=inverse(a['naming']);pt=literal_decrypt(ref['model'],ref['ciphertext'],key);assert pt==a['plaintext'] and encrypt(ref['model'],pt,a['naming'])==ref['ciphertext'];assert all(all(c<0 or c==v for c,v in zip(cr,row)) for cr,row in zip(ref['job']['crib'],pt))
 write(R/'INTERRUPTED_REPLAY_FREEZE1139.json',dict(before_call=True,id=rid,original_stage1=pin(R/'REPLAY1139.json'),original_interrupted_attempt=interrupted[0],seconds=ref['job']['seconds']*10,nodes=ref['job']['cap']*10,absolute_stop_awake_seconds=11700,consumer=f['consumer'],runner=f['runner'],binary=f['binary'],positive_SAT_witness_verified_before_call=True,qualification='Theoriginalconfigured10xcallwasinterruptedbyStage1deadlineandreturnednonativeresult. Completeoneuninterruptedprescribed10xcallnow;preservetheabortedattemptanddisclosethetotalwork. No completed10xcallisrepeated,nopowerorgatecredit,andnoactualinputaccessorrun.'))
 checkpoint('stage5 complete prescribed interrupted10x replay with unchanged synthetic settings')
 j=dict(ref['job'],label=f'interrupted_x{rid}',seconds=ref['job']['seconds']*10,cap=ref['job']['cap']*10);assert j.get('naming') is None;rows,rec=run_blocks([(ref['model'],ref['ciphertext'],[j])],f'interrupted_replay1134_{rid}',deadline=time.perf_counter()+max(.01,11700-clock('stage5_interrupted_replay_schedule')),allow_partial=True);r=rows[0] if rows else None
 if r:
  check_keys(ref['model'],ref['ciphertext'],r,ref['job']['crib']);assert r['status']!='EMPTY','FAILED_CONTROL_KNOWN_TRUE_EMPTY'
  if r['status']=='COMPLETE':assert any(all(k['inverse_naming'][g]==key[g] for g in set(sum(ref['ciphertext'],[]))) for k in r['keys']),'FAILED_CONTROL_TRUE_KEY_LOST'
 write(R/'INTERRUPTED_REPLAY_COMPLETION1139.json',dict(id=rid,status=r['status'] if r else 'TIME_LIMIT',reason=r.get('reason') if r else 'GLOBAL_TIME_LIMIT',nodes=r['nodes'] if r else None,seconds=r['seconds'] if r else None,keys=len(r['keys']) if r else None,receipt=rec,aborted_original_attempt_preserved=True,original_aborted_wall_seconds=interrupted[0]['receipt']['wall_seconds'],new_power_or_gate_credit=0,Eye_rereads=0))
 closing=read(R/'REPLAY_CAP_COMPLETION1139.json');full=[x for x in old['reruns'] if x['new_status']!='TIME_LIMIT']+closing['runs']+[dict(id=rid,new_status=r['status'] if r else 'TIME_LIMIT')];assert len({x['id'] for x in full})==24
 write(R/'REPLAY_FINAL1139.json',dict(status='ALL24_FULL_CONFIGURED_10X_CALLS' if r else 'GLOBAL_TIME_LIMIT',completed_original_matches=old['completed_matches'],completed_original_calls=old['historical_completed'],historical_caps=24,distinct_cap_cases=24,full_configured_10x_attempts=len(full),by_status=dict(collections.Counter(x['new_status'] for x in full)),extra_stage1_aborted_attempts=1,completed_disagreements=0,new_gate_credit=0,original_receipts_preserved=True,qualification='OriginalStage1stoppedat70minutes;closingtimefinishedunruncontrolsandtheoneaborted10xcall. Completedkeysetscompareonlyagainstcompletedhistoricalcalls. CappedcallsremainUNKNOWN. No actualresultsorsettingschanged.'))
 clock('stage5_interrupted_replay_complete',status=r['status'] if r else 'TIME_LIMIT');checkpoint('stage5 all24 historical cap cases receive full prescribed10x calls')
if __name__=='__main__':
 try:main()
 except AssertionError as e:
  write(R/'FAILED_CONTROL1139.json',dict(status='FAILED_CONTROL',stage='interrupted_replay_completion',reason=str(e)));raise
