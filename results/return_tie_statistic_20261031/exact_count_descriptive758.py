"""LATE_DESCRIPTIVE only: cannot change frozen fit, gate or label."""
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from model758 import *
def table():
 by=collections.defaultdict(list)
 for q in stream(G/'heldout_predictions.jsonl'):by[q['fit']].append(q['row'])
 out={}
 for name,rows in by.items():
  slots=collections.defaultdict(lambda:[[],[]])
  for r in rows:
   if r['t']<=.35:slots[r['events']][0].append(r)
   elif r['t']>=.6:slots[r['events']][1].append(r)
  chosen=[];support={}
  for n,(lo,hi)in sorted(slots.items()):
   k=min(len(lo),len(hi));key=lambda r:objsha([758000000,'exact-count',r['uid']]);lo=sorted(lo,key=key)[:k];hi=sorted(hi,key=key)[:k];chosen+=lo+hi;support[str(n)]=dict(low=len(slots[n][0]),high=len(slots[n][1]),matched_each=k)
  out[name]=dict(n=len(chosen),integer_counts=support,score=gate(chosen),cluster_share=gate(chosen,'cluster_share'),selected_uids=[r['uid']for r in chosen])
 return dict(status='LATE_DESCRIPTIVE',rule='Within each heldout fit/machine and exact integer event count, retain equal numbers t<=.35 and t>=.60; lexicographic SHA256 order, no score selection. Reuse frozen fits and other-machine residual bounds. Does not rescue or replace the primary band-restricted gate.',fits=out)
if __name__=='__main__':
 clock('late_exact_count_before');save('EXACT_COUNT_BALANCED_DESCRIPTIVE.json',table());clock('late_exact_count_checkpoint')
