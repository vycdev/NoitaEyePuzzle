"""Paired diagnostic runs, at most two single-thread numerical children."""
from ts1285_run import *
from concurrent.futures import ThreadPoolExecutor

def pair(jobs):
 with ThreadPoolExecutor(max_workers=2) as pool:
  futs=[pool.submit(call,*job) for job in jobs]
  return [f.result() for f in futs]
def main():
 assert read(R/'STAGE0.json')['status']=='PASS';clock('stage1_begin');beg=read(R/'STAGE1_STARTED.json')['monotonic'] if (R/'STAGE1_STARTED.json').exists() else time.monotonic()
 if not (R/'STAGE1_STARTED.json').exists():dump('STAGE1_STARTED',dict(utc=utc(),monotonic=beg))
 baseline=[]
 for m in (83,62):
  baseline.append(('diag_FI'+str(m),dict(read(G/'inputs'/('FI'+str(m)+'.json')),cap=600),'baseline'))
 pair(baseline);checkpoint('STAGE1_FI_BASELINES')
 pair([('diag_EN62',dict(read(G/'inputs/EN62.json'),cap=600),'baseline'),('qual8_FI',read(G/'inputs/qual8_FI.json'),'baseline')]);checkpoint('STAGE1_CONTRASTS')
 outcomes=[]
 for toggle,cap in [('slice',600),('fine_layers',240),('witness_rows',240),('bidirectional',240)]:
  clock('stage1_'+toggle);assert time.monotonic()-beg<3300
  jobs=[]
  for m in (83,62):
   p=dict(read(G/'inputs'/('FI'+str(m)+'.json')),cap=cap,toggle=toggle,saved_soft=str(G/'outputs'/('diag_FI'+str(m)+'.json')))
   jobs.append((toggle+'_FI'+str(m),p,'diagnostic'))
  got=pair(jobs)
  outcomes.extend(dict(tag=job[0],status=o['status'],certified=bool(o['keys']),layers=o['layers'],seconds=row['seconds']) for job,(o,row) in zip(jobs,got))
  checkpoint('STAGE1_'+toggle.upper())
 clock('stage1_enumerate20');p=dict(read(G/'inputs/FI83.json'),cap=240)
 anchors=[]
 for z in outcomes:
  lp=G/'outputs'/(z['tag']+'.json.layers.json')
  if lp.exists():
   anchors += [v['model'] for v in read(lp)['layers'] if v.get('complete') and v['depth']==20 and z['tag'].endswith('83')]
 if anchors:p['enum_anchor']=anchors[0]
 o,row=call('enum20_FI83',p,'enumerate20');outcomes.append(dict(tag='enum20_FI83',partial_keys=o['partial_keys'],duplicates=o['duplicates_on_unread_rows'],seconds=row['seconds']))
 qual=read(R/'QUAL8_FI.json')['certified'];success=qual and (any(z.get('layers',{}).get('completed_depth',0)>=20 for z in outcomes) or o['duplicates_on_unread_rows']>0)
 dump('STAGE1',dict(status='PASS' if success else 'FAIL',seconds=time.monotonic()-beg,outcomes=outcomes,qualification_pass=qual));checkpoint('STAGE1',passed=success)
 print('STAGE1',success,flush=True)
if __name__=='__main__':main()
