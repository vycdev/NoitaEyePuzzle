"""LETTERPHASE owned puzzle research; import never opens actual Eye text."""
import os,sys
sys.dont_write_bytecode=True
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];G=ROOT/'generated/lp1180';R=ROOT/'results/letterphase_1180_20261107'
for p in (G,R,*[G/x for x in ('tmp','cache','logs','books','inputs','answers','outputs')]):p.mkdir(parents=True,exist_ok=True)
(G/'.gitignore').write_text('*\n')
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PYTHONDONTWRITEBYTECODE='1',PIP_CACHE_DIR=str(G/'cache/pip'))
import ast,collections,datetime as dt,functools,hashlib,itertools,json,math,random,re,subprocess,time,statistics
from functools import lru_cache
PY='/Users/vycdev/eyeloop/venv/bin/python';START=dt.datetime.fromisoformat('2026-11-07T17:18:50+00:00');DEADLINE=START+dt.timedelta(seconds=12600)
L=[98,102,117,101,136,123,118,119,113];ABC='abcdefghijklmnopqrstuvwxyz ';ALIGN=[54,57,60,50,52,54,56,58,60];MASK=[True]*24+[False]*4+[True]*4+[False]*4+[True]*13
TREE=[(i,j,24 if j<3 else 2 if i<3 else 20 if i>=6 else 9 if i in (4,6,7,8) and j in (4,6,7,8) else 5) for i,j in itertools.combinations(range(9),2)]
COPIES=[(i,54+3*i,j,54+3*j,34) for i,j in itertools.combinations(range(3),2)]+[(i,50+2*(i-3),j,50+2*(j-3),34) for i,j in itertools.combinations(range(3,9),2)]
SHA='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f'
def read(p):return json.loads(Path(p).read_text())
def write(p,x):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n')
def pin(p):
 p=Path(p);p=p if p.is_absolute() else ROOT/p
 return dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
