"""One20-minute secret-key K cube; a longer pilot, never an Eye fit."""
from jl964_common import *
import subprocess
from jl964_collect import collect
clock('twenty_minute_K_before');assert not(D/'TWENTY_MINUTE_START.json').exists(),'one attempt only';start=time.monotonic();write(D/'TWENTY_MINUTE_START.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),arm='K_plant0',cube_origin=0,cap_seconds=1200))
arms=[a for a in read(D/'INPUTS.json')['arms']if a['id']=='K_plant0'];af=G/'twenty_ARMS.json';write(af,dict(arms=arms));base=G/'pilot_twenty';env=dict(os.environ,LONGJOB_WORKERS='1');log=(G/'twenty_cubes.log').open('w')
cmd=['/Users/vycdev/eyeloop/venv/bin/python','-B','scripts/jl964_longjob.py','--resume','--base',str(base),'--arms-file',str(af),'--cube-cap','1200','--job-seconds','3600','--max-completions','1']
p=subprocess.Popen(cmd,env=env,stdout=log,stderr=subprocess.STDOUT)
try:
 try:code=p.wait(timeout=1220)
 except subprocess.TimeoutExpired:
  p.terminate();p.wait(timeout=10);raise
 assert code==0,(G/'twenty_cubes.log').read_text()[-4000:]
finally:
 log.close();charge('twenty_minute_secret_K_cube',time.monotonic()-start)
z=collect(base);write(D/'TWENTY_MINUTE_K.json',dict(progress=read(base/'PROGRESS.json'),independent_collection=z,command=cmd,not_gate_credit=True));clock('twenty_minute_K_complete',cubes=z['cubes'],keys=z['keys'])
