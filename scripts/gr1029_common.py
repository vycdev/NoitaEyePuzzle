"""Owned, serial Noita puzzle experiments; historical artifacts are read-only."""
from pathlib import Path
import os, sys, json, hashlib, datetime as dt, time, subprocess, re, random
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[1]
R=ROOT/'results/grow2_1029_20261104'; G=R/'generated'
START=dt.datetime.fromisoformat('2026-11-04T20:43:29+00:00')
LANE3=ROOT.with_name('NoitaEyePuzzle-lane3')
H19=LANE3/'results/hybrid_naming_1019_20261104'
H13=LANE3/'results/language_naming_1013_20261104'
H23=ROOT/'results/redteam_hybrid_1023_20261104'
PY='/Users/vycdev/eyeloop/venv/bin/python'
for d in ['tmp','cache','inputs','outputs','answers','books','models']:(G/d).mkdir(parents=True,exist_ok=True)
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','UV_THREADPOOL_SIZE']:os.environ[k]='1'
os.environ.update(TMPDIR=str(G/'tmp'),TEMP=str(G/'tmp'),TMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PYTHONDONTWRITEBYTECODE='1')
L=[98,102,117,101,136,123,118,119,113]
SHAPE=[24,24,24,5,9,5,20,20,20]
ALPH={27:'abcdefghijklmnopqrstuvwxyz ',30:'abcdefghijklmnopqrstuvwxyzäöå '}
def read(p):return json.loads(Path(p).read_text())
def write(p,z):Path(p).write_text(json.dumps(z,indent=2,sort_keys=True,ensure_ascii=False,allow_nan=False)+'\n')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def pin(p):
 p=Path(p);return dict(path=str(p),bytes=p.stat().st_size,sha256=sha(p)) if p.exists() else dict(path=str(p),missing=True)
def clock(stage,**kw):
 now=dt.datetime.now(dt.timezone.utc);minutes=(now-START).total_seconds()/60
 row=dict(stage=stage,utc=now.isoformat(),charged_minutes=minutes,**kw)
 with (R/'CLOCK1029.jsonl').open('a')as f:f.write(json.dumps(row)+'\n')
 print(json.dumps(row),flush=True);assert minutes<210,'210 minute ceiling';return row
def load_owned(source,name,**replace):
 import types
 m=types.ModuleType(name);m.__file__=str(source)
 code=Path(source).read_text()
 for a,b in replace.items():code=code.replace(a,b)
 exec(compile(code,str(source),'exec'),m.__dict__);return m
def audit(tag):
 """Read committed source/reservation JSON only, never solver/truth payloads."""
 clock('audit_'+tag);ids=set();hashes=set();rows=[];fields=[];roots=[];descriptors=[]
 def walk(z,p,key=''):
  if isinstance(z,dict):
   for k,v in z.items():
    low=k.lower()
    if low in {'book','bid','book_id','gutenberg_id','pg_id','pg','ebook_id','text_id'} and str(v).isdigit():
     ids.add(int(v));descriptors.append(dict(path=p,book=int(v),field=k))
    if low.endswith('ids') and any(w in low for w in ['used','reserv','book','source','gutenberg']):
     vals=v if isinstance(v,list) else list(v) if isinstance(v,dict) else [v]
     ids.update(int(t) for t in vals if str(t).isdigit());fields.append(dict(path=p,field=k,count=len(vals),ids=[int(t) for t in vals if str(t).isdigit()]))
    walk(v,p,low)
  elif isinstance(z,list):
   for v in z:walk(v,p,key)
  elif isinstance(z,str):
   hashes.update(re.findall(r'(?<![0-9a-f])[0-9a-f]{64}(?![0-9a-f])',z))
   ids.update(map(int,re.findall(r'(?:/ebooks/|/epub/|\bpg|A27_|A30_)(\d{3,6})',z)))
 for j in range(1,16):
  root=ROOT if j==1 else ROOT.with_name('NoitaEyePuzzle-lane'+str(j))
  if not (root/'.git').exists():continue
  head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=root,text=True).strip();roots.append(dict(root=str(root),head=head))
  tracked=subprocess.check_output(['git','ls-tree','-r','--name-only',head,'results'],cwd=root,text=True).splitlines()
  paths=[p for p in tracked if p.endswith('.json') and len(Path(p).parts)==3 and re.search(r'RESERV|SOURCE|BOOK|FRESHNESS|MODELS|CORPUS|FREEZE|PINS|PROTOCOL|INPUT_SEAL|USED_IDS',Path(p).name,re.I) and not any(x in p.lower() for x in ['jl964','joint_long_964','longjob','long_job','grow2_1029_'])]
  write(G/f'metadata_allowlist_{j}_{tag}.json',dict(root=str(root),head=head,paths=paths))
  data=subprocess.check_output(['git','cat-file','--batch'],cwd=root,input=''.join(head+':'+p+'\n' for p in paths).encode());pos=0
  for p in paths:
   end=data.index(b'\n',pos);header=data[pos:end];pos=end+1
   if header.endswith(b' missing'):continue
   size=int(header.split()[-1]);raw=data[pos:pos+size];pos+=size+1
   try:z=json.loads(raw)
   except ValueError:continue
   path=str(root/p);walk(z,path);rows.append(dict(path=path,sha256=hashlib.sha256(raw).hexdigest(),bytes=size))
 inv=dict(roots=roots,files=rows,ids=sorted(ids),hashes=sorted(hashes),explicit_id_fields=fields,book_descriptors=descriptors)
 write(G/f'reservation_inventory_{tag}.json',inv)
 return inv
