#!/usr/bin/env python3
import json,collections,datetime
from pathlib import Path
R=Path(__file__).resolve().parent
repo=R.parents[1];lane=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results')
def load(p):return json.loads(p.read_text())
pins=load(R/'INPUT_MANIFEST.json'); receipt=load(repo/'results/language_prior_n9_calibration_fast_20261030/EQUALITY.json')
# Only the exact fast equality files listed by the frozen receipt and manifest.
fast=load(repo/'results/language_prior_n9_calibration_fast_20261030/GENERATED_MANIFEST.json');manifest={v['path']:v for v in fast['files']}
import hashlib
rows=[]
for e in receipt['rows']:
 stem=e['stem']; p='generated/equality/'+stem+'.tsv';m=manifest[p];f=lane/'language_prior_n9_calibration_fast_20261030'/p
 assert len(f.read_bytes())==m['bytes'] and hashlib.sha256(f.read_bytes()).hexdigest()==m['sha256']
 old=lane/'language_prior_n9_calibration_20261030/generated/solver'/f'{stem}.tsv'
 def parse(path):
  d=collections.defaultdict(dict)
  for line in path.read_text().splitlines():
   col=line.split('\t'); cell,text,num=col[:3];assert cell not in d[text];d[text][cell]=int(num)
  return dict(d)
 a,b=parse(old),parse(f); missing=sorted(a.keys()-b.keys());extra=sorted(b.keys()-a.keys());diff=[s for s in a.keys()&b.keys() if a[s]!=b[s]]
 rows.append({'stem':stem,'classes_old':len(a),'classes_fast':len(b),'missing':len(missing),'excess':len(extra),'coefficient_disagreements':len(diff),'fast_file':m})
 assert not missing and not extra and not diff
 if a:
  altered={k:dict(v) for k,v in b.items()}; key=next(iter(altered));altered[key][next(iter(altered[key]))]+=1
  assert altered!=a
  altered={k:dict(v) for k,v in b.items()};del altered[key];assert altered!=a
out={'status':'PASS_ARCHIVAL_CONSISTENCY_ONLY','rows':rows,'note':'Both files are historical outputs; this is not independent enumeration.'}
(R/'ARCHIVAL_COMPARISON.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
print(len(rows),'maps consistent; no independent enumeration')
