print('FINAL_PRECOHORT761',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common761 import *
clock('final_precohort_before')
with Machine()as M:
 q=M.call(dict(mode='fixture',trial=761009012,A=30))
 for i,(pt,e)in enumerate(zip(q['pt'],q['encoded'])):assert physical_branch(q['key'],pt,i)==e['out']and physical_branch(q['key'],e['out'],i,True)==pt
# Consumers for per-lag and delimiter descriptive reductions use a serialized full packet.
source=SOURCE.strict_source(761009013);strict_check(source['pt'])
with Machine()as M:
 p=M.call(dict(source=source,arms=['K0','K0_BRANCH']))
 for z in p:
  verify(z);r=packet_row(z,True);assert len(r['transfer_lag'])==64
  for field in('ties','tie_hits','unequal','unequal_hits'):assert sum(x[field]for x in r['transfer_lag'])==sum(x[field]for x in r['transfer'])
  assert basic(z['S'])==slow(z['S'])
save('FINAL_PRECOHORT.json',dict(status='PASS',utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),FI_branch_fixture_seed=761009012,EN_pipeline_fixture_seed=761009013,full_real_row_consumer=True,hashes={n:sha(P/n)for n in('common761.py','machine761.cjs','tables761.py','CONTROL_CHECKLIST.json','REPAIRS.json')},first_cohort_not_started=not(G/'fresh').exists()))
r=load(P/'CONTROL_READY_SEAL.json');r['final_precohort_sha256']=sha(P/'FINAL_PRECOHORT.json');r['ready_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat();save('CONTROL_READY_SEAL.json',r)
clock('final_precohort_checkpoint')
