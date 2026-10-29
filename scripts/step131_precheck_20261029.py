#!/usr/bin/env python3
"""Authenticate explicitly pinned historical inputs without producing synthetic draws."""
import hashlib, json, os, pathlib, datetime
root=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane2')
other=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane7/results/return_window_redteam_20261029')
out=pathlib.Path('results/return_window_altsource_20261029')
def sha(p):
 h=hashlib.sha256()
 with open(p,'rb') as f:
  for x in iter(lambda:f.read(1048576),b''):h.update(x)
 return h.hexdigest()
def audit(p, expected=None, size=None):
 p=pathlib.Path(p)
 if not p.is_file():return {'path':str(p),'status':'MISSING'}
 h=sha(p); n=p.stat().st_size
 return {'path':str(p),'bytes':n,'sha256':h,'status':'PASS' if (expected is None or expected==h) and (size is None or size==n) else 'MISMATCH'}
protocol=root/'results/b_s2_source_sweep_20261029/PROTOCOL.json'
p=json.loads(protocol.read_text()); expected=(protocol.parent/'PROTOCOL.sha256').read_text().strip().split()[0]
checks=[audit(protocol,expected)]
for x in p['pins']:
 q=pathlib.Path(x['path']); q=q if q.is_absolute() else root/q
 checks.append(audit(q,x['sha256'],x['bytes']))
for x in p['source']['books']:checks.append(audit(root/x['path'],x['sha256'],x['bytes']))
for x in json.loads((other/'PROVENANCE.json').read_text()): checks.append(audit(x['path'],x['expected'],x['bytes']))
for name in ['PROTOCOL.json','ORACLES.json','TABLES.json','PROVENANCE.json','REPRODUCE.md']:checks.append(audit(other/name))
for name in ['REPRODUCE.md','GENERATED_MANIFEST.json','b_s2_sweep_worker.cjs']:checks.append(audit(protocol.parent/name))
keys={}
for m in (8,12,16,20):
 q=root/f'results/finite_m_redteam_20261029/generated/main_m{m}.jsonl'
 with q.open() as f: x=json.loads(next(f))
 keys[f'step98_m{m}_first_scores']=sorted(x['scores'])
for name in ('finite_m_card_s2_20261029','finite_m_refine_20261029'):
 q=root/f'results/{name}/generated/main_scores.jsonl'
 with q.open() as f:x=json.loads(next(f))
 keys[name+'_first_score']=sorted(x)
receipt={'start_utc':'2026-10-29T14:19:28Z','checkpoint_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'checks':checks,'inspected_score_fields':keys,'step111_oracle_top_level_fields':sorted(json.loads((other/'ORACLES.json').read_text())),'status':'STOP INCOMPLETE','reason':'The allowed provenance names no case-level saved C6 score file; step111 ORACLES records aggregate pass only, not 16 expected C6 values. The inspected historical score schemas have no C6 field. Required saved-oracle comparisons cannot be performed from these inputs. No draws made.'}
(out/'PRECHECK.json').write_text(json.dumps(receipt,indent=2)+'\n')
print('checks',len(checks),'nonpass',sum(c['status']!='PASS' for c in checks),'status',receipt['status'])
