from common import *
from physical import verify
import subprocess
clock('tiny physical before')
z=subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(OUT/'toy381.cjs')],cwd=ROOT,env=env(),capture_output=True,text=True,check=True)
items=rows(GEN/'toy381.jsonl');assert len(items)==1080
chars=sum(verify(q) for q in items)
save('TOY_PHYSICAL.json',dict(status='PASS',cases=len(items),per_new_arm=360,characters=chars,node=json.loads(z.stdout),independent='face-to-site inverse and sequential tape reconstruction'))
clock('tiny physical checkpoint')
