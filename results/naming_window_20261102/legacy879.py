from laws879 import *
from decoder879 import decode
checkpoint('legacy_saved_replay_before');tic=time.monotonic();counts=collections.Counter();trials=set()
for path in sorted((ROOT/'results/reader_split_20261102/generated/pilot').glob('part*/packets.jsonl')):
 for p in lines(path):
  c=p['id'].split('_')[0]
  if p['control']or c not in ['111','111D1','111D2']:continue
  d={'111':3,'111D1':1,'111D2':2}[c];k=copy.deepcopy(p['key']);k.update(window=d,form=0)
  for b,out in zip(p['pt'],p['S']):assert encode(k,b)[0]==out and decode(out,k)[0]==b
  counts[p['id']+'/'+p['language']]+=1;trials.add(p['trial'])
write(D/'LEGACY_REPLAY.json',dict(passed=True,counts=dict(counts),trials=len(trials),exact_saved_outputs=True,seconds=time.monotonic()-tic));checkpoint('legacy_saved_replay_complete',counts=dict(counts))
