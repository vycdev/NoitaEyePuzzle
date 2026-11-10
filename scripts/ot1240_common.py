"""OPENTREE step1240: bounded, task-local Noita puzzle research utilities."""
import os,sys
sys.dont_write_bytecode=True
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];G=ROOT/'generated/ot1240';R=ROOT/'results/opentree_1240_20261109'
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'):os.environ[k]='1'
for k in ('TMPDIR','TEMP','TMP'):os.environ[k]=str(G/'tmp')
os.environ['XDG_CACHE_HOME']=str(G/'cache');os.environ['PYTHONDONTWRITEBYTECODE']='1'
import collections,datetime as dt,hashlib,html,itertools,json,math,random,re,shutil,subprocess,time,unicodedata
START=dt.datetime.fromisoformat('2026-11-09T23:56:45+00:00');END=START+dt.timedelta(hours=4);PY='/Users/vycdev/eyeloop/venv/bin/python'
def utc():return dt.datetime.now(dt.timezone.utc).isoformat()
def read(p):return json.loads(Path(p).read_text())
def write(p,x):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);tmp=G/'tmp'/('atomic_'+str(os.getpid())+'_'+hashlib.sha256(str(p).encode()).hexdigest());tmp.write_text(json.dumps(x,ensure_ascii=False,sort_keys=True,indent=2)+'\n');os.replace(tmp,p)
def dump(n,x):write(R/(n+'.json'),x)
def pin(p):
 p=Path(p);v=p.read_bytes();return dict(path=str(p.relative_to(ROOT)),bytes=len(v),sha256=hashlib.sha256(v).hexdigest())
def event(n,x):
 with (R/(n+'.jsonl')).open('a')as f:f.write(json.dumps(dict(utc=utc(),**x),sort_keys=True)+'\n')
def clock(stage):
 elapsed=(dt.datetime.now(dt.timezone.utc)-START).total_seconds();event('CLOCK1240',dict(stage=stage,charged_awake_seconds=elapsed));assert elapsed<14400,'FOUR_HOUR_LIMIT';return elapsed
def disk(stage):
 free=shutil.disk_usage(ROOT).free;bulk=sum(p.stat().st_size for p in G.rglob('*')if p.is_file());event('DISK1240',dict(stage=stage,free_bytes=free,bulk_bytes=bulk));assert free>=6*1024**3,'DISK_LAUNCH_FLOOR';assert bulk<=3*1024**3,'TASK_BULK_CAP';return free
OWN=['scripts/ot1240*','results/opentree_1240_20261109','generated/ot1240/.gitignore','notes/OPENTREE_20261109.md','notes/pending/step1240_IDEAS_ROWS.md']
def checkpoint(label):
 paths=[p for p in OWN if '*'in p or (ROOT/p).exists()]
 subprocess.run(['git','add','--',*paths],check=True,cwd=ROOT);subprocess.run([PY,'-B','scripts/check_artifact_budget.py'],check=True,cwd=ROOT)
 if subprocess.run(['git','diff','--cached','--quiet'],cwd=ROOT).returncode:subprocess.run(['git','commit','-m','OPENTREE step1240: '+label],check=True,cwd=ROOT)
 for attempt in range(15):
  if subprocess.run(['git','push','origin','main'],cwd=ROOT).returncode==0:return
  subprocess.run(['git','pull','--rebase','origin','main'],check=True,cwd=ROOT)
 raise RuntimeError('PUSH_RETRY_LIMIT')
def pushed(n):
 p=R/(n+'.json');assert subprocess.check_output(['git','show','origin/main:'+str(p.relative_to(ROOT))])==p.read_bytes(),'FREEZE_NOT_PUSHED'
def norm(s):return re.sub('[^a-z0-9]+',' ',unicodedata.normalize('NFKD',html.unescape(s).lower()).encode('ascii','ignore').decode()).strip()
