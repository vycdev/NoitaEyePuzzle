#!/usr/bin/env python3
"""Bounded process orchestration and independent receipt validation."""
import json,os,subprocess,sys,time,hashlib,datetime,select
from pathlib import Path
from model235 import HERE,SRC,canonical,key_with_pairs,replay
from sat235 import Encoder
from cp275 import build

g=HERE/'generated';env={**os.environ,'OPENBLAS_NUM_THREADS':'1','OMP_NUM_THREADS':'1','MKL_NUM_THREADS':'1','PYTHONDONTWRITEBYTECODE':'1','TMPDIR':str(g)}
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def process(case,backend,limit=900):
 rawpath=g/f'{case}_{backend}.raw.json'
 if rawpath.exists():raise ValueError('duplicate output')
 p=subprocess.Popen([sys.executable,str(HERE/'worker275.py'),str(case),backend],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 t=time.monotonic()
 try:
  ready,_,_=select.select([p.stdout],[],[],120)
  if not ready:raise TimeoutError('model build exceeded 120 seconds')
  head=p.stdout.readline();meta=json.loads(head);rest,err=p.communicate(timeout=limit)
  if p.returncode!=0: return {'status':'ERROR','reason':err[-1000:],'meta':meta}
  raw=json.loads(rawpath.read_text());return {'status':'COMPLETE','meta':meta,'raw':raw,'wall_seconds':time.monotonic()-t}
 except subprocess.TimeoutExpired:
  p.kill();p.communicate();return {'status':'TIMEOUT','meta':meta,'wall_seconds':time.monotonic()-t}
 except Exception as e:
  p.kill();p.communicate();return {'status':'ERROR','reason':str(e),'wall_seconds':time.monotonic()-t}
 except BaseException:
  p.kill();p.communicate();raise
def audit(case,backend,receipt,check_limit=60):
 if not isinstance(receipt,dict):return {'status':'ERROR','reason':'missing receipt'}
 if receipt.get('status')=='TIMEOUT':return {'status':'UNKNOWN','reason':'timeout'}
 if receipt.get('status')!='COMPLETE':return {'status':'ERROR','reason':'worker failure'}
 try:
  c=json.loads((SRC/f'generated/case_{case}.json').read_text());meta=receipt['meta'];raw=receipt['raw'];path=g/f'{case}_{backend}.model' if backend=='cp' else g/f'{case}_{backend}.cnf'
  if digest(path)!=meta['sha256'] or raw['model_sha256']!=meta['sha256']:raise ValueError('model digest mismatch')
  if backend=='cp':
   m,dom,idx,_=build(c['key'],c['ciphertext'],[c['truth']]);from ortools.sat.python import cp_model;m.add_decision_strategy(idx,cp_model.CHOOSE_FIRST,cp_model.SELECT_MAX_VALUE);expected=hashlib.sha256(str(m.proto).encode()).hexdigest()
  else:
   e=Encoder(c['key'],c['ciphertext'],[c['truth']]);tmp=g/f'{case}_{backend}.audit.cnf';expected=e.export(tmp)['sha256']
  domains=dom if backend=='cp' else e.dom
  if expected!=meta['sha256'] or [len(x) for x in domains]!=meta['domain_sizes']:raise ValueError('model differs from reconstruction')
  status=raw['status']
  if status in ('OPTIMAL','FEASIBLE','SAT'):
   key=key_with_pairs(c['key'],raw['pairs']);rows=raw['plaintext']
   if replay(key,rows)!=c['ciphertext'] or canonical(rows)==canonical(c['truth']):raise ValueError('invalid physical or class witness')
   return {'status':'WITNESS','physical_replay':True,'class_differs':True}
  if status in ('UNKNOWN','TIMEOUT'):return {'status':'UNKNOWN','reason':status}
  if status in ('UNSAT','INFEASIBLE'):
   if backend=='cp':return {'status':'UNSAT_UNVERIFIED','reason':'CP-SAT supplies no proof'}
   proof=g/f'{case}_sat.proof'
   if digest(proof)!=raw['proof_sha256']:raise ValueError('proof digest mismatch')
   t=time.monotonic();p=subprocess.run([str(g/'rup235'),str(path),str(proof)],capture_output=True,text=True,timeout=check_limit)
   return {'status':'CERTIFIED_ZERO' if p.returncode==0 else 'UNSAT_UNVERIFIED','checker_seconds':time.monotonic()-t,'checker_output':(p.stdout+p.stderr)[-500:]}
  return {'status':'ERROR','reason':'unrecognized solver status'}
 except subprocess.TimeoutExpired:return {'status':'UNSAT_UNVERIFIED','reason':'proof timeout'}
 except Exception as e:return {'status':'ERROR','reason':str(e)}
