from study747 import *
from analysis747 import score,coherent
clock('full_counter_replay_before');old={(r['trial'],r['id']):r for r in stream(G/'screen/rows.jsonl')};checked=0
dest=G/'counter_replay_empty';dest.mkdir(exist_ok=False)
with (dest/'rows.jsonl').open('w') as f:
 for p in stream(G/'screen/packets.jsonl'):
  r=score(p);assert objsha(r)==objsha(old[p['trial'],p['id']]);checked+=1;f.write(json.dumps(r,separators=(',',':'))+'\n')
assert checked==len(old);coherent(list(old.values()),load(G/'screen/expected.json'))
save('FULL_COUNTER_REPLAY.json',dict(status='PASS',packets=checked,all_score_objects_identical=True,all_new_pair_bound_and_share_checks_pass=True,original_rows=pin(G/'screen/rows.jsonl'),replayed_rows=pin(dest/'rows.jsonl'),scope='Validation/finalizer fixture and power extensions after screen seal change no measured value. Source, codecs, score primitives and frozen choice unchanged.'))
clock('full_counter_replay_checkpoint')
