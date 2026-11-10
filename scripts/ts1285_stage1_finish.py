"""Finish planned eager-encoding diagnosis within the original one-hour stage."""
from ts1285_stage1 import pair
from ts1285_common import *
def main():
 clock('stage1_finish');beg=read(R/'STAGE1_STARTED.json')['monotonic'];primary=read(R/'STAGE1.json')
 if primary['status']=='PASS':print('PRIMARY PASS',flush=True);return
 assert (R/'STAGE1_EXTENSION_PLAN.json').exists()
 if not (R/'STAGE1_PRIMARY.json').exists():write(R/'STAGE1_PRIMARY.json',primary)
 assert time.monotonic()-beg<3600,'ORIGINAL_STAGE1_TIME_LIMIT'
 if not all((R/('EAGER_FI'+str(m)+'.json')).exists() for m in (83,62)):assert time.monotonic()-beg<2940,'STAGE1_LAUNCH_RESERVE'
 jobs=[]
 for m in (83,62):
  jobs.append(('eager_FI'+str(m),dict(read(G/'inputs'/('FI'+str(m)+'.json')),cap=600,toggle='eager_products',saved_soft=str(G/'outputs'/('diag_FI'+str(m)+'.json'))),'diagnostic'))
 got=pair(jobs);outcomes=primary['outcomes'][:]
 outcomes.extend(dict(tag=job[0],status=o['status'],certified=bool(o['keys']),layers=o['layers'],seconds=row['seconds']) for job,(o,row) in zip(jobs,got))
 passed=primary['qualification_pass'] and any(z.get('layers',{}).get('completed_depth',0)>=20 for z in outcomes)
 dump('STAGE1',dict(status='PASS' if passed else 'FAIL',seconds=time.monotonic()-beg,outcomes=outcomes,qualification_pass=primary['qualification_pass'],planned_eager_extension=True))
 checkpoint('STAGE1_FINAL',passed=passed);print('STAGE1 FINAL',passed,flush=True)
if __name__=='__main__':main()
