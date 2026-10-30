import hashlib,json,os,subprocess,sys,time
from pathlib import Path
r=Path(__file__).parent;d=r/'generated'/'n11';rows=[]
files=['lazy587.py','evaluate587.py','FROZEN_SCOPE.json','TINY_SUMMARY.json']
seal={x:hashlib.sha256((r/x).read_bytes()).hexdigest() for x in files}
first_start=(r/'N11_FREEZE.json').stat().st_mtime
(r/'N11_FREEZE_CORRECTED.json').write_text(json.dumps(dict(files=seal,seeds={'425200002':517200002,'425200006':517200006},native_cap=60,whole_cap=76,configured_native_reserve=59.8,outer_watchdog=75),indent=2,sort_keys=True)+'\n')
for tag in (425200002,425200006):
 start=time.monotonic();charge=(time.time()-first_start if tag==425200002 else 0); budget=max(0.,59.5-charge); whole=max(0.,74-charge); cmd=[sys.executable,'-B',str(r/'lazy587.py'),str(tag),str(517000000+tag%1000000),str(budget),str(whole)];env=dict(os.environ,OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1')
 try:
  p=subprocess.run(cmd,env=env,text=True,capture_output=True,timeout=max(0.01,75-charge));status='FINISHED' if p.returncode==0 else 'ERROR'
  if p.returncode:raise RuntimeError(p.stderr)
 except subprocess.TimeoutExpired:status='WHOLE_PIPELINE_CAP'
 duration=time.monotonic()-start+charge;fn=d/f'{tag}.output.json' if status=='FINISHED' else d/f'{tag}.progress.json';out=json.loads(fn.read_text())
 row={k:out[k] for k in ('tag','positive_classes','complete','refinements','initial_size','final_size','native_seconds')};row.update(calls=len(out['calls']),wall_seconds=duration,status=status,conservative_prior_attempt_charge=charge);row['native_seconds']+=charge
 assert duration<76 and row['native_seconds']<=60,row
 rows.append(row);(r/'N11_PROGRESS.json').write_text(json.dumps({'rows':rows},indent=2,sort_keys=True)+'\n');print(json.dumps(row),flush=True)
(r/'N11.json').write_text(json.dumps({'status':'CAPPED_OBSERVATION','rows':rows},indent=2,sort_keys=True)+'\n')
