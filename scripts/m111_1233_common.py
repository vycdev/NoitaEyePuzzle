"""MARATHON111 task-local puzzle research utilities; imports open no inputs."""
import os, sys
sys.dont_write_bytecode=True
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
G=ROOT/'generated/m111_1233'; R=ROOT/'results/marathon111_1233_20261109'
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'):
    os.environ[k]='1'
for k in ('TMPDIR','TEMP','TMP'):os.environ[k]=str(G/'tmp')
os.environ['XDG_CACHE_HOME']=str(G/'cache');os.environ['PYTHONDONTWRITEBYTECODE']='1'
import collections, datetime as dt, hashlib, html, itertools, json, math, random, re, shutil, subprocess, time, unicodedata
START=dt.datetime.fromisoformat('2026-11-09T19:05:10+00:00')
END=START+dt.timedelta(hours=4)
PY='/Users/vycdev/eyeloop/venv/bin/python'
ABC='abcdefghijklmnopqrstuvwxyz '; L=[98,102,117,101,136,123,118,119,113]
def setup():
    for d in (R,G,G/'tmp',G/'cache',G/'books',G/'inputs',G/'answers',G/'outputs',G/'pins'):d.mkdir(parents=True,exist_ok=True)
    (G/'.gitignore').write_text('*\n!.gitignore\n')
def utc():return dt.datetime.now(dt.timezone.utc).isoformat()
def read(p):return json.loads(Path(p).read_text())
def write(p,x):
    import fcntl
    p=Path(p);data=json.dumps(x,ensure_ascii=False,indent=2,sort_keys=True)+'\n';p.parent.mkdir(parents=True,exist_ok=True)
    with (G/'tmp/checkpoint.lock').open('a')as lock:
        fcntl.flock(lock.fileno(),fcntl.LOCK_EX)
        try:
            tmp=G/'tmp'/('atomic_'+hashlib.sha256(str(p).encode()).hexdigest()+'_'+str(os.getpid()));tmp.write_text(data);os.replace(tmp,p)
        finally:fcntl.flock(lock.fileno(),fcntl.LOCK_UN)
def dump(n,x):write(R/(n+'.json'),x)
def pin(p):
    p=Path(p);s=p.read_bytes();return dict(path=str(p.relative_to(ROOT)),bytes=len(s),sha256=hashlib.sha256(s).hexdigest())
def event(n,x):
    import fcntl
    with (G/'tmp/checkpoint.lock').open('a')as lock:
        fcntl.flock(lock.fileno(),fcntl.LOCK_EX)
        try:
            with (R/(n+'.jsonl')).open('a') as f:f.write(json.dumps(x,sort_keys=True)+'\n')
        finally:fcntl.flock(lock.fileno(),fcntl.LOCK_UN)
def clock(stage):
    t=dt.datetime.now(dt.timezone.utc);elapsed=(t-START).total_seconds();event('CLOCK1233',dict(utc=t.isoformat(),stage=stage,charged_awake_seconds=elapsed));assert t<END,'FOUR_HOUR_LIMIT';return elapsed
def disk(stage,launch=True):
    n=shutil.disk_usage(ROOT).free;event('DISK1233',dict(utc=utc(),stage=stage,free_bytes=n));assert n>=(6 if launch else 3)*1024**3,'DISK_FLOOR';return n
def _checkpoint_unlocked(message):
    paths=['scripts/m111_1233*','results/marathon111_1233_20261109','generated/m111_1233/.gitignore']
    paths += [str(p.relative_to(ROOT)) for p in (ROOT/'notes/MARATHON111_20261109.md',ROOT/'notes/pending/step1233_IDEAS_ROWS.md',ROOT/'notes/REQUEST_DRAFT_1233.md') if p.exists()]
    def save(label):
        subprocess.run(['git','add','--',*paths],cwd=ROOT,check=True)
        subprocess.run([PY,'-B','scripts/check_artifact_budget.py'],cwd=ROOT,check=True)
        if subprocess.run(['git','diff','--cached','--quiet'],cwd=ROOT).returncode:
            subprocess.run(['git','commit','-m','MARATHON111 step1233: '+label],cwd=ROOT,check=True)
    save(message)
    for attempt in range(12):
        p=subprocess.run(['git','push','origin','HEAD:main'],cwd=ROOT)
        if p.returncode==0:return
        for retry in range(12):
            save('preserve owned monitor streams before rebase')
            pull=subprocess.run(['git','pull','--rebase','origin','main'],cwd=ROOT,capture_output=True,text=True)
            if pull.returncode==0:
                print(pull.stdout,pull.stderr,end='',flush=True);break
            if 'unstaged changes'in pull.stderr or 'uncommitted changes'in pull.stderr:continue
            print(pull.stdout,pull.stderr,end='',flush=True);pull.check_returncode()
        else:raise RuntimeError('MONITOR_STREAM_REBASE_RETRIES')
    raise RuntimeError('PUSH_RETRY_LIMIT')
def checkpoint(message):
    import fcntl
    with (G/'tmp/checkpoint.lock').open('a')as lock:
        fcntl.flock(lock.fileno(),fcntl.LOCK_EX)
        try:_checkpoint_unlocked(message)
        finally:fcntl.flock(lock.fileno(),fcntl.LOCK_UN)
def pushed(name):
    p=R/(name+'.json');assert subprocess.check_output(['git','show','origin/main:'+str(p.relative_to(ROOT))])==p.read_bytes(),'FREEZE_NOT_PUSHED'
def norm(s):return re.sub('[^a-z0-9]+',' ',unicodedata.normalize('NFKD',html.unescape(s).lower().replace('w','v')).encode('ascii','ignore').decode()).strip()
def pattern(s):
    d={};return tuple(d.setdefault(x,len(d)) for x in s)
def gitbytes(commit,path):return subprocess.check_output(['git','show',commit+':'+path])
