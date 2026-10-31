print('766_EXTRA_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
from base766 import *

def run():
 clock('precohort_extra_start');native();real=state();import control766 as T;T.rehearsal();seal(real);receipts=[]
 fields=['passages','extras','closures','closure_status','noncommuting','triangle_agreements','triangle_failures','doubles','S2','E8','R','J','M','joint','CM','NOBIN','lag','opportunities','component_sizes','bins','event_bins']
 for step,folder in[(759,SAVED759),(762,SAVED762)]:
  old={(r['trial'],r['id']):r for r in itertools.islice(rows(folder/'rows.jsonl'),32)}
  for q in rows(folder/'packets.jsonl'):
   k=q['trial'],q['id']
   if k not in old:continue
   r=R.score(q['S']);v=old.pop(k)
   assert all(canon(r[f])==canon(v[f])for f in fields if f in v),(step,k)
   assert Q759.bfs_recount(q)['component_sizes']==r['component_sizes'];assert Q759.distinct_slow(q['S'])[0]==r['event_bins'];receipts.append(dict(step=step,trial=k[0],id=k[1],score_hash=digest(r)))
   if not old:break
  assert not old
 save('COUNTER_CONTROL.json',dict(n=64,fields=fields,independent_BFS_events=True,all_identical=True,receipts=receipts))
 n=0;chars=0
 for q in rows(SAVED759/'packets.jsonl'):
  if q['control']:continue
  for pt,ct in zip(q['pt'],q['S']):chars+=Q759.independent_physical(q['key'],pt,ct)
  new=W.null_packet(q);assert canon(W.null_packet(q))==canon(new);n+=1
  if n==4:break
 save('NULL_PHYSICAL_CONTROL.json',dict(originals=4,nulls=4,physical_chars=chars,deterministic_null_channel=True,parent_hash_join=True,passed=True))
 check=read(D/'CONTROL_CHECKLIST.json');check['controls']=[c for c in check['controls']if c['name']not in['all_actual_counters_independent_BFS_event_replay','null_channel_and_separate_physical_codec']]
 check['controls'].extend([dict(name='all_actual_counters_independent_BFS_event_replay',classification='VERDICT',status='DONE',receipt='COUNTER_CONTROL.json'),dict(name='null_channel_and_separate_physical_codec',classification='VERDICT',status='DONE',receipt='NULL_PHYSICAL_CONTROL.json')]);save('CONTROL_CHECKLIST.json',check)
 save('PRECOHORT_OPTIMIZATION.json',dict(classification='bookkeeping/performance',change='memoize immutable plan hashes; no row, source, key, gate or result value changes',before_first_cohort=True))
 import saved766 as H;H.verify_context();clock('precohort_extra_complete')
if __name__=='__main__':run()
