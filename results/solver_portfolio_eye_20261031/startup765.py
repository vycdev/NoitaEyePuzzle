print('765_STARTUP_BRANCH_AUDIT_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys
from pathlib import Path
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D))
from harness765 import *
clock('startup_branch_audit_before');j=job(765000999,'cadical195',240,prefix='allstall_fixture');save('generated/'+j['stem']+'.watch.json',dict(stalled=True,capped=False,cpu=.2,wall=90,attempt=2,exit=137));r=row_from(j,3);assert r['status']=='NOT_RUN' and r['classes'] is None and r['first_class'] is None and r['charged_cap']==0
checked=[]
for group in ['DETECTION','LADDER','DOSES','EYE']:
 for v in read(group+'_UNGRADED.json'):
  if v.get('native_watch'):assert not v['native_watch']['stalled'];checked.append(v['stem'])
save('STARTUP_BRANCH_AUDIT.json',dict(status='PASS',fixture=r,actual_rows_unchanged=len(checked),source_sha256=digest(D/'harness765.py'),checkpoint=clock('startup_branch_audit_checkpoint')))
repairs=read('REPAIRS.json')
if not any(v['id']==5 for v in repairs):repairs.append(dict(id=5,phase='Stage2',kind='no_value',counted=True,event='Corrected dormant all-three-startup-stalls counter branch to NOT_RUN/classes:null/zero packet exposure. No actual packet entered this branch; all existing values are unchanged. Real counter fixture passes.',value_changes=False,receipt='STARTUP_BRANCH_AUDIT.json'));save('REPAIRS.json',repairs)
