#!/Users/vycdev/eyeloop/venv/bin/python
import json,time
from report_controls714 import fixture
from bootstrap714 import bootstrap
from report714 import placement,markdown
start=time.monotonic();rows=fixture();target={'D':1,'C':2}
res=bootstrap(rows,target)
assert len(res)==36 and all(len(x)==2000 for x in res.values())
for key,draws in res.items():
 item=placement(rows,target)[key]; assert all(x[0]==item['n'] for x in draws if key.endswith('/all'))
 if key=='644/R_6_3_NULL/all/all':assert all(x[1]==[1,1,.5] and x[2]==[2,2,.5] for x in draws)
 if key=='644/R_6_3/all/all':assert all(x[1]==[0,0,1.0] and x[2]==[0,0,1.0] for x in draws)
 if key=='662/K0/all/all':assert all(x[1]==[2,2,0.0] and x[2]==[4,4,0.0] for x in draws)
print(json.dumps({'status':'PARTIAL_PASS','draws':2000,'groups':len(rows),'seconds':time.monotonic()-start,'strict_shift_and_ties':True,'limitations':['second independently structured bootstrap consumer and independent renderer not yet built']},indent=2))
