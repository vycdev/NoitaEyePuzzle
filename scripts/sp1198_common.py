"""PHASEPROP puzzle experiments. Import opens no Eye packet or historical answers."""
import os, sys
sys.dont_write_bytecode=True
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];G=ROOT/'generated/sp1198';R=ROOT/'results/sibprop_1198_20261108'
for p in [G,R,*[G/x for x in ('tmp','cache','logs','books','inputs','answers','outputs')]]:p.mkdir(parents=True,exist_ok=True)
(G/'.gitignore').write_text('*\n')
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PYTHONDONTWRITEBYTECODE='1',PIP_CACHE_DIR=str(G/'cache/pip'))
import ast, collections, datetime as dt, functools, hashlib, itertools, json, math, random, re, statistics, subprocess, time
from functools import lru_cache
PY='/Users/vycdev/eyeloop/venv/bin/python';START=dt.datetime.fromisoformat('2026-11-08T10:51:48+00:00');DEADLINE=START+dt.timedelta(seconds=12600)
L=[98,102,117,101,136,123,118,119,113];ABC='abcdefghijklmnopqrstuvwxyz ';ALIGN=[54,57,60,50,52,54,56,58,60];SHA='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f'
MASK=[True]*24+[False]*4+[True]*4+[False]*4+[True]*13
TREE=[(i,j,24 if j<3 else 2 if i<3 else 20 if i>=6 else 9 if i in (4,6,7,8) and j in (4,6,7,8) else 5) for i,j in itertools.combinations(range(9),2)]
COPIES=[(i,54+3*i,j,54+3*j,34) for i,j in itertools.combinations(range(3),2)]+[(i,50+2*(i-3),j,50+2*(j-3),34) for i,j in itertools.combinations(range(3,9),2)]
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
def clock(stage,**kw):
 now=dt.datetime.now(dt.timezone.utc);r=dict(stage=stage,utc=now.isoformat(),awake_seconds=(now-START).total_seconds(),**kw)
 with (R/'CLOCK1198.jsonl').open('a') as f:f.write(json.dumps(r,sort_keys=True)+'\n')
 print(json.dumps(r),flush=True);assert now<DEADLINE;return r
