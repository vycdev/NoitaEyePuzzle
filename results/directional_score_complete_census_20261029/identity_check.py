import json,collections,hashlib,datetime
from pathlib import Path
P=Path(__file__).resolve().parent;B=Path('/Users/vycdev/code/NoitaEyePuzzle-lane13/results/continuous_directional_score_capability_20261029')
I=json.loads((B/'INPUTS.json').read_text()); ids=json.loads((P/'PILOT_IDENTITIES.json').read_text()); sp=json.loads((B/'SPLITS.json').read_text()); wanted=set(sum(ids.values(),[])); rows={}
for line in open(I['cache']['path']):
 x=json.loads(line); uid=x.get('uid') or f"{x.get('cohort')}|{x.get('trial')}"
 if uid in wanted:
  assert uid not in rows;rows[uid]={'language':x['language'],'cohort':x['cohort']}
assert set(rows)==wanted
for arm,arr in ids.items():
 assert len(arr)==len(set(arr))==64
 assert collections.Counter(rows[u]['language'] for u in arr)=={'en':32,'fi':32}
 assert all((('|TB3|' in rows[u]['cohort']) if arm=='TB3' else ('|Q4|' in rows[u]['cohort']) if arm=='Q4' else rows[u]['cohort']=='aux155|O3') for u in arr)
assert set(ids['TB3'])<=set(sp['query'])
(P/'IDENTITY_CHECK.json').write_text(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'unique_per_arm':64,'per_language':32,'membership':'pass','tb3_query_only':'pass','identities_sha256':hashlib.sha256((P/'PILOT_IDENTITIES.json').read_bytes()).hexdigest()},indent=2)+'\n')
print('All pilot memberships pass')
