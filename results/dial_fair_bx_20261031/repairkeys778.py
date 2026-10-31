from base778 import *
def seal_repair():
 clock('no_value_fix2_before');s=state();s['no_value_repairs']+=1;assert s['no_value_repairs']<=4
 event=dict(ordinal=s['no_value_repairs'],kind='no_value',issue='Watchdog Python heartbeat ITIMER_REAL survived exec into Node; SIGALRM terminated both main key constructors at10CPU seconds.',child_exits=[read(G/f'keys_part{k}_keys.watch.json')for k in range(2)],startup_stall=False,main_cipher_values_existed=False,change='Disable Python ITIMER_REAL immediately before Node exec. Node already writes its own CPU heartbeat.',file='keyexec778.py',before=read(D/'SCIENCE_FREEZE.json')['code']['keyexec778.py'],after=sha(D/'keyexec778.py'),redraw=False,proof_pending='Preserve partial keys and compare every completed key after deterministic regeneration; validate eight balanced trial objects.')
 s.setdefault('postcohort_no_value',[]).append(event);seal(s);save('NO_VALUE_FIX2.json',event);return dict(repair=s['no_value_repairs'])
def resume(slot):
 from cohort778 import main
 folder=G/'main'/f'part{slot}'/'keys';out=folder/'keys.jsonl';partial=folder/'keys.partial_alarm.jsonl';assert out.exists()and not partial.exists();out.rename(partial)
 result=main(slot);fresh={r['trial']:r for r in rows(out)};n=0;truncated=0
 with partial.open()as f:
  for line in f:
   try:r=json.loads(line)
   except ValueError:truncated+=1;continue
   assert canon(r)==canon(fresh[r['trial']]);n+=1
 save(f'NO_VALUE_FIX2_PART{slot}.json',dict(complete_partial_keys_replayed=n,truncated_tail_records=truncated,partial_bytes=partial.stat().st_size,partial_sha256=sha(partial),all_completed_values_identical=True,main_result=result));return result
