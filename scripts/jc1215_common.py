"""Task-local puzzle receipts; no Eye payload access."""
import os, sys
from pathlib import Path
sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
G = ROOT/'generated/jc1215'
R = ROOT/'results/jobcontrast_1215_20261109'
for p in [G,R,*[G/x for x in ['tmp','cache','books','inputs','outputs','answers','logs']]]:
    p.mkdir(parents=True,exist_ok=True)
(G/'.gitignore').write_text('*\n')
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS']:
    os.environ[k]='1'
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PYTHONDONTWRITEBYTECODE='1')
import datetime as dt, hashlib, json, time, shutil, subprocess, random, re, itertools, collections, math
START=dt.datetime.fromisoformat('2026-11-09T02:03:24+00:00')
DEADLINE=START+dt.timedelta(hours=3.5)
RESERVE=1200
PY='/Users/vycdev/eyeloop/venv/bin/python'
L=[98,102,117,101,136,123,118,119,113]
ALIGN=[54,57,60,50,52,54,56,58,60]
ABC='abcdefghijklmnopqrstuvwxyz '
DONOR=Path('/Users/vycdev/code/NoitaEyePuzzle-longjob-basepre_job_1210-20261109T001807')
JOB=DONOR/'generated/m1r1210/basepre/job_production'
def utc(): return dt.datetime.now(dt.timezone.utc).isoformat()
def read(p): return json.loads(Path(p).read_text())
def write(p,x):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);q=p.with_suffix(p.suffix+'.tmp')
    with q.open('w') as f: json.dump(x,f,indent=2,sort_keys=True,allow_nan=False);f.write('\n');f.flush();os.fsync(f.fileno())
    os.replace(q,p)
