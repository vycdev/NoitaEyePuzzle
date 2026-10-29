import json,hashlib,os,datetime
from pathlib import Path
base=Path('/Users/vycdev/code/NoitaEyePuzzle/results/canonical_saved_card_census_20261029')
out=Path('results/cohort_v5_stability_20261029')
sha=lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
pins=json.loads((base/'INPUT_PINS.json').read_text())
selected=['tc_late_onset_20261029/generated/confirm_', 'tc_be3_redteam_20261029/generated/confirm_', 'marathon13_20261029/generated/screen_', 'tb3_fresh_shape_marginals_20261029/generated/main_']
records=[]
for x in pins:
 if any(s in x['path'] for s in selected):
  p=Path(x['path']); records.append({'path':str(p),'expected':x['sha256'],'actual':sha(p) if p.exists() else None})
man=json.loads((base/'GENERATED_MANIFEST.json').read_text())
for x in man['files']:
 if Path(x['path']).name in ('RESCORED.jsonl','ROW_INVENTORY.json','REUSE_GROUPS.json'):
  p=base/'generated'/Path(x['path']).name; records.append({'path':str(p),'expected':x['sha256'],'actual':sha(p) if p.exists() else None})
m12=Path('/Users/vycdev/code/NoitaEyePuzzle-lane4/results/marathon12_20261029')
for x in json.loads((m12/'GENERATED_MANIFEST.json').read_text())['files']:
 if Path(x['path']).name in ('confirm_packets.jsonl','confirm_scores.jsonl'):
  p=Path(x['path']);records.append({'path':str(p),'expected':x['sha256'],'actual':sha(p) if p.exists() else None})
cohorts=json.loads((base/'COHORT_INVENTORY.json').read_text())
names=['tc_late_onset|confirm|TB3|none','tc_late_onset|confirm|TB6|none','tc_be3_redteam|confirm|TB3|none','tb3_fresh_shape_marginals|fresh|TB3|none','marathon13|screen|Q4|original']
sel=[c for c in cohorts if c['cohort'] in names]
r={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'pins':records,'cohorts':[{k:v for k,v in c.items() if k!='trials'} for c in sel], 'all_pins_match':all(x['actual']==x['expected'] for x in records),'all_cohorts_present':len(sel)==5}
(out/'PRECHECK.json').write_text(json.dumps(r,indent=2)+'\n')
print(json.dumps(r,indent=2))
