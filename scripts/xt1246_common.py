"""Task-owned clock, exact committed reservations and receipts for EXTRATIES."""
from pathlib import Path
import datetime, hashlib, json, os, re, subprocess, time, unicodedata
ROOT=Path(__file__).resolve().parents[1]
G=ROOT/'generated/xt1246';R=ROOT/'results/extraties_1246_20261110'
START=datetime.datetime.fromisoformat('2026-11-10T07:38:15+00:00')
for d in (G,R,G/'tmp',G/'cache',G/'books',G/'pins',G/'inputs',G/'outputs',G/'evaluator'):d.mkdir(parents=True,exist_ok=True)
for k in ('TMPDIR','TMP','TEMP'):os.environ[k]=str(G/'tmp')
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','VECLIB_MAXIMUM_THREADS'):os.environ[k]='1'
os.environ['PYTHONPYCACHEPREFIX']=str(G/'cache')
def utc():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def dump(n,x):
 p=R/(n if n.endswith('.json')else n+'.json');p.write_text(json.dumps(x,indent=2,ensure_ascii=False)+'\n');return p
def load(p):return json.loads(Path(p).read_text())
def pin(p):
 p=Path(p);b=p.read_bytes();return dict(path=str(p.relative_to(ROOT))if p.is_relative_to(ROOT)else str(p),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def clock(stage,**kw):
 s=os.statvfs(ROOT);x=dict(utc=utc(),stage=stage,charged_awake_seconds=(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds(),free_bytes=s.f_bavail*s.f_frsize,clock='UTC elapsed charged; owner says Mac never sleeps',**kw)
 with (R/'CLOCK1246.jsonl').open('a')as f:f.write(json.dumps(x)+'\n')
 print(json.dumps(x),flush=True)
 assert x['free_bytes']>=6*1024**3,'DISK_FLOOR_6GIB'
 assert x['charged_awake_seconds']<14400,'FOUR_HOUR_LIMIT'
 return x
def git(*args):return subprocess.check_output(['git',*args],cwd=ROOT)
def norm(s):return ' '.join(unicodedata.normalize('NFKC',s).casefold().replace('_',' ').split())
def audit():
 head=git('rev-parse','origin/main').decode().strip();names=git('ls-tree','-r','--name-only',head,'results').decode().splitlines()
 ids=set();titles=set();numeric=set();files=[]
 def walk(x,k=''):
  if isinstance(x,dict):
   for a,b in x.items():walk(b,a)
  elif isinstance(x,list):
   for v in x:walk(v,k)
  elif type(x)==int and 0<x<100000:numeric.add(x)
  elif isinstance(x,str):
   if re.search('title|work_name|^work$',k,re.I):titles.add(norm(x))
   numeric.update(int(v)for v in re.findall(r'(?<![\w])(?:PG[:_ -]?)?(\d{1,6})(?![\w])',x,re.I))
   numeric.update(int(v)for v in re.findall(r'gutenberg.org/(?:cache/epub/|ebooks/|files/)(\d+)',x))
   if x.startswith('WS:'):ids.add(norm(re.sub(r'^fi:','',x[3:],flags=re.I)))
   from urllib.parse import unquote
   ids.update(norm(unquote(v))for v in re.findall(r'fi.wikisource.org/wiki/([^\s"<>]+)',x))
 for p in names:
  if not re.search('SOURCES|RESERVATIONS',Path(p).name,re.I)or p.startswith(str(R.relative_to(ROOT))+'/'):continue
  b=git('show',head+':'+p)
  try:walk(json.loads(b))
  except (ValueError,UnicodeDecodeError):walk(b.decode(errors='replace'))
  files.append(dict(path=p,bytes=len(b),sha256=hashlib.sha256(b).hexdigest()))
 a=dict(utc=utc(),origin=head,files=files,numeric=sorted(numeric),titles=sorted(titles),wikisource_ids=sorted(ids),rule='Whole numeric tokens and whole normalized WS IDs/titles in exact committed SOURCES/RESERVATIONS blobs; includes newest1244/1245 if committed. No scratch or filesystem result traversal.')
 (G/'reservation_union.json').write_text(json.dumps(a,ensure_ascii=False));dump('RESERVATION_AUDIT1246',dict(utc=a['utc'],origin=head,file_count=len(files),numeric_count=len(numeric),title_count=len(titles),ws_count=len(ids),files=files))
 return a
def checkpoint(message):
 clock('checkpoint',message=message)
 paths=[str(p.relative_to(ROOT))for p in (ROOT/'scripts').glob('xt1246_*')]+['results/extraties_1246_20261110']
 paths += [p for p in ['notes/EXTRATIES_20261110.md','notes/pending/step1246_IDEAS_ROWS.md']if (ROOT/p).exists()]
 subprocess.run(['git','add','--',*paths],cwd=ROOT,check=True)
 subprocess.run(['/Users/vycdev/eyeloop/venv/bin/python','scripts/check_artifact_budget.py'],cwd=ROOT,check=True)
 subprocess.run(['git','diff','--cached','--check'],cwd=ROOT,check=True)
 subprocess.run(['git','commit','-m',message],cwd=ROOT,check=True)
 for _ in range(5):
  p=subprocess.run(['git','push','origin','main'],cwd=ROOT)
  if p.returncode==0:return
  subprocess.run(['git','pull','--rebase','origin','main'],cwd=ROOT,check=True)
 raise RuntimeError('push failed after5normal retries')