def child(script,args,cap,tag,memory=6*1024**3):
 clock('child_before',tag=tag,cap=cap);assert (DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()>cap+15
 suffix=0
 while (G/f'logs/{tag}_{suffix}.log').exists():suffix+=1
 lp=G/f'logs/{tag}_{suffix}.log';rp=G/f'logs/{tag}_{suffix}.monitor.json'
 with lp.open('w') as f:p=subprocess.run([PY,str(ROOT/'scripts/ct1195_limit.py'),'--cap',str(cap),'--memory',str(memory),'--mode','libproc','--receipt',str(rp),'--',str(ROOT/script),*map(str,args)],stdout=f,stderr=subprocess.STDOUT)
 row=read(rp)|dict(tag=tag,log=pin(lp),supervisor_returncode=p.returncode)
 with (G/'CHILDREN1198.jsonl').open('a') as f:f.write(json.dumps(row,sort_keys=True)+'\n')
 return row
def checkpoint(label):
 paths=[str(p.relative_to(ROOT)) for p in (ROOT/'scripts').glob('sp1198_*')]+[str(R.relative_to(ROOT)),'notes/SIBPROP_20261108.md','notes/IDEAS.md','README.md','data/research-map.json','research-map.html']
 paths+=subprocess.check_output(['git','ls-files','notes/pending/*_IDEAS_ROWS.md'],text=True).splitlines()
 paths=[p for p in paths if (ROOT/p).exists() or subprocess.check_output(['git','ls-files','--',p],text=True).strip()]
 subprocess.run(['git','add','-A','--',*paths],check=True);subprocess.run([PY,'scripts/check_artifact_budget.py'],check=True);subprocess.run(['git','diff','--cached','--check'],check=True)
 if subprocess.run(['git','diff','--cached','--quiet']).returncode==0:return
 subprocess.run(['git','-c','pack.threads=1','commit','--quiet','-m','SIBPROP1198: '+label],check=True)
 for _ in range(20):
  if subprocess.run(['git','-c','pack.threads=1','push','origin','main']).returncode==0:return
  subprocess.run(['git','-c','pack.threads=1','pull','--rebase','origin','main'],check=True)
 raise RuntimeError('Push retry limit')
def fold():
 subprocess.run(['git','-c','pack.threads=1','fetch','origin','main'],check=True)
 paths=subprocess.check_output(['git','ls-tree','-r','--name-only','origin/main','notes/pending'],text=True).splitlines()
 for p in paths:
  if p.endswith('_IDEAS_ROWS.md') and not (ROOT/p).exists():
   (ROOT/p).parent.mkdir(exist_ok=True);(ROOT/p).write_bytes(subprocess.check_output(['git','show','origin/main:'+p]))
 ledger=ROOT/'notes/IDEAS.md';body=ledger.read_bytes();rows=[]
 for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
  raw=p.read_bytes();info=pin(p);marker=f'\n\n<!-- FOLDED1198 {p.name} {info["sha256"]} -->\n'.encode()
  if marker not in body:body+=marker+raw+b'\n<!-- END_FOLDED1198 -->\n'
  assert body[body.index(marker)+len(marker):][:len(raw)]==raw;rows.append(info);p.unlink()
 ledger.write_bytes(body)
 with (R/'FOLDS1198.jsonl').open('a') as f:f.write(json.dumps(dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),files=rows,requested={n:any(Path(p).name==n for p in paths) for n in ('step1189_IDEAS_ROWS.md','step1190_IDEAS_ROWS.md')}))+'\n')
def mapchecks():
 subprocess.run([PY,'scripts/build_research_map.py'],check=True);subprocess.run(['node','tests/test_research_map.cjs'],check=True)
def bank_certificate(m,ct):
 if m['kind']!=1:return None
 B=set(m['bank']);reach=B;forbidden=[]
 for d in range(1,max(map(len,ct),default=0)):
  reach={m['actions'][v][x] for x in reach for v in (0,1)}
  if not B&reach:forbidden.append(d)
 offset=0;best=None
 for b,row in enumerate(ct):
  for d in forbidden:
   for t in range(d,len(row)):
    if row[t]==row[t-d] and (best is None or offset+t+1<best['prefix_upper']):best=dict(body=b,earlier=t-d,later=t,lag=d,glyph=row[t],prefix_upper=offset+t+1,proof='Public binary-action readbank union at thislag is disjoint from the readbank; equality is impossible for every naming,h,text.')
  offset+=len(row)
 return best
