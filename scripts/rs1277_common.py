"""RESYNC1277: public puzzle structure and supplied-key synthetic controls."""
import os, sys
sys.dont_write_bytecode=True
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'):
 os.environ[k]='1'
import ast, collections, datetime as dt, hashlib, itertools, json, math, random, re, shutil, subprocess, time, unicodedata
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
G=ROOT/'generated/rs1277'; R=ROOT/'results/resync_1277_20261110'
START=dt.datetime.fromisoformat('2026-11-10T20:35:40+00:00')
PY='/Users/vycdev/eyeloop/venv/bin/python'
for p in (G/'tmp',G/'cache',G/'frozen',R):p.mkdir(parents=True,exist_ok=True)
(G/'.gitignore').write_text('*\n')
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),PYTHONDONTWRITEBYTECODE='1',PYTHONPYCACHEPREFIX=str(G/'cache'))
N,A=83,27
READERS=[3*a for a in range(A)]
L=[98,102,117,101,136,123,118,119,113]
NAMES=['E1','W1','E2','W2','E3','W3','E4','W4','E5']
NODES=[(2,[(0,1,2),(3,4,5,6,7,8)]),(5,[(3,),(4,6,7,8),(5,)]),(9,[(4,),(6,7,8)]),(20,[(6,),(7,),(8,)]),(24,[(0,),(1,),(2,)])]
def read(p):return json.loads(Path(p).read_text())
def write(p,x):Path(p).write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n')
def dump(name,x):write(R/(name+'.json'),x)
def pin(p):
 p=Path(p);b=p.read_bytes();return dict(path=str(p.relative_to(ROOT)),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def clock(stage,**kw):
 now=dt.datetime.now(dt.timezone.utc);free=shutil.disk_usage(ROOT).free
 x=dict(stage=stage,utc=now.isoformat(),charged_awake_seconds=(now-START).total_seconds(),free_bytes=free,**kw)
 with (R/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(x)+'\n')
 print(stage,round(x['charged_awake_seconds'],3),kw,flush=True)
 assert x['charged_awake_seconds']<7200,'TWO_HOUR_CAP'
 assert free>=6*2**30,'DISK_BELOW_6_GIB'
 return x

def defs(path,names,ns):
 nodes=[n for n in ast.parse(Path(path).read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in names]
 assert {n.name for n in nodes}==set(names)
 exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),ns)
def inverse(p):
 q=[0]*len(p)
 for i,j in enumerate(p):q[j]=i
 return q
def compose(p,q):return [p[q[i]] for i in range(len(p))]
def frozen(path,commit='98df3b3fe'):
 b=subprocess.check_output(['git','show',commit+':'+path],timeout=30)
 out=G/'frozen'/Path(path).name;out.write_bytes(b);return out

def builders():
 path=frozen('scripts/pq1274_common.py');ns=dict(globals())
 # Read definitions only; the predecessor's historical timers/writes do not run.
 defs(frozen('scripts/pd1272_common.py'),{'opening','lcp','encode','physical'},ns)
 pairs=[(i,j,ns['opening'](i,j)) for i in range(9) for j in range(i+1,9)]
 ns['PAIRS']=pairs;ns['DEDUP']=[min(v for v in pairs if v[2]==d) for d in (2,5,9,20,24)]
 defs(path,{'statistic'},ns)
 for p in read(ROOT/'results/postdiv_1272_20261110/PINS.json'):
  if Path(p['original']).name not in ('kc1152_models.py','tc2_1165_models.py','wd1259_model.py','ws1262_common.py'):continue
  b=subprocess.check_output(['git','show',p['commit']+':'+p['original']],timeout=30)
  assert hashlib.sha256(b).hexdigest()==p['sha256'];(G/'frozen'/Path(p['original']).name).write_bytes(b)
 for name,ff in [('kc1152_models.py',{'readers','banks'}),('tc2_1165_models.py',{'defect','endpoint','legal','pulls','uniform_key'}),('wd1259_model.py',{'wide_local','wide_legal','wide_key'}),('ws1262_common.py',{'key'})]:defs(G/'frozen'/name,ff,ns)
 defs(frozen('scripts/pd1272_controls.py'),{'source'},ns)
 return ns

def eye():
 x=read(ROOT/'data/derived/messages.json')['messages']
 return [x[k]['values'][1:] for k in ('east1','west1','east2','west2','east3','west3','east4','west4','east5')]
