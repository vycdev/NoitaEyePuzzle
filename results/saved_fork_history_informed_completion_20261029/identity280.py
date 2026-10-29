#!/usr/bin/env python3
"""Authenticate and reconstruct the specified saved selection; no measurements."""
import json,hashlib,collections,time
from pathlib import Path
R=Path('results/saved_fork_history_informed_completion_20261029');G=R/'generated'; base=Path('/Users/vycdev/code/NoitaEyePuzzle/results/canonical_saved_card_census_20261029')
def sha(p):
 h=hashlib.sha256()
 with open(p,'rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def sem(v,sort=False):return hashlib.sha256(json.dumps(v,sort_keys=sort,separators=(',',':')).encode()).hexdigest()
manifest=json.load(open(base/'GENERATED_MANIFEST.json'))
for ent in manifest['files']:
 if ent['path'].endswith(('/ROW_INVENTORY.json','/REUSE_GROUPS.json')):
  p=Path('/Users/vycdev/code/NoitaEyePuzzle')/ent['path'];assert p.stat().st_size==ent['bytes'] and sha(p)==ent['sha256']
ref={r['uid']:r for r in json.load(open(base/'generated/ROW_INVENTORY.json'))};assert len(ref)==3200
pins=json.load(open('results/saved_lag_hump_census_20261029/SELECTION_PINS.json'));inv=json.load(open(base/'COHORT_INVENTORY.json'))
paths={Path(v['path']).parts[-3]:v['path'] for v in pins if v['role'] in ('original saved input','166 exact original saved input')}
selected=[];missing=[]
for ent in inv:
 if ent['source']=='marathon13':p=next(v['path'] for v in pins if 'marathon13_20261029/generated/'+ent['stage']+'_packets' in v['path'])
 else:p=next(v for k,v in paths.items() if k.startswith(ent['source']+'_20261029'))
 trials=set(ent['trials']);rows=[]
 for line in open(p):
  q=json.loads(line)
  if q['trial'] not in trials or q['id']!=ent['arm'] or q.get('control')!=ent['control']:continue
  uid=ent['cohort']+'|'+str(q['trial']);z=ref[uid]
  record={'uid':uid,'cohort':ent['cohort'],'trial':q['trial'],'language':q['language'],'book':q['book'],'stage':q['stage'],'producer_key_hash':q.get('key_hash'),'producer_source_hash':q.get('source_hash'),'baseline_source_hash':q.get('baseline_source_hash'),'source_trial':q.get('source_trial'),'key_trial':q.get('key_trial'),'key_semantic_sha256':sem({k:q['key'][k] for k in ('id','deck','read','actions','fast') if k in q['key']},True),'plaintext_sha256':sem(q['pt'])}
  for k in ('language','trial','stage','producer_key_hash','producer_source_hash','key_semantic_sha256','plaintext_sha256'):assert record[k]==z[k],(uid,k)
  assert record['book']['id']==z['book'];rows.append(record)
 assert len(rows)==ent['n'] and len({r['uid'] for r in rows})==ent['n'];selected.extend(rows)
assert len(selected)==3200 and {r['uid'] for r in selected}==set(ref)
for line in open(pins[-1]['path']):
 q=json.loads(line)
 if q['stage']!='main_v2' or q['id']!='TB3':continue
 selected.append({'uid':'234|main_v2|TB3|none|'+str(q['trial']),'cohort':'234|main_v2|TB3|none','trial':q['trial'],'language':q['language'],'book':q['book'],'stage':q['stage'],'producer_key_hash':q.get('key_hash'),'producer_source_hash':q.get('source_hash'),'baseline_source_hash':q.get('baseline_source_hash'),'source_trial':q.get('source_trial'),'key_trial':q.get('key_trial'),'key_semantic_sha256':sem({k:q['key'][k] for k in ('id','deck','read','actions','fast') if k in q['key']},True),'plaintext_sha256':sem(q['pt'])})
assert len(selected)==3456 and len({r['uid'] for r in selected})==3456
reuse={}
for kind in ('key_semantic_sha256','plaintext_sha256','baseline_source_hash'):
 groups=collections.defaultdict(list)
 for r in selected:
  if r[kind]:groups[r[kind]].append(r['uid'])
 reuse[kind]={k:v for k,v in groups.items() if len(v)>1}
(G/'IDENTITIES.json').write_text(json.dumps(selected,sort_keys=True,separators=(',',':'))+'\n');(G/'REUSE.json').write_text(json.dumps(reuse,sort_keys=True,separators=(',',':'))+'\n')
out={'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'original_reference_identities_exact':3200,'v2_identities_reconstructed':256,'v2_independent_row_reference':'not checked','cohorts':len(set(r['cohort'] for r in selected)),'languages':dict(collections.Counter(r['language'] for r in selected)),'reuse_group_counts':{k:len(v) for k,v in reuse.items()},'interpretation':'File authentication and identity equality do not establish independent draws or physical correctness.'}
(R/'IDENTITY_CHECKPOINT.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