def defs(p,names,ns):
 nodes=[n for n in ast.parse(Path(p).read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in names];assert {n.name for n in nodes}==set(names);exec(compile(ast.Module(body=nodes,type_ignores=[]),str(p),'exec'),ns)
defs(ROOT/'scripts/sd1151_common.py',{'union_geometry'},globals())
DESIGNS={'BEATTY17':17,'COSTAS19':19,'STERN17':17,'PROUHET13':13}
defs(ROOT/'scripts/m101_1175_models.py',{'permutation','independent_permutation','fractions','prefix','random_packet','naming_draw'},globals())
defs(ROOT/'scripts/m97_1149_models.py',{'chart'},globals())
ALL=(1<<83)-1
defs(ROOT/'scripts/m101_1175_decoder.py',{'matching'},globals())
def clock(stage,**kw):
 now=dt.datetime.now(dt.timezone.utc);r=dict(stage=stage,utc=now.isoformat(),awake_seconds=(now-START).total_seconds(),**kw)
 with (R/'CLOCK1180.jsonl').open('a') as f:f.write(json.dumps(r,sort_keys=True)+'\n')
 print(json.dumps(r),flush=True);assert now<DEADLINE;return r

def child(script,args,cap,tag,memory=6*1024**3):
 clock('child_before',tag=tag,cap=cap);assert (DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()>cap+20
 for i in range(2):
  suffix=i
  while (G/f'logs/{tag}_{suffix}.log').exists():suffix+=1
  lp=G/f'logs/{tag}_{suffix}.log';rp=G/f'logs/{tag}_{suffix}.monitor.json'
  with lp.open('w') as f:p=subprocess.run([PY,str(ROOT/'scripts/m101_1175_limit.py'),'--cap',str(cap),'--memory',str(memory),'--mode','libproc','--receipt',str(rp),'--',str(ROOT/script),*map(str,args)],stdout=f,stderr=subprocess.STDOUT)
  row=read(rp)|dict(tag=tag,attempt=i,log=pin(lp),supervisor_returncode=p.returncode)
  with (R/'CHILDREN1180.jsonl').open('a') as f:f.write(json.dumps(row,sort_keys=True)+'\n')
  if row['reason']!='MONITOR_FAULT':return row
 raise RuntimeError('Own-child libproc memory monitor failed twice')
def call(spec,cap,tag):
 ip=G/f'inputs/{tag}.json';op=G/f'outputs/{tag}.json';assert not op.exists(),tag
 write(ip,spec|dict(seconds=cap-2));m=child('scripts/lp1180_driver.py',[ip,op],cap,tag)
 seal=dict(input=pin(ip),output=pin(op) if op.exists() else None,monitor=m,utc=dt.datetime.now(dt.timezone.utc).isoformat(),sealed_before_grading=True);write(R/f'SEAL_{tag}.json',seal)
 o=read(op) if op.exists() and m['reason']=='EXIT' else dict(status='CAPPED')
 return {k:o.get(k) for k in ('status','seconds','solved_horizon','first_death_cell','first_death_bracket','exact_reencryption','nodes','prefix_nodes')}|dict(output=seal['output'],monitor=m)
def checkpoint(label):
 paths=[str(p.relative_to(ROOT)) for p in (ROOT/'scripts').glob('lp1180_*')]+[str(R.relative_to(ROOT)),'notes/LETTERPHASE_20261107.md','notes/IDEAS.md','README.md','data/research-map.json','research-map.html']
 paths+=subprocess.check_output(['git','ls-files','notes/pending/*_IDEAS_ROWS.md'],text=True).splitlines()
 paths=[p for p in paths if (ROOT/p).exists() or subprocess.check_output(['git','ls-files','--',p],text=True).strip()]
 subprocess.run(['git','add','-A','--',*paths],check=True);subprocess.run([PY,'scripts/check_artifact_budget.py'],check=True);subprocess.run(['git','diff','--cached','--check'],check=True)
 if subprocess.run(['git','diff','--cached','--quiet']).returncode==0:return
 subprocess.run(['git','-c','pack.threads=1','commit','-m','LETTERPHASE1180: '+label],check=True)
 for _ in range(20):
  if subprocess.run(['git','-c','pack.threads=1','push','origin','main']).returncode==0:return
  subprocess.run(['git','-c','pack.threads=1','pull','--rebase','origin','main'],check=True)
 raise RuntimeError('Push retry limit')
def fold():
 subprocess.run(['git','fetch','origin','main'],check=True)
 paths=subprocess.check_output(['git','ls-tree','-r','--name-only','origin/main','notes/pending'],text=True).splitlines()
 for p in paths:
  if p.endswith('_IDEAS_ROWS.md') and not (ROOT/p).exists():
   (ROOT/p).parent.mkdir(exist_ok=True);(ROOT/p).write_bytes(subprocess.check_output(['git','show','origin/main:'+p]))
 ledger=ROOT/'notes/IDEAS.md';body=ledger.read_bytes();rows=[]
 for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
  raw=p.read_bytes();info=pin(p);marker=f'\n\n<!-- FOLDED1180 {p.name} {info["sha256"]} -->\n'.encode()
  if marker not in body:body+=marker+raw+b'\n'
  assert body[body.index(marker)+len(marker):][:len(raw)]==raw;rows.append(info);p.unlink()
 ledger.write_bytes(body)
 with (R/'FOLDS1180.jsonl').open('a') as f:f.write(json.dumps(dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),files=rows,requested={n:any(Path(p).name==n for p in paths) for n in ('step1178_IDEAS_ROWS.md','step1179_IDEAS_ROWS.md')}))+'\n')
def mapchecks():
 subprocess.run([PY,'scripts/build_research_map.py'],check=True);subprocess.run(['node','tests/test_research_map.cjs'],check=True)
if __name__=='__main__':checkpoint(sys.argv[1])
