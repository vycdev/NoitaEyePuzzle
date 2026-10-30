"""Exhaustive count/quantile boundary rehearsal through actual row consumers."""
from preblock_extra739 import *
from scipy.stats import binom
import numpy as np

def run():
 clock('stage2_exhaustive_boundaries_before');good=next(r for r in primitive('CANDIDATE') if r['E']);low=next(r for r in primitive('CANDIDATE') if r['group_corner'] and not r['E']);bad=next(r for r in primitive('CANDIDATE') if not r['group_corner']);[coherent(r) for r in [good,low,bad]]
 def small(template,t):return {k:template[k] for k in ('R','J','M','S2','occupancy_1_4','occupancy_5_8','Omega','E','group_corner','joint')}|{'trial':t}
 null=[small(bad,0)];qcases=0
 for c in range(1,2049):
  hi_need=c-math.ceil(.975*c)+1
  for high in sorted({max(0,hi_need-1),hi_need,min(c,hi_need+1)}):
   A=[small(low if i<c-high else good,i) for i in range(c)];K=[small(bad,i) for i in range(c)];v=arm_verdict(A,K,null);qcases+=1
   assert v['bands']['J']==[110 if c-high>=math.ceil(.025*c) else 112,110 if c-high>=math.ceil(.975*c) else 112]
   assert v['flags']['map_band']==(c-high>=math.ceil(.025*c) and high>=hi_need)
  if c%256==0:clock('boundary_quantile_'+str(c))
 # Every discordant count: actual paired consumer at strict-p threshold neighbors.
 pcases=0
 for m in range(1,2049):
  ws=np.arange(m+1);p=binom.sf(ws-1,m,.5);valid=np.flatnonzero(p<.01);at=int(valid[0]) if len(valid) else m+1
  for w in sorted({max(0,at-1),min(m,at),min(m,at+1)}):
   v=paired([True]*w+[False]*(m-w),[False]*w+[True]*(m-w));assert (v['p']<.01)==(w>=at);pcases+=1
 # E count boundaries in the actual row finalizer, with rate comparison at equal n.
 n=2048;ecases=0
 for e in range(n+1):
  A=[small(good if i<e else low,i) for i in range(n)]
  for k in sorted({max(0,e-1),e,min(n,e+1)}):
   K=[small(good if i<k else bad,i) for i in range(n)];v=arm_verdict(A,K,null);assert v['flags']['E_gate']==(e>=3 and e>=k);ecases+=1
  if e%256==0:clock('boundary_E_'+str(e))
 from run739 import compact_table
 text=compact_table([enrich(r) for r in primitive('CANDIDATE')],['K0',ARMS[0],ARMS[0]+'_NULL']);assert text==compact_table(json.loads(json.dumps([enrich(r) for r in primitive('CANDIDATE')],sort_keys=True)),['K0',ARMS[0],ARMS[0]+'_NULL'])
 save('EXHAUSTIVE_BOUNDARIES.json',dict(status='PASS',quantile_corner_counts=list([1,2048]),actual_row_quantile_cases=qcases,actual_strict_p_cases=pcases,actual_E_count_cases=ecases,all_E_counts=[0,2048],primitive_templates_coherent=True,compact_report_consumer=text,coupling='Per-arm flags; no multi-arm rare-event conjunction'))
 seal('PRE_BLOCK_SEAL.json');clock('stage2_exhaustive_boundaries_checkpoint')
if __name__=='__main__':run()
