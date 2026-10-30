"""Gated full finite census and independent serialized reconstruction."""
import json, math, pathlib, time, hashlib
import numpy as np
from study713 import D,G,clock,blocks,save,aggregate,markdown
from draws713 import run
from rebuild713 import rebuild,render,check_draws

def interval(x):
 x=np.sort(np.asarray(x)[np.isfinite(x)]);n=len(x)
 return {'interval':[float(x[math.ceil(.025*n)-1]),float(x[math.ceil(.975*n)-1])] if n else None,'undefined':2000-n}
def divide(a,b):
 out=np.full(a.shape,np.nan);np.divide(a,b,out=out,where=b!=0);return out

def intervals(b):
 result={}
 for key,z in b['cells'].items():
  a=np.asarray(z['counts'],dtype=float).reshape(2000,4,64);q={}
  for lo,hi in ((1,8),(9,16),(17,32),(33,64),(1,64)):
   odd=np.arange(lo-1,hi,2);even=np.arange(lo,hi,2);oh=a[:,0,odd].sum(axis=1);oo=a[:,1,odd].sum(axis=1);eh=a[:,0,even].sum(axis=1);eo=a[:,1,even].sum(axis=1)
   q[f'{lo}-{hi}']={'odd_rate':interval(divide(oh,oo)),'even_rate':interval(divide(eh,eo)),'D':interval(divide(eh,eo)-divide(oh,oo))}
  q['occupancy_curve']=[interval(divide(a[:,0,k],a[:,1,k])) for k in range(64)]
  q['first_hazard_curve']=[interval(divide(a[:,2,k],a[:,3,k])) for k in range(64)]
  q['group_mean_D']=interval(divide(np.asarray(z['group_D_sum']),np.asarray(z['group_D_n'])))
  result[key]=q
 return result

def main():
 gate=json.loads((D/'PILOT_INSTRUMENT.json').read_text());assert gate['release'];clock('census_before');t=time.monotonic()
 rows,validation=blocks(None,True); assert len(rows)==12288 and validation['physical_originals']==8192 and validation['nulls']==4096
 save(G/'event_counts.json',rows);clock('recount_physical_checkpoint');print('recount and physical complete',validation,flush=True)
 rows=json.loads((G/'event_counts.json').read_text());t2=time.monotonic();cells=aggregate(rows);b=run(rows);bints=intervals(b);save(G/'draws.json',b);save(D/'SUMMARY.json',{'cells':cells,'intervals':bints,'primary':b['primary'],'primary_interval':b['primary_interval'],'primary_undefined':b['primary_undefined']});md=markdown(cells,{'primary':b['primary'],'interval':b['primary_interval'],'undefined':b['primary_undefined']});(D/'TABLES.md').write_text(md);clock('summary_checkpoint');print('summary complete',time.monotonic()-t2,flush=True)
 assert rebuild(rows)==cells;assert check_draws(rows,json.loads((G/'draws.json').read_text()));assert render(cells,b['primary'],b['primary_interval'],b['primary_undefined'])==md
 clock('independent_rebuild_checkpoint');files=[]
 for p in sorted(G.rglob('*')):
  if p.is_file():files.append({'path':str(p.relative_to(D)), 'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
 save(D/'GENERATED_MANIFEST.json',{'files':files});save(D/'VALIDATION.json',{'status':'PASS','allocated_blocks':4096,'complete_blocks':4096,'missing_blocks':0,'groups':len(rows),'physical':validation,'independent_recount':'all groups, literal and event table, historical arrays and S2/E8','third_audit_groups':48,'seed_replay_objects':24,'draws_rebuilt':2000,'json_tolerance':'integer exact; group floating sums and paired draws absolute 1e-10','markdown':'byte exact','elapsed_s':time.monotonic()-t});clock('validation_checkpoint');print('COMPLETE',flush=True)
if __name__=='__main__':main()
