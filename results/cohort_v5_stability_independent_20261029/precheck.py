#!/usr/bin/env python3
"""Step 269 read-only verification of the exact input pins in the 231 receipts."""
import datetime, hashlib, json, os
from pathlib import Path
base=Path('/Users/vycdev/code/NoitaEyePuzzle-lane9/results/cohort_v5_stability_20261029')
out=Path(__file__).resolve().parent
names=['PRECHECK.json','IDENTITY_CHECK.json','ADDITIONAL_PINS.json','O3_INVENTORY.json','MANIFEST.json','DEFINITIONS.md']
receipts={n:base/n for n in names}
pre=json.loads(receipts['PRECHECK.json'].read_text()); extra=json.loads(receipts['ADDITIONAL_PINS.json'].read_text()); man=json.loads(receipts['MANIFEST.json'].read_text())
# Fixed exact paths, before input data are opened.  No dynamic directory discovery.
paths=sorted(set(str(p) for p in receipts.values()) | {x['path'] for x in pre['pins']} | {x['path'] for x in extra} | {'/Users/vycdev/code/NoitaEyePuzzle-lane15/results/canonical_saved_card_census_20261029/DEFINITIONS.md','/Users/vycdev/code/NoitaEyePuzzle-lane15/notes/TB3_FRESH_SHAPE_MARGINALS_20261029.md'})
allowpath=out/'READ_ALLOWLIST.json'
amendments=json.loads(allowpath.read_text()).get('amendments',[]) if allowpath.exists() else []
allowpath.write_text(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'paths':paths,'scope':'Exact receipt and input paths only; additional codec dependencies require prior amendment.','amendments':amendments},indent=2)+'\n')
def digest(p):
 h=hashlib.sha256()
 with open(p,'rb') as f:
  while b:=f.read(1048576): h.update(b)
 return h.hexdigest()
checks=[]
for x in pre['pins']+extra:
 p=x['path']; expected=x.get('expected',x.get('sha256')); actual=digest(p) if os.path.isfile(p) else None
 checks.append({'path':p,'expected':expected,'actual':actual,'match':actual==expected})
for name,p in receipts.items():
 target='results/cohort_v5_stability_20261029/'+name
 matches=[x for x in man['files'] if x['path']==target]
 if matches:
  expected=matches[0]['sha256']; actual=digest(p); checks.append({'path':str(p),'expected':expected,'actual':actual,'match':actual==expected})
result={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'checks':checks,'all_match':all(c['match'] for c in checks)}
(out/'PIN_CHECK.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'checks':len(checks),'all_match':result['all_match'],'failures':[c['path'] for c in checks if not c['match']]}))
