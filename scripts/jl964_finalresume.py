"""Short repeat after lifecycle hardening; completed work remains untouched."""
from jl964_common import *
from jl964_collect import collect
import subprocess
clock('final_resume_before');tic=time.monotonic();base=G/'pilot_resume';old={p.name:(pin(p)['sha256'],p.stat().st_mtime_ns)for p in(base/'completed').glob('*.json')};rows=[]
cmd=['/Users/vycdev/eyeloop/venv/bin/python','-B','scripts/jl964_longjob.py','--resume','--base',str(base),'--arms-file',str(G/'pilot_resume_ARMS.json'),'--cube-cap','10','--stop-after','25']
for i in range(2):
 with(G/f'final_resume_{i}.log').open('w')as f:z=subprocess.run(cmd,env=dict(os.environ,LONGJOB_WORKERS='1'),stdout=f,stderr=subprocess.STDOUT,timeout=40)
 assert z.returncode==0
 assert all(pin(base/'completed'/name)['sha256']==v[0]and(base/'completed'/name).stat().st_mtime_ns==v[1]for name,v in old.items())
 result=read(base/'RESULT.json');assert result['label']=='CHECKPOINTED_STOP'and not result['complete'];rows.append(dict(cubes=read(base/'PROGRESS.json')['cubes_done'],result_label=result['label']))
assert rows[1]['cubes']>rows[0]['cubes'];out=dict(passed=True,finished_records_preserved=len(old),repeated_finished_cubes=0,rows=rows,independent_collection=collect(base));write(D/'FINAL_RESUME_TEST.json',out);charge('final_hardened_resume',time.monotonic()-tic);clock('final_resume_complete')