def call(spec,cap,tag):
 ip=G/f'inputs/{tag}.json';op=G/f'outputs/{tag}.json';sp=G/f'seals/SEAL_{tag}.json'
 cached=sp.exists()
 if cached:
  sealed=read(sp);assert read(ip)==(spec|dict(seconds=max(.05,cap-.6)));assert pin(ip)==sealed['input'];assert not sealed['output'] or pin(op)==sealed['output']
  mon=sealed['monitor']
 else:
  assert not op.exists(),tag
 if not cached:
  write(ip,spec|dict(seconds=max(.05,cap-.6)));mon=child('scripts/sp1198_driver.py',[ip,op],cap,tag)
 seal=dict(input=pin(ip),output=pin(op) if op.exists() else None,monitor=mon,utc=dt.datetime.now(dt.timezone.utc).isoformat(),sealed_before_grading=True)
 if cached:seal=sealed
 else:write(G/f'seals/SEAL_{tag}.json',seal)
 index=R/f'SEAL_INDEX1198_{len(list((G/"seals").glob("SEAL_*.json")))//500:03d}.jsonl'
 with index.open('a') as f:
  if not cached:f.write(json.dumps(dict(tag=tag,input=seal['input'],output=seal['output'],status_monitor=mon['reason'],seconds=mon['seconds'],seal=pin(G/f'seals/SEAL_{tag}.json')),sort_keys=True)+'\n')
 o=read(op) if op.exists() and mon['reason']=='EXIT' else dict(status='CAPPED',external_cap=True)
 if spec.get('first_death'):
  n=sum(map(len,spec['ct']))
  if o.get('first_death_bracket') and o['first_death_bracket'][1]>n:o['first_death_bracket'][1]=None
  if o['status']=='SAT':o['first_death_cell']=None;o['right_censored_at']=n
 if not spec.get('overprune') and o['status']=='SAT':
  assert replay(spec['model'],o['plaintext'],o['sigma'],o['h'])==spec['ct'];o['independent_reencryption']=True
 if o.get('prefix_witness'):
  w=o['prefix_witness'];assert replay(spec['model'],w['plaintext'],w['sigma'],w['h'])==prefix(spec['ct'],o['solved_horizon']);o['prefix_independent_reencryption']=True
 return {k:v for k,v in o.items() if k not in ('sigma','h','plaintext','prefix_witness','keysets')}|dict(output=seal['output'],monitor=mon)
def active_binary():return ROOT/'generated/nf1192/nf1192_solver'
def host(name):
 if name=='LP':
  maps=[[[[chart(b)[permutation('PROUHET13',j,0)[pow(a+1,5,83)]] if post else permutation('PROUHET13',j,0)[pow(a+1,5,83)] for a in range(27)] for j in range(13)] for post in range(2)] for b in range(9)]
  return dict(name='LP',kind=0,n=83,A=27,P=13,maps=maps,align=ALIGN)
 name='TOPDECK';C=[(x+1)%83 for x in range(83)];tau=list(range(83));tau[1],tau[4]=tau[4],tau[1]
 return dict(name=name,kind=1,n=83,A=27,bank=[3*a%83 for a in range(27)],actions=[C,[tau[x] for x in C]])
def encode(m,pt,sigma,h):
 out=[]
 for b,row in enumerate(pt):
  D=list(range(m['n']));j=0;rr=[]
  for t,a in enumerate(row):
   if m['kind']==0:
    if t==m.get('reset',49):j=(m.get('reset',49)-m['align'][b])%m['P']
    x=m['maps'][b][int(t>=m.get('reset',49))][j][a];j=(j+1+h[a])%m['P']
   else:x=D[m['bank'][a]];D=[D[x] for x in m['actions'][h[a]]]
   rr.append(sigma[x])
  out.append(rr)
 return out
def replay(m,pt,sigma,h):
 assert sorted(sigma)==list(range(m['n'])) and len(h)==m['A'] and all(v in range(m.get('K',2)) for v in h)
 out=[]
 for b,row in enumerate(pt):
  deck=list(sigma);j=0;rr=[]
  for t,a in enumerate(row):
   assert 0<=a<m['A']
   if m['kind']==1:
    rr.append(deck[m['bank'][a]]);old=deck[:]
    for x in range(m['n']):deck[x]=old[m['actions'][h[a]][x]]
   else:
    if t==m.get('reset',49):j=(m.get('reset',49)-m['align'][b])%m['P']
    if m['n']==83:
     z=independent_permutation('PROUHET13',j,0)[pow(a+1,5,83)]
     if t>=m.get('reset',49) and b:
      e=next(v for v in range(2*b+1,332) if math.gcd(v,82)==1);z=(pow((z+3*b)%83,e,83)+b*b)%83
    else:z=m['maps'][b][int(t>=m.get('reset',49))][j][a]
    rr.append(sigma[z]);j=(j+1+h[a])%m['P']
  out.append(rr)
 return out
if __name__=='__main__':checkpoint(sys.argv[1])
