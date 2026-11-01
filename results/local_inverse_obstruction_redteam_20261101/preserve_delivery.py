"""Preserve original Git objects after scientific delivery; metadata only."""
import json,hashlib,subprocess,datetime,signal,faulthandler
from pathlib import Path
faulthandler.enable(); print('ENTRY delivery preservation',flush=True)
for t in (signal.ITIMER_REAL,signal.ITIMER_VIRTUAL,signal.ITIMER_PROF): signal.setitimer(t,0)
D=Path(__file__).resolve().parent; ROOT=D.parents[1]
def git(*args): return subprocess.check_output(['git','-c','pack.threads=1','-c','index.threads=1','-c','maintenance.auto=false','-c','gc.auto=0',*args],cwd=ROOT)
freeze='7c88a6cbce67b26965c0848d5efac09272a39e57'
delivery=git('rev-parse','HEAD').decode().strip()
assert git('show','-s','--format=%s',delivery).decode().strip()=='Verify local inverse obstruction and preserve administrative resource failure'
objects=[]
for role,commit in [('freeze',freeze),('scientific_delivery',delivery)]:
    raw=git('cat-file','commit',commit)
    objects.append(dict(role=role,commit=commit,raw_bytes=len(raw),raw_sha256=hashlib.sha256(raw).hexdigest()))
    git('update-ref','refs/research-preserved/step860-'+role,commit)
paths=git('diff-tree','--no-commit-id','--name-only','-r',delivery,'--',str(D.relative_to(ROOT)),'notes/LOCAL_INVERSE_OBSTRUCTION_REDTEAM_20261101.md').decode().splitlines()
pins=[]
for path in paths:
    blob=git('rev-parse',delivery+':'+path).decode().strip(); raw=git('cat-file','blob',blob)
    pins.append(dict(path=path,blob=blob,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()))
utc=datetime.datetime.now(datetime.timezone.utc)
result=dict(utc=utc.isoformat(),start_utc='2026-11-01T22:27:14+00:00',
 awake_seconds=(utc-datetime.datetime.fromisoformat('2026-11-01T22:27:14+00:00')).total_seconds(),
 original_objects=objects,source_pins=pins,rebase_lineage=[],
 scientific_delivery_push='SUCCESS origin main 52af8b80..0e9af3f9; no rejection or rebase',
 checks=dict(map_build='PASS 231 nodes/7 routes/67 scoped exclusions',map_tests='PASS 11/11',
             staged_artifact_budget='PASS 24 new results files/243899 bytes/largest92890',whitespace='PASS',AGENTS='UNCHANGED'),
 overall_status='USEFUL_PARTIAL_ADMINISTRATIVE_RESOURCE_RULE_VIOLATION',cadence='COMPLETED852/NEXT_DUE857 unchanged',
 conservative_inclusive_cpu=990,children='10/10 supervised children collected; all administrative calls/session handles awaited and collected',
 frozen_science_changed=False,post_outcome_repair=False,readable_eye_text=False,
 final_receipt_commit='Reported by executor after commit; a Git commit cannot contain its own hash.')
(D/'DELIVERY_GIT.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
print(json.dumps(dict(scientific_delivery=delivery,awake_seconds=result['awake_seconds'],pinned_files=len(pins)),sort_keys=True))
