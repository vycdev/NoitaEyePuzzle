"""0-Eye-import lifecycle validation; never submits or touches a long job."""
from bp1206_common import *
from bp1206_supervisor import run,racetest
clock('fallback_lifecycle_precheck');old=read(ROOT/'results/basemem_1203_20261108/DECODER_FREEZE1203.json')
dump('STANDIN_FREEZE1206',dict(max_hours=1,pins=[pin(ROOT/'scripts'/n)for n in ['bp1206_job.py','bp1206_supervisor.py','bp1206_standin.py','bp1206_jobtest.py']],Eye=old['Eye'],standin_only=True,no_scientific_gate_credit=True))
# The production own-child ESRCH handling is exercised under forced exit races.
racetest();os.environ['BP1206_JOB_TEST_FREEZE']=str(R/'STANDIN_FREEZE1206.json')
with(G/'logs/jobvalidate.log').open('w')as f:m=run([PY,'-B','scripts/bp1206_jobtest.py'],180,G/'logs/jobvalidate.resource.json',stdout=f,heartbeat=lambda:print('JOBVALIDATE',utc(),flush=True))
assert m['reason']=='EXIT',(m,(G/'logs/jobvalidate.log').read_text());assert read(R/'JOB_TEST1206.json')['Eye_imports']==0;print('JOB VALIDATION PASS',flush=True)
