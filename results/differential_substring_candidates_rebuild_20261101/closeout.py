"""POST-STOP ADMIN ONLY. Read pinned sources/saved receipts; no science import/replay."""
import sys,json,hashlib,subprocess,os,signal,faulthandler
from pathlib import Path
from datetime import datetime,timezone
D=Path(__file__).resolve().parent; repo=D.parents[1]
print('ENTRY859_ADMIN',flush=True); faulthandler.enable(); signal.alarm(0)
for timer in (signal.ITIMER_REAL,signal.ITIMER_VIRTUAL,signal.ITIMER_PROF): signal.setitimer(timer,0)
os.environ.update(TMPDIR=str(D/'generated/tmp'),XDG_CACHE_HOME=str(D/'generated/cache'))
def read(p): return json.loads(p.read_bytes())
def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def save(name,obj): (D/name).write_text(json.dumps(obj,sort_keys=True,separators=(',',':'))+'\n')
def utc(): return datetime.now(timezone.utc).isoformat()
frozen=read(D/'FREEZE.json')
current={name:digest(D/name)==r['sha256'] for name,r in frozen['files'].items()}
historical={name:digest(repo/name)==r['sha256'] for name,r in frozen['historical_files'].items()}
run=[json.loads(s) for s in (D/'RUNTIME.jsonl').read_text().splitlines()]
absent={name:not (D/'generated'/name).exists() for name in ('cold_a','cold_b','mutant1','mutant2','pilot_compare','main_a','main_b','main_compare')}
absent_fixed={name:not (D/name).exists() for name in ('FORECAST.json','NODE_FORECAST.json','MAIN_AUTHORIZATION.json')}
manifest=read(D/'GENERATED_MANIFEST.json')
manifest_ok=all((D/x['path']).stat().st_size==x['bytes'] and digest(D/x['path'])==x['sha256'] for x in manifest['files'])
original=subprocess.check_output(['git','cat-file','commit',frozen['raw_git_commit']],cwd=repo)
passed=all(current.values()) and all(historical.values()) and all(absent.values()) and all(absent_fixed.values()) and manifest_ok and original==(D/'ORIGINAL_COMMIT.txt').read_bytes() and len(run)==3 and all(r['collected'] for r in run) and [r['returncode'] for r in run]==[130,0,1]
save('ADMIN_AUDIT.json',dict(utc=utc(),post_stop_existing_bytes_only=True,scientific_replay=False,pass_gate=passed,frozen_sources=current,historical_856_sources=historical,unrun_storage_absent=absent,unrun_forecasts_absent=absent_fixed,manifest_matches=manifest_ok,generated_bytes=manifest['total_bytes'],original_raw_commit_matches=original==(D/'ORIGINAL_COMMIT.txt').read_bytes(),children=len(run),all_collected=all(r['collected'] for r in run)))
print(json.dumps(dict(administrative_integrity=passed,generated_bytes=manifest['total_bytes'],source_files=len(current),historical_sources=len(historical))))
assert passed
