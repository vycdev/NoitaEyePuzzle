from common881 import *
from reuse881 import IARC

def run():
 clock('B_old_physical_replay_before');tic=time.monotonic();counts=collections.Counter();seen=collections.defaultdict(collections.Counter);chars=0
 for line in(G/'B_main/packets.jsonl').open():
  p=json.loads(line);r=p['row'];c=r['cell'];lang=r['language']
  if seen[c][lang]>=8 and not r['CMm5']:continue
  for pt,ct in zip(p['pt'],p['S']):
   old,g=IARC.encode(pt,p['key'],False);assert old==ct and g==0;chars+=len(pt)
  counts[c]+=1;seen[c][lang]+=1
 write(D/'B_OLD_PHYSICAL_REPLAY.json',dict(passed=True,counts=dict(counts),characters=chars,old_path='read-only codec878.encode, quarantine=False',new_path='encoder881, IRREG/d3/guardFalse',seconds=time.monotonic()-tic));checkpoint('B_old_physical_replay_complete',characters=chars,counts=dict(counts))
if __name__=='__main__':run()
