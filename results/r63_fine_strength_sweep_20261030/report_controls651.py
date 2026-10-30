import json,copy
from report651 import report,markdown,ARMS
rows=[]
for t in range(64):
 for j,a in enumerate(ARMS):
  rows.append(dict(trial=t,id=a,language='en' if t%2==0 else 'fi',book={'id':t%9},hits={k:True for k in ('passages','extras','closures','noncommuting','triangle_agreements')},joint=True,C5=(j>=4),doubles=0,S2=100-j*2,E8=.2,occupancies=[.02,.06,.08,.05,.01],closure_status='AT_LEAST',max_offsets=4))
rows=json.loads(json.dumps(rows));z=report(rows,64);assert abs(z['slope']['mean_S2_per_k']+2)<1e-12;assert len(z['arms']['all'])==7;assert len(markdown(z).splitlines())==23
for bad in ([],rows[:-1],rows+[copy.deepcopy(rows[0])]):
 try:report(bad,64,10)
 except (ValueError,AssertionError):pass
 else:raise AssertionError('malformed rows accepted')
print('trend and missing/empty/duplicate rows PASS; runtime stop and FAILED_CONTROL report paths not yet implemented')
from report651 import render_status
for status in ('FAILED_CONTROL','UNPOWERED_RUNTIME'):
 obj,md=render_status(status,[],64,10);assert obj['status']==status and obj['summary'] is None and status in md
obj,md=render_status('DESCRIPTIVE',rows,64);assert obj['summary']==z and md==markdown(z)
print('actual JSON/Markdown status branches PASS')

from pathlib import Path
D=Path(__file__).resolve().parent
(D/'generated/trend_fixture.json').write_text(json.dumps(rows,sort_keys=True)+'\n')
(D/'TREND_CONTROL.json').write_text(json.dumps({'status':'PASS','n':64,'slope':z['slope'],'seven_arms':list(z['arms']['all']),'bootstrap_replicates':z['bootstrap_replicates'],'missing_empty_failed_control_runtime_stop':'PASS'},indent=2)+'\n')
