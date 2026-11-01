print('788_FINALIZE_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common788 import *
checkpoint('delivery_finalize_before')
workers={tag:read(G/(tag+'.watch.json'))for tag in ['worker0b','worker1b']};assert all(w['exit']==0 and not w['capped']and not w['stalled']for w in workers.values());write(D/'WORKER_CLOSEOUT.json',dict(all_persistent_own_workers_stopped=True,workers=workers,no_other_process_touched=True,elapsed_awake_s=elapsed()))
assert read(D/'VALIDATION.json')['passed']and read(D/'EMPTY_REBUILD.json')['passed']and read(D/'DELIVERY_MAP_CHECK.json')['test_research_map']
manifest=G/'manifest_closed.jsonl';count=total=0;cats=Counter()
# Closed scientific bulk and exact job receipts. Runtime heartbeats, caches,
# transient files and launcher/watch logs are explicitly outside this manifest.
excluded={'manifest_closed.jsonl','STOP'}
with manifest.open('w')as f:
 for p in sorted(G.rglob('*')):
  if not p.is_file()or p.name in excluded:continue
  rel=p.relative_to(G)
  if rel.parts[0]in ['tmp','cache']or p.suffix in ['.log','.cpu']or p.name.endswith(('.watch.json','.state.json','.identity.json')):continue
  row=dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=filehash(p));f.write(canonical(row)+'\n');count+=1;total+=row['bytes'];cats[rel.parts[0]]+=1
write(D/'GENERATED_MANIFEST.json',dict(path=str(manifest.relative_to(ROOT)),sha256=filehash(manifest),bytes=manifest.stat().st_size,closed_files=count,closed_bytes=total,groups=dict(cats),scope='Closed scientific sources/keys/packets/rows/tables/replays and job receipts. Excludes mutable runtime logs/CPU/watch/state files, temp/cache, this manifest and STOP. No old787/780 bulk copied.',regeneration='REPRODUCE.md'))
write(D/'FINAL_CODE_PINS.json',dict(files={p.name:dict(sha256=filehash(p),bytes=p.stat().st_size)for p in sorted(D.iterdir())if p.suffix in ['.py','.cjs','.cpp']},report=dict(path='notes/ARC_PARITY_20261101.md',sha256=filehash(ROOT/'notes/ARC_PARITY_20261101.md'))))
write(D/'DELIVERY_CHECKS.json',dict(science_validated=True,all_quota_cuts=[],map_build_test=True,artifact_budget='Run budget788.py --final on final staged tree; internal Git per-command flags and TTY enforced',persistent_workers_stopped=True,elapsed_awake_s=elapsed(),awake_cap_s=14400,within_cap=elapsed()<14400,commit_push='Required after this receipt; final chat reports actual result'))
checkpoint('delivery_finalize_complete');assert elapsed()<14400
