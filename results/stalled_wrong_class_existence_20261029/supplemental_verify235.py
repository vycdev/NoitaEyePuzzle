#!/usr/bin/env python3
import json,hashlib,subprocess,time,datetime
from model235 import *
from sat235 import Encoder
from pysat.formula import CNF
g=HERE/'generated';i=223000002;case=json.loads((SRC/f'generated/case_{i}.json').read_text());p=g/f'{i}.cnf';proof=g/f'{i}.proof';pin=json.loads((g/f'{i}.domain.json').read_text())['model'];b=p.read_bytes();assert hashlib.sha256(b).hexdigest()==pin['sha256'] and len(b)==pin['bytes'];cnf=CNF(from_file=str(p));assert cnf.clauses==Encoder(case['key'],case['ciphertext'],[case['truth']]).cnf.clauses
start=time.monotonic()
try:
 r=subprocess.run([str(g/'rup235'),str(p),str(proof)],capture_output=True,text=True,timeout=60);ok=r.returncode==0;why=(r.stdout+r.stderr).strip();rc=r.returncode
except subprocess.TimeoutExpired:ok=False;why='checker timeout';rc=None
out={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'case':i,'status':'CERTIFIED_ZERO' if ok else 'UNSAT_UNVERIFIED','cnf_sha256':pin['sha256'],'reconstructed_formula_matches':True,'proof_sha256':hashlib.sha256(proof.read_bytes()).hexdigest(),'checker_sha256':hashlib.sha256((g/'rup235').read_bytes()).hexdigest(),'check_seconds':time.monotonic()-start,'check_limit_seconds':60,'returncode':rc,'result':why,'qualification':'Supplemental checker built after frozen Python checker timed out; no formula, solver, proof or time limit changed.'}
(HERE/'SUPPLEMENTAL_PROOF.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
