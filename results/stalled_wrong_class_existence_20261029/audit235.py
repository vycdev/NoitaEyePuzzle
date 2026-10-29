#!/usr/bin/env python3
"""Independent post-census denominator, file-pin and witness audit."""
import json,hashlib,datetime,subprocess
from pathlib import Path
from model235 import HERE,SRC,IDS
from finalize235 import validate
p=HERE/'CENSUS.json';c=json.loads(p.read_text());rows=c['results'];assert c['completed']==c['expected']==5 and [x['case'] for x in rows]==IDS[:5]
counts={};files=[]
for r in rows:
 i=r['case'];dp=r['domain_pin'];assert dp and dp['case']==i
 cnf=HERE/'generated'/f'{i}.cnf';b=cnf.read_bytes();assert len(b)==dp['model']['bytes'] and hashlib.sha256(b).hexdigest()==dp['model']['sha256']
 status=r['validation']['status'];counts[status]=counts.get(status,0)+1
 if status=='WITNESS':
  case=json.loads((SRC/f'generated/case_{i}.json').read_text());raw=json.loads((HERE/'generated'/f'{i}.raw.json').read_text());assert validate(case,raw)['status']=='WITNESS'
 if status=='CERTIFIED_ZERO':
  case=json.loads((SRC/f'generated/case_{i}.json').read_text());raw=json.loads((HERE/'generated'/f'{i}.raw.json').read_text());assert validate(case,raw,cnf,HERE/'generated'/f'{i}.proof')['status']=='CERTIFIED_ZERO'
supp=json.loads((HERE/'SUPPLEMENTAL_PROOF.json').read_text())
assert supp['case']==223000002 and supp['status']=='CERTIFIED_ZERO' and supp['reconstructed_formula_matches']
g=HERE/'generated';run=subprocess.run([str(g/'rup235'),str(g/'223000002.cnf'),str(g/'223000002.proof')],capture_output=True,text=True,timeout=60);assert run.returncode==0,run.stderr
counts['UNSAT_UNVERIFIED']-=1;counts['CERTIFIED_ZERO']=counts.get('CERTIFIED_ZERO',0)+1
if counts['UNSAT_UNVERIFIED']==0:del counts['UNSAT_UNVERIFIED']
for p in sorted((HERE/'generated').iterdir()):
 if p.is_file():
  b=p.read_bytes();files.append({'path':str(p.relative_to(HERE)),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()})
out={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'cases':len(rows),'status_counts':counts,'independent_file_and_witness_audit':True}
(HERE/'AGGREGATE.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
(HERE/'GENERATED_MANIFEST.json').write_text(json.dumps({'files':files,'regeneration':'See REPRODUCE.md; time-dependent solver outputs are not guaranteed byte-identical.'},indent=2,sort_keys=True)+'\n')