def stateless_maps(seed,length=max(L),all_pairs_nodouble=True):
 """Uniform position injections, conditioned on all729 adjacent letter pairs.

 Adjacent image sets must be disjoint. Each allowed previous injection has
 exactly (83-27)_27 possible successors, so sequential uniform sampling gives
 the exact globally conditioned law, including a uniform initial injection.
 """
 rng=random.Random(seed);out=[];previous=set()
 for t in range(length):
  pool=[g for g in range(N) if not all_pairs_nodouble or g not in previous]
  row=rng.sample(pool,A);out.append(row);previous=set(row)
 return out

def stateless_encode(pt,maps):return [[maps[t][a] for t,a in enumerate(row)] for row in pt]
def stateless_decode(ct,maps):
 inv=[{g:a for a,g in enumerate(row)} for row in maps]
 return [[inv[t][g] for t,g in enumerate(row)] for row in ct]
def persistent_decode(ct,deck,moves):
 pt=[]
 for row in ct:
  d=deck[:];text=[]
  for y in row:
   r=d.index(y);assert r%3==0 and r//3<A
   a=r//3;text.append(a);d=[d[x] for x in moves[a]]
  pt.append(text)
 return pt

def stage0():
 clock('stage0_before')
 dump('START',dict(start_utc=START.isoformat(),awake_limit_seconds=7200,initial_free_bytes=15920000*1024,initial_head='1b84119657aa038efcb08c21485ec3953b0651c5',max_workers=1,max_total_processes=2,owned=['scripts/rs1277_*','generated/rs1277/','results/resync_1277_20261110/','notes/RESYNC_20261110.md','notes/pending/step1277_IDEAS_ROWS.md','notes/EYE_FACTS.md fact45 and one solver constraint'],eye_allowlist=['data/derived/messages.json','results/postdivtext_1274_20261110/EYE.json','results/coreskel3_1225_20261109/SKELETON1225.json','results/commute_backbone_1252_20261110/HANDOFF.json'],no_eye_key_fit_or_decoder=True,charge_all_UTC_seconds=True))
 ns=builders();ct=eye();assert list(map(len,ct))==L
 assert ns['statistic'](ct)==[12,29,4]
 assert all(ns['lcp'](ct[i],ct[j])==d for i,j,d in ns['PAIRS'])
 assert ns['statistic'](ct)==read(ROOT/'results/postdivtext_1274_20261110/EYE.json')['statistics']
 rows=[]
 # Stage0 round trips are builder tests, not fresh-source power claims.
 corpus=[random.Random(1277+i).randrange(A) for i in range(2000)]
 for arm in ('L1249','W8','stateless'):
  for k in range(5):
   seed=1277000000000+10000*('L1249','W8','stateless').index(arm)+k
   pt=ns['source'](corpus,seed,'T')
   if arm=='stateless':
    maps=stateless_maps(seed+10**8);cc=stateless_encode(pt,maps);back=stateless_decode(cc,maps)
    assert all(len(set(row))==A for row in maps)
    assert all(set(a).isdisjoint(b) for a,b in zip(maps,maps[1:]))
    assert all((cc[i][t]==cc[j][t])==(pt[i][t]==pt[j][t]) for i,j,d in ns['PAIRS'] for t in range(min(L[i],L[j])))
   else:
    d,u,_=ns['key'](arm,seed+10**8);cc=ns['encode'](pt,d,u);back=persistent_decode(cc,d,u)
    assert cc==ns['physical'](pt,d,u)
   assert back==pt and all(a!=b for row in cc for a,b in zip(row,row[1:]))
   rows.append(dict(arm=arm,seed=seed,characters=sum(L),known_key_roundtrip=True,no_double=True,physical_replay=arm!='stateless'))
 dump('STAGE0',dict(passed=True,eye=[12,29,4],denominators=[80,576,64],E1_W1_primary=8,roundtrips=rows,stateless_conditioning='All729 pairs: adjacent image sets disjoint; exact uniform globally conditioned independent injections. A27 for both normalized languages, as1274.'))
 files=['scripts/pq1274_common.py','scripts/pq1274_native.cpp','scripts/pd1272_common.py','scripts/pd1272_controls.py','results/postdivtext_1274_20261110/EYE.json','results/postdivtext_1274_20261110/PROTOCOL.json','results/postdiv_1272_20261110/PINS.json','results/coreskel3_1225_20261109/SKELETON1225.json','results/commute_backbone_1252_20261110/HANDOFF.json']
 pins=[]
 for p in files:
  b=subprocess.check_output(['git','show','98df3b3fe:'+p],timeout=30);assert b==(ROOT/p).read_bytes();pins.append(dict(commit='98df3b3fe',**pin(ROOT/p)))
 dump('PINS',pins)
 clock('stage0_checkpoint',passed=True,known_key_roundtrips=15)
if __name__=='__main__':stage0()
