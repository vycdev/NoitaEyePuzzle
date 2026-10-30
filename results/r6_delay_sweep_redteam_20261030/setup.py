"""Authenticate and copy only the pinned 632 generator closure into owned storage."""
import datetime,hashlib,json,pathlib,shutil
D=pathlib.Path(__file__).resolve().parent;G=D/'generated';L=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane9/results/r6_fixed_strength_delay_sweep_20261030');B=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/action_strength_dose_v2_20261030')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
checks=[]
for f in (B/'reused611').rglob('*'):
 if f.is_file():
  rel=f.relative_to(B);g=L/'generated'/rel;checks.append((str(rel),g.is_file() and sha(f)==sha(g)))
worker=(B/'worker621.cjs').read_text();patched=worker.replace('[632000000,...tags]','[654000000,...tags]');assert patched!=worker and patched==(L/'generated/worker621.cjs').read_text()
for p in json.loads((B/'AUTHENTICATION_PUBLIC_FIXTURE.json').read_text())['files']:
 rel=pathlib.Path(p['destination']).relative_to('results/action_strength_dose_v2_20261030/generated');f=L/'generated'/rel;checks.append((str(rel),f.is_file() and f.stat().st_size==p['bytes'] and sha(f)==p['sha256']))
assert all(ok for _,ok in checks)
for name in ('reused611','public','authenticated_fixture'):
 dst=G/name
 if not dst.exists():shutil.copytree(L/'generated'/name,dst)
shutil.copyfile(L/'generated/worker621.cjs',G/'worker621.cjs');shutil.copyfile(L/'worker.cjs',D/'generator.cjs')
for name in ('tmp','cache'): (G/name).mkdir(exist_ok=True)
res={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'PASS','source_632_closure_files':len(checks),'checks':checks,'namespace':'632000000 to 654000000, verified as sole generator text change'};(D/'SOURCE_CHECKPOINT.json').write_text(json.dumps(res,indent=2)+'\n')
