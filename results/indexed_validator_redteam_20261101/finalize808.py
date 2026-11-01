import sys; print('STEP808_FINALIZE_STARTED', flush=True); import faulthandler; faulthandler.enable()
import datetime, hashlib, json, signal
from pathlib import Path
signal.alarm(0)
signal.setitimer(signal.ITIMER_REAL,0)
D=Path(__file__).resolve().parent
ROOT=D.parents[1]
seal=json.loads((D/'DESIGN_SEAL.json').read_text())
checks=[]
for pin in seal['files']:
    p=Path(pin['path']);b=p.read_bytes()
    assert len(b)==pin['bytes'] and hashlib.sha256(b).hexdigest()==pin['sha256']
    checks.append(dict(path=str(p.relative_to(ROOT)),status='UNCHANGED'))
bootstrap=hashlib.sha256((D/'boot754.py').read_bytes()).hexdigest()
assert bootstrap=='f2d7c83994c15543281d69e5360696205134c62d936f5522d860cc81da6c65d8'
manifest=[]
for p in sorted((D/'generated').rglob('*')):
    if p.is_file():
        b=p.read_bytes()
        manifest.append(dict(path=str(p.relative_to(ROOT)),bytes=len(b),sha256=hashlib.sha256(b).hexdigest()))
(D/'GENERATED_MANIFEST.json').write_text(json.dumps(dict(regeneration='See REPRODUCE.md; only metadata/interruption/delivery logs, no scientific observations.',files=manifest),sort_keys=True,indent=2)+'\n')
(D/'PRESERVATION.json').write_text(json.dumps(dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),design_seal=checks,bootstrap_sha256=bootstrap,historical807_scientific_content_access=False,scientific_cases=0,independent_empty_rebuild=False,successful_cadence=False),sort_keys=True,indent=2)+'\n')
with (D/'CHECKPOINTS.jsonl').open('a') as f:
    f.write(json.dumps(dict(stage='before_artifact_budget_and_commit',utc=datetime.datetime.now(datetime.timezone.utc).isoformat()),sort_keys=True)+'\n')
print(json.dumps(dict(sealed_files_unchanged=len(checks),generated_files=len(manifest),bootstrap_unchanged=True)),flush=True)
