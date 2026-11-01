"""Administrative checks only, no new science or physical/source constructions."""
import os,sys,signal,faulthandler,runpy,subprocess,json,hashlib
from pathlib import Path
from datetime import datetime,timezone
D=Path(__file__).resolve().parent; R=D.parents[1]
os.environ.update(TMPDIR=str(D/'generated/tmp'),XDG_CACHE_HOME=str(D/'generated/cache'))
for timer in (signal.ITIMER_REAL,signal.ITIMER_VIRTUAL,signal.ITIMER_PROF): signal.setitimer(timer,0)
faulthandler.enable(); print('ENTRY administrative delivery checks',flush=True)
start=datetime.fromisoformat('2026-11-01T20:52:51+00:00')
assert (datetime.now(timezone.utc)-start).total_seconds()<10800
freeze=json.loads((D/'FREEZE.json').read_text())
assert all(hashlib.sha256((D/p).read_bytes()).hexdigest()==v for p,v in freeze['sha256'].items())
changed=subprocess.check_output(['git','diff','--cached','--name-only'],cwd=R).decode().splitlines()
assert all(p.startswith('results/passive_additive_membership_20261101/') or p in ('notes/PASSIVE_ADDITIVE_MEMBERSHIP_20261101.md','notes/pending/step855_IDEAS_ROWS.md') for p in changed)
subprocess.run(['git','diff','--cached','--check'],cwd=R,check=True)
code=0
try: runpy.run_path(str(R/'scripts/check_artifact_budget.py'),run_name='__main__')
except SystemExit as exc: code=exc.code
receipt=dict(utc=datetime.now(timezone.utc).isoformat(),artifact_exit=code,whitespace_pass=True,
             only_owned_paths=True,frozen_science_unchanged=True,changed_files=len(changed),
             note_sha256=hashlib.sha256((R/'notes/PASSIVE_ADDITIVE_MEMBERSHIP_20261101.md').read_bytes()).hexdigest(),
             pending_sha256=hashlib.sha256((R/'notes/pending/step855_IDEAS_ROWS.md').read_bytes()).hexdigest())
(D/'DELIVERY_CHECK.json').write_text(json.dumps(receipt,sort_keys=True,indent=2)+'\n')
assert code==0
