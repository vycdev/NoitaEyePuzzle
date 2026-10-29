"""Saved-only diagnostic for the step 140 D66 implementation and profiles."""
import json,sys,math,hashlib
from pathlib import Path
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P));import onset
T=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/tc_lag_profile_20261029')
sys.path.insert(0,str(T));import shape
p=T/'generated/saved_shape_scores.jsonl'
expected=next(x for x in json.loads((T/'GENERATED_MANIFEST.json').read_text())['files'] if Path(x['path']).name==p.name)
b=p.read_bytes();assert len(b)==expected['bytes'] and hashlib.sha256(b).hexdigest()==expected['sha256']
rows=[json.loads(x) for x in b.splitlines() if json.loads(x)['id']=='TB3'][:8];assert len(rows)==8
f=shape.fixtures();old=json.loads((T/'HAND_FIXTURE.json').read_text());assert f==old
for q in rows:
 z=shape.from_lags(q['lag_counts'],q['opportunities'])
 for k in ('shape','R_early','R_flat'):
  assert (z[k] is None and q[k] is None) or abs(z[k]-q[k])<1e-9,(q['trial'],k)
 assert z['counts']==q['bins'][:4]
print(json.dumps({'status':'PASS_DIAGNOSTIC_ONLY','fixtures':True,'saved_TB3_profiles':len(rows),'source_sha256':hashlib.sha256(b).hexdigest()},indent=2))
