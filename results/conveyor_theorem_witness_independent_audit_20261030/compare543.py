#!/usr/bin/env python3
"""Post-seal comparison of exact book curves and producer floating predictions."""
import hashlib,json
from pathlib import Path
from fractions import Fraction as F
P=Path(__file__).resolve().parent;src=P.parent/'marathon29_rising_onset_20261030';tree=P/'generated/tree1'
seal=json.loads((P/'SEAL.json').read_text())
for k,v in seal['files'].items():
    f=Path(k)
    if f.name=='CONVEYOR_THEOREM_WITNESS_INDEPENDENT_AUDIT_20261030.md': f=P/'SEALED_PROOF.md'
    assert hashlib.sha256(f.read_bytes()).hexdigest()==v
ours=json.loads((tree/'phase.json').read_text());pred=json.loads((src/'PREDICTIONS.json').read_text());cert=json.loads((src/'EXACT_PRIMARY_CERTIFICATE.json').read_text());bulk=Path(cert['rational_bulk_pin']['path']);assert hashlib.sha256(bulk.read_bytes()).hexdigest()==cert['rational_bulk_pin']['sha256'];exact=json.loads(bulk.read_text());errs=[];maxfloat=0.;exactmatches=0
for row in exact:
    v=ours[row['id']][str(row['book'])];z=[F(a)+F(b) for a,b in zip(v['unequal'],v['common'])]
    for lag,(a,b) in enumerate(zip(z,row['lag']),1):
        if a==F(b):exactmatches+=1
        else:errs.append({'id':row['id'],'book':row['book'],'lag':lag,'ours':str(a),'producer':b,'delta':float(a-F(b))})
for row in pred['rows']:
    for book in row['books']:
        v=ours[row['id']][str(book['book'])];z=[F(a)+F(b) for a,b in zip(v['unequal'],v['common'])];maxfloat=max(maxfloat,max(abs(float(a)-b) for a,b in zip(z,book['lag'][:8])))
out={'exact_matches':exactmatches,'exact_total':864,'mismatches':errs,'max_float_error':maxfloat,'producer_certificate_sha256':hashlib.sha256((src/'EXACT_PRIMARY_CERTIFICATE.json').read_bytes()).hexdigest(),'producer_rational_sha256':hashlib.sha256(bulk.read_bytes()).hexdigest(),'status':'PASS' if not errs else 'DISCREPANCY'}
(P/'COMPARISON.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(json.dumps({k:v for k,v in out.items() if k!='mismatches'},indent=2));print('mismatch samples',errs[:2])
