"""Task-owned, serial CL puzzle naming experiment IO."""
import sys
sys.dont_write_bytecode=True
import os,json,hashlib,datetime as dt,time,subprocess,random,itertools,re,math,ast
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
R=ROOT/'results/cl_naming_1047_20261105';G=R/'generated'
START=dt.datetime.fromisoformat('2026-11-05T02:41:09+00:00')
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'):os.environ[k]='1'
for d in ('tmp','cache','inputs','outputs','models','answers'):(G/d).mkdir(parents=True,exist_ok=True)
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PYTHONDONTWRITEBYTECODE='1')
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def write(p,x):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,indent=2,sort_keys=True,ensure_ascii=False,allow_nan=False)+'\n')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def pin(p):return dict(path=str(p),sha256=sha(p),bytes=Path(p).stat().st_size)
def safe(p):return not any(s in str(p).lower()for s in ('jl964','joint_long_964','longjob','long_job','/scratch/'))
def locate(p):
 p=Path(p);assert safe(p),str(p)
 if p.is_file():return p
 s=str(p);marker=next((x for x in ('/results/','/scripts/')if x in s),None)
 rel=marker.strip('/')+'/'+s.split(marker,1)[1]if marker else s
 for b in [ROOT,*[ROOT.with_name('NoitaEyePuzzle-lane'+str(i))for i in range(2,16)]]:
  q=b/rel
  if q.is_file():return q
 raise FileNotFoundError(p)
def clock(stage,**kw):
 now=dt.datetime.now(dt.timezone.utc);m=(now-START).total_seconds()/60
 x=dict(stage=stage,utc=now.isoformat(),awake_minutes=m,conservative_machine_minutes=m,workers=1,**kw)
 with(R/'CLOCK1047.jsonl').open('a')as f:f.write(json.dumps(x)+'\n')
 print(json.dumps(x),flush=True);assert m<(200 if stage.startswith('closeout')else 180),'machine budget';return x
def encode(p):
 z=[p['n'],p['a'],len(p['ct']),p['base'],p['cap'],p['limit'],p['mode'],p.get('fault',0),p.get('skip',-1)]
 for d in p['dom']:z.extend([len(d),*d])
 z+=p['q']
 for c,k in zip(p['ct'],p['cr']):z.extend([len(c),len(k),*c,*k])
 return ' '.join(map(str,z))+'\n'
def pure(path,names,extra=None):
 ns=dict(extra or {});tree=ast.parse(Path(path).read_text());nodes=[x for x in tree.body if isinstance(x,(ast.FunctionDef,ast.ClassDef))and x.name in names]
 exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),ns);return ns
from fcl1041_physical import enc,dec,brute,grade
def keyset(rows):return {(tuple(x['w']),tuple(x['q']),tuple(map(tuple,x['text'])))for x in rows if 'w'in x}
def call(name,p,arm,seed=1047300000,model=True,engine='naming',extra=()):
 ip=G/'inputs'/(name+'.in');op=G/'outputs'/(name+'.jsonl');assert not op.exists(),name
 ip.write_text(encode(p));args=[str(G/engine),str(arm),str(G/f'models/A{p["a"]}_order5.bin')if model else'-',str(seed),*map(str,extra)];began=time.monotonic()
 with ip.open()as fi,op.open('w')as fo:subprocess.run(args,stdin=fi,stdout=fo,check=True,timeout=p['cap']+30)
 rows=[json.loads(s)for s in op.read_text().splitlines()];summary=rows[-1];hits=[h for h in rows if 'w'in h]
 rec=dict(name=name,arm=arm,seed=seed,engine=engine,input=pin(ip),output=pin(op),summary=summary,wall_seconds=time.monotonic()-began)
 with(G/'CALLS1047.jsonl').open('a')as f:f.write(json.dumps(rec)+'\n')
 for h in hits:
  if p.get('fault')==3:continue # Deliberately wrong action: compare with brute oracle in controls.
  assert all(x in p['dom'][i]for i,x in enumerate(h['w']))and sorted(h['q'])==list(range(p['n']))
  assert dec(p['ct'],h['w'],h['q'],p['n'],p['a'])==h['text']and enc(h['text'],h['w'],h['q'],p['n'],p['a'])==p['ct']
  assert all(t[:len(k)]==k for t,k in zip(h['text'],p['cr']))
 return hits,rec
