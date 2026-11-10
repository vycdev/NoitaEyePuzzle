"""Recover interrupted wrapper summaries from sealed per-round progress.

No puzzle jobs are rerun, no certificate counts change and raw outputs remain
untouched. Reconstruct each pool by replaying recorded releases from the same
warm ordering; include the interrupted terminal round with lower-bound stats.
"""
from cp1288_common import *
import numpy as np
def recover():
 raw=read(R/'GROWTH.json');rows=[];repairs=[]
 for old in raw['rows']:
  row=dict(old);p=read(ROOT/row['input']['path']);op=ROOT/row['output']['path'];out=read(op)
  rounds=out.get('rounds',[]);snapshot=Path(str(op)+'.growth.progress.json')
  if not rounds and snapshot.exists():
   rounds=read(snapshot)['rounds'];n=p.get('n',83);a=p.get('a',27);z=np.load(p['diagnostic_marginals'])
   unknown=set(range(a))-{int(j)for j in p.get('fixed_actions',{})}-{0}
   pools={j:set(sorted(range(n),key=lambda c:(-float(1-z[j,c,c]),c))[:p['support']+8])for j in unknown}
   initial={j:set(v)for j,v in pools.items()}
   for rr in rounds:
    assert rr['pool_sizes']=={str(j):len(v)for j,v in pools.items()},('POOL_REPLAY',row['tag'],rr['round'])
    for j,c in rr.get('released',[]):
     assert c not in pools[j];pools[j].add(c)
   active=Path(str(op)+f'.round{len(rounds)}.json.progress.json');progress=read(active)if active.exists()else None
   term=dict(round=len(rounds),status=row['status'],reason=row['reason'],seconds_at_finish=row['seconds'],pool_sizes={str(j):len(v)for j,v in pools.items()},pool_total=sum(map(len,pools.values())),released=[],interrupted=True,arc_visits=((progress or{}).get('propagation')or{}).get('arc_visits',0),sat_conflicts=((progress or{}).get('sat')or{}).get('conflicts',0),progress=progress)
   rounds=rounds+[term]
   row.update(initial_pool_total=sum(map(len,initial.values())),final_pool_total=sum(map(len,pools.values())),total_conflicts=sum(rr.get('sat_conflicts',0)for rr in rounds),total_arc_visits=sum(rr.get('arc_visits',0)for rr in rounds),summary_recovered=True)
   repairs.append(dict(tag=row['tag'],raw_output=pin(op),snapshot=pin(snapshot),terminal_progress=pin(active)if active.exists()else None,completed_rounds=len(rounds)-1,terminal_round_interrupted=True,pool_replay=True,certificate_count_unchanged=True))
  origin,lang=row['tag'][len('growth_'):].split('_');i=0 if lang=='EN'else 1
  answer=read(ROOT/f'generated/{origin}/answers/width6_plant{i}_{lang}.json')
  compact=[]
  for rr in rounds:
   released=rr.get('released',[]);correct=sum(answer['T'][j][c]!=c for j,c in released)
   item={k:v for k,v in rr.items()if k not in ('assumption_core','proved_cut')}
   item.update(released_planted_support=correct,released_wrong=len(released)-correct)
   compact.append(item)
  row['rounds']=compact;rows.append(row)
 result=dict(raw,rows=rows,raw_grade=pin(R/'GROWTH.json'),summary_recovery=repairs)
 assert sum(row['certified']for row in rows)==raw['certified']
 dump('GROWTH_AUDITED',result)
 dump('SUMMARY_RECOVERY',dict(utc=utc(),repairs=repairs,no_reruns=True,raw_receipts_preserved=True,counts_unchanged=True,scope='Only interrupted wrapper summaries restored from atomic round logs and independently replayed pool releases; terminal native statistics are lower bounds.'))
 return result
if __name__=='__main__':recover()
