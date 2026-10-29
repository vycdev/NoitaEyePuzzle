#!/usr/bin/env python3
import json,sys,time,datetime,subprocess,hashlib,os
from pathlib import Path
from model235 import *
from finalize235 import validate

def dump(name,x):HERE.joinpath(name).write_text(json.dumps(x,indent=2,sort_keys=True)+'\n')
ids=IDS[:5];g=HERE/'generated';start=time.monotonic();checks=['CHECKPOINT_AUTH.json','CHECKPOINT_TINY.json','CHECKPOINT_FULL.json','SAT_TINY_CONTROLS.json','SAT_FULL_PILOT.json','MECHANICAL.json']
assert all((HERE/x).is_file() for x in checks)
assert json.loads((HERE/'SAT_FULL_PILOT.json').read_text())['checked']
freeze={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'ordered_cases':ids,'budget_seconds_per_case':600,'budget_definition':'child wall time including CNF build, solver and export; bounds solver time conservatively','proof_check_budget_seconds':60,'threads':1,'workers':1,'max_wrong_classes':1,'proof_policy':'RUP checked against reconstructed exact CNF only','scope':'supplied S/read/identity deck, no source restriction','code_sha256':{n:hashlib.sha256((HERE/n).read_bytes()).hexdigest() for n in ['model235.py','sat235.py','proof235.py','worker235.py','finalize235.py','census235.py']}}
dump('FREEZE.json',freeze)
results=[]
for i in ids:
 now=datetime.datetime.now(datetime.timezone.utc);assert (now-datetime.datetime(2026,10,29,18,11,47,tzinfo=datetime.timezone.utc)).total_seconds()<9600
 before=time.monotonic()
 try:
  proc=subprocess.run([sys.executable,str(HERE/'worker235.py'),str(i)],capture_output=True,text=True,timeout=600,env={**os.environ,'OPENBLAS_NUM_THREADS':'1','OMP_NUM_THREADS':'1','MKL_NUM_THREADS':'1','PYTHONDONTWRITEBYTECODE':'1'})
  rawpath=g/f'{i}.raw.json'
  if proc.returncode or not rawpath.is_file():raw={'status':'UNKNOWN','error':proc.stderr[-1500:] or 'missing worker output'}
  else:raw=json.loads(rawpath.read_text())
 except subprocess.TimeoutExpired:raw={'status':'TIMEOUT'}
 duration=time.monotonic()-before;case=json.loads((SRC/f'generated/case_{i}.json').read_text());dpath=g/f'{i}.domain.json';dp=json.loads(dpath.read_text()) if dpath.exists() else None
 if raw['status']=='UNSAT':
  # Separate bounded verification process; an interrupted checker earns no certification.
  vfile=g/f'{i}.validation.json'
  try:
   checkproc=subprocess.run([sys.executable,str(HERE/'verify235.py'),str(i)],capture_output=True,text=True,timeout=60,env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1','OPENBLAS_NUM_THREADS':'1','OMP_NUM_THREADS':'1','MKL_NUM_THREADS':'1'})
   valid=json.loads(vfile.read_text()) if checkproc.returncode==0 and vfile.exists() else {'status':'UNSAT_UNVERIFIED','reason':'checker failed'}
  except subprocess.TimeoutExpired:valid={'status':'UNSAT_UNVERIFIED','reason':'checker timed out'}
 else:valid=validate(case,raw)
 row={'case':i,'raw_status':raw['status'],'validation':valid,'wall_seconds':duration,'solver_seconds':raw.get('solver_seconds'),'domain_pin':dp,'error':raw.get('error')};results.append(row)
 dump('CENSUS.json',{'results':results,'completed':len(results),'expected':5,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'elapsed_seconds':time.monotonic()-start})
