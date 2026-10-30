"""Planned-size serialization sensitivity instrument; no real carrier features."""
from base670 import *
import ranks670 as R,consumer670 as Q,bootstrap670 as B,numpy as np

def instrument(kind):
 rr=[];counts={a:(4096 if a in ARMS[:3] else 1024) for a in ARMS}
 for i in range(4096):
  lang='en' if i%2==0 else 'fi';book=(i//2)% (3 if lang=='en' else 6)+(0 if lang=='en' else 3)
  for a in ARMS:
   if i>=counts[a]:continue
   # Walsh signs give exactly tied orthogonal columns before conditioning on bit5.
   values=[float(1 if ((i&j).bit_count()%2) else -1) for j in range(1,17)] if kind=='orthogonal' else [float(1 if i&1 else -1)]*16
   # Give the duplicate instrument a within-language varying sign as well.
   if kind=='duplicate':values=[float(1 if i&2 else -1)]*16
   r=dict(trial=670000000+i,id=a,language=lang,book={'id':book},control=a.endswith('_NULL'),group_corner=bool(i&32),H_ORDER=list(H));r.update(zip(H,values));rr.append(r)
 return rr

def run():
 clock('sensitivity_before');t=time.monotonic();receipts=[];results={};owned=G/'sensitivity_v2'
 for kind in ('duplicate','orthogonal'):
  path=owned/('instrument_'+kind);path.mkdir(parents=True,exist_ok=False);rs=instrument(kind)
  with (path/'rows.jsonl').open('w') as f:
   for r in rs:f.write(canonical(r)+'\n')
  rs=list(rows(path/'rows.jsonl'));z=R.export(rs,path);w,des=B.weights(rs,P['bootstrap']['seed'],2000);np.save(path/'weights.npy',w);save('design.json',des,path)
  arr,info=B.calculate(rs,w,path/'bootstrap');B.export_summary(arr,info,path)
  # Full report independent reconstruction, and full2000 draw replay are real consumers.
  plans=B.setup(rs)
  for s,a,tg,v,X,plan,ix in plans:Q.check_result(X,plan.calc())
  other,oi=B.calculate(rs,w,path/'reconstruction',independent=True,reference=arr);zz=B.export_summary(other,oi,path/'reconstruction')
  # Re-running actual production JSON/Markdown consumers guarantees canonical replay.
  R.export(list(rows(path/'rows.jsonl')),path/'empty_report');assert (path/'MATRICES.md').read_bytes()==(path/'empty_report/MATRICES.md').read_bytes()
  pr={}
  for s in SCOPES:
   for a in ARMS:
    for tg in SUBSETS:
     v=z[s][a][tg]['spectrum'];pr[s,a,tg]=v['participation_ratio']
  results[kind]=pr;receipts.append(dict(kind=kind,carriers=len(rs),design=des,report_primary_independent='PASS',draws=2000,bootstrap_independent='PASS',production_seconds=info['seconds'],independent_seconds=oi['seconds'],elapsed=info['seconds']+oi['seconds'],PR_min=min(x for x in pr.values() if x is not None),PR_max=max(x for x in pr.values() if x is not None)))
 for key in results['duplicate']:
  assert abs(results['duplicate'][key]-1)<1e-10
  # Conditioning on language fixes one Walsh bit; some columns constant/duplicates.
  assert results['orthogonal'][key]>=7, (key,results['orthogonal'][key])
 # Additional coherent conditioning: select equality of two previously orthogonal
 # Walsh columns. The real report must turn their rho0 overall into rho1 in corners.
 cond=instrument('orthogonal')
 for r in cond:r['group_corner']=r[H[1]]==r[H[3]]
 where=owned/'conditioned';where.mkdir();save('rows.json',cond,where);cz=R.export(load(where/'rows.json'),where)
 for s in SCOPES:
  for a in ARMS:
   assert abs(cz[s][a]['overall']['pairwise_rho'][1][3])<1e-12
   assert abs(cz[s][a]['corner']['pairwise_rho'][1][3]-1)<1e-12
 save('SENSITIVITY.json',dict(status='PASS',instruments=receipts,all42cohorts_separate=True,corner_conditioning=True,conditioning_rho0_to1_all21_strata=True,unequal_arm_allocation=True,seconds=time.monotonic()-t,interpretation='Statistical consumer instruments, not legal physical H packets; known algebraic H restrictions are not asserted orthogonal. Tied-rank dependence changes are coherent within these test matrices.'))
 clock('sensitivity_checkpoint')
if __name__=='__main__':run()
