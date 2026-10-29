#!/usr/bin/env python3
"""Validate a production receipt against reconstructed observation and exact CNF."""
import json,hashlib,sys
from pathlib import Path
from pysat.formula import CNF
from model235 import canonical,replay,key_with_pairs
from proof235 import check
from sat235 import Encoder

def validate(case,receipt,cnf_path=None,proof_path=None):
 if not case or not isinstance(receipt,dict):return {'status':'INVALID','reason':'missing input or receipt'}
 status=receipt.get('status')
 if status in ('TIMEOUT','UNKNOWN'):return {'status':'UNKNOWN','reason':status}
 if status=='SAT':
  try:
   key=key_with_pairs(case['key'],receipt['pairs']);rows=receipt['plaintext']
   if replay(key,rows)!=case['ciphertext'] or canonical(rows)==canonical(case['truth']):raise ValueError('ciphertext/class mismatch')
   return {'status':'WITNESS','classes_lower_bound':1,'physical_replay':True}
  except (ValueError,KeyError,AssertionError,IndexError,TypeError):return {'status':'INVALID','reason':'invalid witness'}
 if status=='UNSAT':
  if not cnf_path or not proof_path or not Path(cnf_path).is_file() or not Path(proof_path).is_file():return {'status':'UNSAT_UNVERIFIED','reason':'missing proof or CNF'}
  data=Path(cnf_path).read_bytes()
  if hashlib.sha256(data).hexdigest()!=receipt.get('cnf_sha256'):return {'status':'INVALID','reason':'CNF digest mismatch'}
  try:
   formula=CNF(from_file=str(cnf_path)); expected=Encoder(case['key'],case['ciphertext'],[case['truth']]);
   if formula.clauses != expected.cnf.clauses:return {'status':'INVALID','reason':'CNF differs from reconstructed model'}
   ok,why=check(formula.clauses,Path(proof_path).read_text().splitlines())
  except Exception as e:return {'status':'UNSAT_UNVERIFIED','reason':str(e)}
  return {'status':'CERTIFIED_ZERO' if ok else 'UNSAT_UNVERIFIED','reason':why}
 return {'status':'INVALID','reason':'unknown status'}
