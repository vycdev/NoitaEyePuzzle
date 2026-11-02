"""Final pin, budget and serialization audit; no new card computation."""
from runtime907 import *
import ast
clock('FINAL_AUDIT_BEFORE');t=time.monotonic();pins=json.loads((P/'PINS.json').read_text());checks=[]
for row in pins['frozen_copies']:
 p=Path(row.get('copy',row.get('dependency')));checks.append(dict(path=str(p),ok=sha(p)==row['sha256']))
for row in pins['key_runtime_dependencies']:
 p=Path(row['path']);checks.append(dict(path=str(p),ok=sha(p)==row['sha256']))
books=json.loads((P/'BOOKS.json').read_text())
for row in books['sources'].values():checks.append(dict(path=row['path'],ok=sha(Path(row['path']))==row['sha256']))
checks.append(dict(path='GENRES.md',ok=sha(P/'GENRES.md')==books['menu_sha256']))
for p in P.glob('*907.py'):ast.parse(p.read_text(),filename=str(p))
maximum={}
for prefix in ['pilot_','confirmation_annals_']:
 vals=[]
 for folder in G.glob(prefix+'*'):
  q=folder/'sources.jsonl'
  if folder.name.count('_')!=2 or not q.exists():continue
  vals += [json.loads(line)['null_receipt']['attempts']for line in q.open()]
 maximum[prefix]=max(vals)
# Earlier successful null draws are below the repaired greedy cut, so their
# byte-for-byte generation path is unaffected by introducing the fallback.
assert all(x<128 for x in maximum.values()),maximum
pins['final_driver_sha256']={p.name:sha(p)for p in sorted(P.glob('*907.py'))};pins['implementation_repairs']['current_driver_sha256']=pins['final_driver_sha256'];save('PINS.json',pins)
r=dict(passed=all(x['ok']for x in checks),checks=checks,earlier_null_maximum_attempts=maximum,earlier_success_paths_unchanged=True,remaining_task_cache_outside_generated=list(map(str,P.glob('__pycache__'))),recount=json.loads((P/'RECOUNT.json').read_text())['passed'],seconds=charge('final_audit',t));save('FINAL_CHECKS.json',r);assert r['passed']and r['recount']and not r['remaining_task_cache_outside_generated'];clock('FINAL_AUDIT_CHECKPOINT')
