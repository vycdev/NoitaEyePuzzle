"""Regenerate the eight validated main blocks into a new empty owned directory."""
import os
for key in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[key]='1'
os.environ['PYTHONDONTWRITEBYTECODE']='1'
import json,pathlib,subprocess,time
import runner646 as r
from validation646 import discover
P=pathlib.Path(__file__).resolve().parent; G=P/'generated'; target=G/'reproduce646';target.mkdir(exist_ok=False)
select=set(json.loads((P/'VALIDATION.json').read_text())['replayed_trials']);jobs=[j for j in json.loads((P/'MAIN_JOBS.json').read_text()) if j['trial'] in select];(target/'jobs.json').write_text(json.dumps(jobs));dest=target/'packets.jsonl'
with (target/'worker.log').open('w') as log:subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(P/'worker523.cjs'),str(target/'jobs.json'),str(dest),str(time.time()+1800)],cwd=r.ROOT,env=os.environ,stdout=log,stderr=log,check=True)
packets=[json.loads(line) for line in dest.open()];expected={(q['trial'],q['id']):q for line in (G/'main.jsonl').open() if (q:=json.loads(line))['trial'] in select};assert len(expected)==len(packets) and all(q==expected[q['trial'],q['id']] for q in packets)
rows,chars=r.audit(packets,jobs);original={(q['trial'],q['id']):q for q in json.loads((G/'ROWS.json').read_text())};assert all(q==original[q['trial'],q['id']] for q in rows);count=discover(packets,'reproduce646_discovery');print(json.dumps({'blocks':len(select),'packet_count':len(packets),'characters':chars,'independent_discoveries':count,'status':'PASS'}))
