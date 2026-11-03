"""Step954 paths, immutable942 loading, clocks and conservative machine accounting."""
import os,sys,json,hashlib,datetime,time,subprocess,importlib.util
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
R=ROOT/'results/a30_queue_954_20261103';G=R/'generated/runtime'
START=datetime.datetime.fromisoformat('2026-11-03T01:34:21+00:00')
for n in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','BLIS_NUM_THREADS','NUMEXPR_NUM_THREADS']:os.environ[n]='1'
sys.dont_write_bytecode=True
for p in [R,G,G/'tmp',G/'cache',G/'books']:p.mkdir(parents=True,exist_ok=True)
os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PYTHONDONTWRITEBYTECODE='1')
def read(p):return json.loads(Path(p).read_text())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def write(p,x):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,sort_keys=True,indent=2,ensure_ascii=False)+'\n')
def used():return sum(json.loads(s)['seconds']for s in (R/'MACHINE.jsonl').read_text().splitlines())if(R/'MACHINE.jsonl').exists()else 0
def clock(stage,slot=True,**kw):
 now=datetime.datetime.now(datetime.timezone.utc);elapsed=(now-START).total_seconds();assert elapsed<12600,'AWAKE_CAP'
 row=dict(stage=stage,utc=now.isoformat(),awake_seconds=elapsed,machine_seconds=used(),**kw)
 if slot:
  b=Path('/Users/vycdev/eyeloop/longjob');row.update(slot_state=(b/'state').read_text().strip(),slot_status=subprocess.check_output(['/Users/vycdev/eyeloop/longjob_runner.sh','status'],text=True).strip(),slot_log_tail=(b/'job.log').read_text().splitlines()[-8:])
 with(R/'CLOCK.jsonl').open('a')as f:f.write(json.dumps(row,sort_keys=True)+'\n')
 print(json.dumps({k:v for k,v in row.items()if k!='slot_log_tail'}),flush=True);return row
def charge(stage,seconds,workers=1):
 row=dict(stage=stage,wall_seconds=seconds,workers=workers,seconds=seconds*workers,total_seconds=used()+seconds*workers)
 with(R/'MACHINE.jsonl').open('a')as f:f.write(json.dumps(row,sort_keys=True)+'\n')
 assert row['total_seconds']<=8400,'140_MACHINE_MINUTE_CAP'
def bootstrap():
 name='a30_speed942_common'
 if name in sys.modules:return sys.modules[name]
 p=ROOT/'scripts/a30_speed942_common.py';s=p.read_text();old="G=R/'generated'";new="G=ROOT/'results/a30_queue_954_20261103/generated/runtime'";assert s.count(old)==1
 spec=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(spec);sys.modules[name]=m
 exec(compile(s.replace(old,new),str(p),'exec'),m.__dict__);return m
def commit_push(message,paths):
 subprocess.run(['git','add','--']+paths,check=True,cwd=ROOT)
 subprocess.run([sys.executable,'scripts/check_artifact_budget.py'],check=True,cwd=ROOT)
 subprocess.run(['git','commit','-m',message],check=True,cwd=ROOT)
 for _ in range(10):
  if subprocess.run(['git','push','origin','main'],cwd=ROOT).returncode==0:
   return subprocess.check_output(['git','rev-parse','HEAD'],text=True,cwd=ROOT).strip()
  subprocess.run(['git','pull','--rebase','origin','main'],cwd=ROOT,check=True)
 raise RuntimeError('PUSH_RETRIES')
