"""Owned accounting and receipts for the step959 audit; no Eye access on import."""
from pathlib import Path
import datetime, hashlib, json, os, subprocess, time
ROOT = Path(__file__).resolve().parents[1]
R = ROOT / 'results/eye_framing_redteam_959_20261103'
G = R / 'generated'
START = datetime.datetime.fromisoformat('2026-11-03T03:33:05+00:00')
PYTHON = '/Users/vycdev/eyeloop/venv/bin/python'
for d in [G, G/'tmp', G/'cache']: d.mkdir(parents=True, exist_ok=True)
for k in ['TMPDIR', 'TMP', 'TEMP']: os.environ[k] = str(G/'tmp')
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS']: os.environ[k]='1'
os.environ['PYTHONDONTWRITEBYTECODE']='1'
os.environ['XDG_CACHE_HOME']=str(G/'cache')
def utc(): return datetime.datetime.now(datetime.timezone.utc).isoformat()
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def digest(x): return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def read(p): return json.loads(Path(p).read_text())
def write(p,x):
    p=Path(p); p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(x,indent=2,sort_keys=True)+'\n')
def machine_seconds():
    p=R/'MACHINE.jsonl'
    return sum(json.loads(x)['seconds']for x in p.read_text().splitlines())if p.exists()else 0
def charge(name,seconds):
    with (R/'MACHINE.jsonl').open('a')as f: f.write(json.dumps(dict(name=name,seconds=seconds,utc=utc()))+'\n')
    assert machine_seconds()<=7800, 'MACHINE_CAP'
def clock(stage,**kw):
    elapsed=(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds()
    row=dict(stage=stage,utc=utc(),awake_seconds=elapsed,machine_seconds=machine_seconds(),**kw)
    with (R/'CLOCK.jsonl').open('a')as f:f.write(json.dumps(row)+'\n')
    assert elapsed<=12600,'AWAKE_CAP'
    return row
def pushed(path):
    a=subprocess.check_output(['git','hash-object',str(path)],cwd=ROOT,text=True).strip()
    b=subprocess.check_output(['git','rev-parse','origin/main:'+str(Path(path).relative_to(ROOT))],cwd=ROOT,text=True).strip()
    assert a==b,('FREEZE_NOT_PUSHED',str(path));return b
