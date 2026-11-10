"""Contradiction-guided support growth, four graded development cases only."""
from cp1288_puzzle import *
from cp1288_jobs import batch
def main():
 clock('stage2_begin');started=time.monotonic();curve=read(R/'CURVE.json');assert not curve['skip_growth']
 cases=[]
 for tag,p,a in dev_cases():
  clean={k:v for k,v in p.items()if k not in ('candidate_supports','oracle_supports','oracle_tables','diagnostic_rounding')}
  cases.append(('growth_'+tag,dict(clean,cap=600)))
 assert read(R/'GROWTH_PRECHECK.json')['status']=='PASS'
 dump('GROWTH_PROTOCOL',dict(utc=utc(),before_calls=True,cap=600,stage_cap=3000,initial='Warm descending1-diagonal, s+8 cards per letter',core='Retractable membership assumptions on exact-s SAT master; sound propagation provenance narrows the TCCORE UNSAT separation cut. If native residual CNF UNSAT, use all outside members. Native master assumption core, not claimed native full-word CNF core.',large_core='If core>8, release at most8 core members read at last conflicting word edge; local action/core fallback if edge supplies none. Rank candidate missing endpoints by count then warm image score.',success='At least3/4 development cases certify, every key independently re-encrypts',code=[pin(ROOT/f'scripts/cp1288_{part}.py')for part in ('growth','edges','stage2','exact')]))
 done=batch(cases,entry='cp1288_growth.py',deadline=started+3000);answers={tag:a for tag,p,a in dev_cases()};rows=[]
 for row in done:
  p=read(ROOT/row['input']['path']);out=read(ROOT/row['output']['path']);answer=answers[row['tag'][len('growth_'):]]
  for key in out['keys']:verify(p,key)
  logs=[]
  for rr in out.get('rounds',[]):
   released=rr.get('released',[]);correct=sum(answer['T'][j][c]!=c for j,c in released)
   compact={k:v for k,v in rr.items()if k not in ('assumption_core','proved_cut')}
   logs.append(dict(compact,released_planted_support=correct,released_wrong=len(released)-correct))
  row.update(rounds=logs,initial_pool_total=sum(map(len,out.get('initial_pools',{}).values())),final_pool_total=sum(map(len,out.get('final_pools',{}).values())),total_conflicts=out.get('total_conflicts',0),total_arc_visits=out.get('total_arc_visits',0))
  rows.append(row)
 count=sum(row['certified']for row in rows)
 dump('GROWTH',dict(utc=utc(),certified=count,tested=len(rows),passed=count>=3,rows=rows,stage_seconds=time.monotonic()-started,elapsed=clock('stage2_complete')))
 checkpoint('Stage2 contradiction-guided growth development gate '+('passes'if count>=3 else'fails'))
 print('STAGE2',count,'/4',flush=True)
if __name__=='__main__':main()