def dump(n,x): write(R/(n+'.json'),x)
def pin(p):
    p=Path(p)
    assert 'eye_cached' not in str(p) and 'fixture_private' not in str(p)
    return dict(path=str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
def append(n,x):
    p=R/(n+'.json');a=read(p) if p.exists() else dict(rows=[]);a['rows'].append(x);write(p,a)
def clock(stage):
    now=dt.datetime.now(dt.timezone.utc);x=dict(utc=now.isoformat(),stage=stage,charged_awake_seconds=(now-START).total_seconds(),remaining_seconds=(DEADLINE-now).total_seconds())
    append('CLOCK1215',x);assert x['remaining_seconds']>0;return x
def disk(stage):
    x=dict(utc=utc(),stage=stage,free_bytes=shutil.disk_usage(ROOT).free,minimum_bytes=5*1024**3);append('DISK1215',x);return x['free_bytes']>=x['minimum_bytes']
def job_path():
    c=read('/Users/vycdev/eyeloop/longjob/current.json')
    return Path(c['clone'])/'generated/m1r1210/basepre/job_production' if c.get('name')=='basepre_job_1210' else JOB
def watch(force=False):
    p=R/'JOBWATCH1215.json';a=read(p) if p.exists() else dict(rows=[])
    if not force and a['rows'] and time.time()-dt.datetime.fromisoformat(a['rows'][-1]['utc']).timestamp()<590:return
    c=read('/Users/vycdev/eyeloop/longjob/current.json');s=read(job_path()/'PROGRESS.json');state=Path('/Users/vycdev/eyeloop/longjob/state').read_text().strip()
    x=dict(utc=utc(),read_only=True,current=c,state=state,phase=s['phase'],active=s['active'],completed_calls=len(s['completed']),Eye_imports=s['Eye_imports'],designs={k:dict(status=v.get('status'),gate=v.get('gate',{}).get('status'),Eye=v.get('Eye',{})) for k,v in s['designs'].items()},published_freezes=s.get('published_freezes',{}),effective_deadline=s.get('effective_deadline_utc'))
    a['rows'].append(x);write(p,a);assert disk('jobwatch');print(json.dumps({k:x[k] for k in ['utc','phase','completed_calls','Eye_imports','state']}),flush=True)
    for name,v in s['designs'].items():
        if 'rows' in v.get('Eye',{}):
            dump('JOB_EYE1215_'+name,dict(utc=utc(),result=v['Eye'],gate=v['gate'],calls={k:z for k,z in s['completed'].items() if k.startswith('eye_'+name)},foreground_Eye_bytes_opened=0))
    pub=R/'PUBLICATION1215.json'
    pp=read(pub) if pub.exists() else dict(rows=[])
    published={n for r in pp['rows'] for n in r.get('designs',[]) if r.get('returncode')==0}
    confirmed={r.get('design') for r in pp['rows'] if r.get('event')=='WORKER_PICKUP_CONFIRMED'}
    for name in published-confirmed:
        tag='eye_'+name
        if name in s.get('published_freezes',{}) and (tag in s['active'] or tag in s['completed']):
            append('PUBLICATION1215',dict(utc=utc(),event='WORKER_PICKUP_CONFIRMED',design=name,publication=s['published_freezes'][name],Eye_imports=s['Eye_imports'],Eye_call=s['completed'].get(tag,s['active'].get(tag))))
    return x
def publication():
    j=job_path();s=read(j/'PROGRESS.json')
    ready=[n for n,v in s['designs'].items() if v.get('gate',{}).get('status')=='PASS' and not (ROOT/f'results/m1red_1210_20261108/basepre/FREEZE_JOB_EYE1210_{n}.json').exists()]
    if ready:
        clock('publication');assert disk('publication')
        checkpoint('publication preflight with current contrast receipts')
        log=G/('logs/publication_'+utc().replace(':','')+'.log')
        command=[PY,'-B','scripts/jc1215_publish_ready.py']
        with log.open('w') as f: p=subprocess.run(command,stdout=f,stderr=subprocess.STDOUT,timeout=300)
        append('PUBLICATION1215',dict(utc=utc(),designs=ready,returncode=p.returncode,log=pin(log),published=[pin(ROOT/f'results/m1red_1210_20261108/basepre/FREEZE_JOB_EYE1210_{n}.json') for n in ready if (ROOT/f'results/m1red_1210_20261108/basepre/FREEZE_JOB_EYE1210_{n}.json').exists()]))
        assert p.returncode==0,log.read_text();watch(True)
    return ready
def checkpoint(label):
    paths=[str(p.relative_to(ROOT)) for p in (ROOT/'scripts').glob('jc1215_*')]+[str(R.relative_to(ROOT)),'notes/JOBCONTRAST_20261109.md','notes/pending/step1215_IDEAS_ROWS.md']
    paths=[p for p in paths if (ROOT/p).exists()]
    subprocess.run(['git','add','--',*paths],check=True)
    subprocess.run([PY,'scripts/check_artifact_budget.py'],check=True)
    subprocess.run(['git','diff','--cached','--check'],check=True)
    if subprocess.run(['git','diff','--cached','--quiet']).returncode==0:return
    subprocess.run(['git','-c','pack.threads=1','commit','-m','JOBCONTRAST1215: '+label,'--',*paths],check=True)
    for _ in range(15):
        if subprocess.run(['git','-c','pack.threads=1','push','origin','main'],timeout=60).returncode==0:return
        subprocess.run(['git','-c','pack.threads=1','pull','--rebase','origin','main'],check=True,timeout=90)
    raise RuntimeError('push retries exhausted')

# Serialize tracked receipt writes with Git. A watcher must not replace these
# files while another owned controller is checking out a rebase intermediate.
import contextlib,fcntl,functools
_receipt_fd=(G/'tmp/receipt_git.lock').open('a')
_receipt_depth=0
@contextlib.contextmanager
def receipt_lock():
    global _receipt_depth
    if _receipt_depth==0:fcntl.flock(_receipt_fd,fcntl.LOCK_EX)
    _receipt_depth+=1
    try:yield
    finally:
        _receipt_depth-=1
        if _receipt_depth==0:fcntl.flock(_receipt_fd,fcntl.LOCK_UN)
def _serialized(fn):
    @functools.wraps(fn)
    def wrapped(*a,**kw):
        with receipt_lock():return fn(*a,**kw)
    return wrapped
_write_unlocked=write
def write(p,x):
    if Path(p).is_relative_to(R):
        with receipt_lock():return _write_unlocked(p,x)
    return _write_unlocked(p,x)
for _name in ['append','clock','disk','watch','checkpoint']:
    globals()[_name]=_serialized(globals()[_name])
