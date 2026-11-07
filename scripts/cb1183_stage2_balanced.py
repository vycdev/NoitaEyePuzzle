"""Balanced scheduling correction; frozen beam/consumer/seeds/caps unchanged."""
from cb1183_stage2 import *
def main():
 clock('stage2_balanced_before')
 write(R/'DEV_SCHEDULING_REPAIR1183.json',dict(reason='Full-column inputs survive the weak arc-consistency prefilter. Sequential256-call plant scheduling would starve the second plant/null arms under the fixed110-minute stage boundary.',no_answers_revealed=True,change='Round-robin the same ranked top256 of both plants and both nulls. Existing durable outputs replay without repeated solving. Honor only whole unchanged590/600 caps. Pause old controller only after its active numerical child is fully finished and reaped. Identical projected C12 cribs replay the exact same sealed solver result rather than repeat a numerical search; CAPPED remains CAPPED. No shortening, reranking, seed/model/consumer change.',stage2_boundary_seconds=6600,old_controller_pin=pin(ROOT/'scripts/cb1183_stage2.py')))
 checkpoint('stage2 balanced development scheduling correction before answer reveal')
 arms={}
 for i,seed in enumerate([1183100000,1183100001]):
  for kind,s in [('dev',seed),('devnull',1183150000+i)]:
   ip=G/f'inputs/{"plant"if kind=="dev"else"null"}_{s}.json';x=read(ip);tag=f'{kind}_{s}';b=run_beam(x,tag)
   es=b['entries'][:256];fs=toff_filter(x['ct'],[dict(id=e['id'],crib=crib(e,12))for e in es],tag)
   arms[tag]=dict(seed=s,ct=x['ct'],entries=es,filters=fs,rows=[],first=None,cache={})
 jobs=[]
 for i in range(256):
  for tag in arms:jobs.append((tag,i))
 for tag,i in jobs:
  a=arms[tag]
  if a['first']:continue
  e=a['entries'][i];f=a['filters'][i];r=dict(rank=i+1,id=e['id'],filter=f)
  op=G/f'outputs/{tag}_{i:04d}.json';sig=canon(crib(e,12))
  if f['status']=='UNSAT':r.update(status='UNSAT',source='PREFILTER1172')
  elif sig in a['cache']:
   r.update(a['cache'][sig]);r['source']='IDENTICAL_C12_REPLAY'
  elif op.exists():
   out=read(op);r.update(status=out['status'],source='EXACT_DURABLE_REPLAY',output=pin(op))
  elif remaining(6600)<610:r.update(status='UNRUN',source='TIME_LIMIT_BEFORE_FULL600')
  else:
   out=call('TOFFOLI19',a['ct'],crib(e,12),f'{tag}_{i:04d}',600);r.update(status=out['status'],source='C12',output=pin(op))
  if 'output'in r:a['cache'][sig]={k:r[k]for k in ('status','output')}
  a['rows'].append(r)
  if r['status']=='SAT':a['first']=dict(rank=i+1,output=r['output'])
  write(G/f'outputs/{tag}.balanced.rows.json',a['rows'])
  if i%8==0:print('BALANCED_DEV',tag,i+1,r['status'],flush=True)
 runs=[]
 for i,seed in enumerate([1183100000,1183100001]):
  def packed(tag):
   a=arms[tag];return dict(rows=a['rows'],first=a['first'],counts=dict(collections.Counter(x['status']for x in a['rows'])),requested=256,unprocessed_after_first=256-len(a['rows'])if a['first']else 0)
  runs.append(dict(seed=seed,null_seed=1183150000+i,beam=pin(G/f'outputs/dev_{seed}.beam.json'),plant=packed(f'dev_{seed}'),null=packed(f'devnull_{1183150000+i}')))
 write(G/'outputs/dev_sealed_runs.json',runs)
 write(R/'DEV_SEALS1183.json',dict(rows=pin(G/'outputs/dev_sealed_runs.json'),counts={str(r['seed']):dict(plant=r['plant']['counts'],null=r['null']['counts'])for r in runs},utc=dt.datetime.now(dt.timezone.utc).isoformat(),answers_revealed=False,scheduling_repair=pin(R/'DEV_SCHEDULING_REPAIR1183.json')))
 checkpoint('stage2 balanced development outputs sealed before grading')
 graded=[]
 for row in runs:
  g=grade(row['seed'],read(ROOT/row['beam']['path']),row['plant']);g['pipeline']={k:v for k,v in row['plant'].items()if k!='rows'};g['pipeline']['rows']=pin(G/f"outputs/dev_{row['seed']}.balanced.rows.json");g['null_counts']=row['null']['counts'];g['null_all_unsat']=len(row['null']['rows'])==256 and all(x['status']=='UNSAT'for x in row['null']['rows']);graded.append(g)
 powered=sum(g['success']for g in graded)>=1 and all(g['null_all_unsat']for g in graded)
 write(R/'POWER1183.json',dict(status='POWERED'if powered else'BEAM_UNPOWERED',rows=graded,planted_successes=sum(g['success']for g in graded),gate='ELIGIBLE'if powered else'SKIPPED_BEAM_UNPOWERED',stage2_time_limited=any('UNRUN'in g['pipeline']['counts']or'UNRUN'in g['null_counts']for g in graded),no_new_gate_credit=True))
 clock('stage2_complete');checkpoint('stage2 balanced beam power and ranks graded')
if __name__=='__main__':main()
