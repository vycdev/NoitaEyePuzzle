"""Post-answer counters only; never regrade or fit Eye input."""
from bp1206_common import *
from bp1206_models import replay
rows=[]
for n in ['M1_STERN17','M1_BEATTY17','M1_COSTAS19']:
 if not(R/f'PILOT_OUTPUT_SEAL_{n}.json').exists():continue
 for i in range(2):
  tag=f'pilot_{n}_{i}';a=read(G/f'answers/{tag}.json');cfg=a['config'];k=a['key'];assert replay(cfg,k,a['sigma'],a['plaintext'])==a['ciphertext'];op=G/f'outputs/{tag}.json';seal=read(G/f'outputs/{tag}.seal.json');o=read(op)if op.exists()else dict(status='CAPPED',seconds=seal['resource']['seconds'])
  def idx(key):
   v=0
   for field,values in [('period','periods'),('rank','ranks'),('multiplier','multipliers'),('power','powers'),('shift','shifts')]:v=v*len(cfg[values])+cfg[values].index(key[field])
   return v+1
  actual=idx(k);canonical=actual
  if k['power']==1:canonical=min(actual,idx(k|dict(multiplier=(-k['multiplier'])%83,shift=(k['shift']+28*k['multiplier'])%83)))
  entered=o.get('global_settings',0)
  if o['status']=='CAPPED':assert entered<=canonical,('FAILED_CONTROL: solver passed a known complete witness',tag,entered,canonical)
  rows.append(dict(tag=tag,status=o['status'],seconds=o.get('seconds'),outer_entered=entered,outer_fraction_entered=entered/17423360,planted_outer_index=actual,canonical_planted_index=canonical,before_or_inside_known_witness=entered<=canonical,branches=o.get('branches'),nodes=o.get('nodes'),relaxation_survivors=o.get('relaxation_survivors'),memo_hits=o.get('memo_hits'),prefilter_rejected=o.get('prefilter_rejected'),prefilter_tested=o.get('prefilter_tested')))
dump('PROFILE1206',dict(rows=rows,post_answer=True,zero_extra_R_calls=True,Eye_imports=0,scope='Search counters, not certified rejection/first-death horizons. A CAPPED run cannot pass the known planted/canonical witness index. No output is regraded.'))
print(json.dumps(rows),flush=True)
