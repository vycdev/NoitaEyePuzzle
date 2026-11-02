"""Synthetic-only step890 storage and strict UTC/awake accounting."""
import os, sys, json, time, datetime, hashlib, random, itertools, math, copy, subprocess, importlib.util, csv
from pathlib import Path
D=Path(__file__).resolve().parent;ROOT=D.parents[1];G=D/'generated';OLD=ROOT/'results/key_schedule_labels_20261102'
START=datetime.datetime.fromisoformat('2026-11-02T09:36:37+00:00')
for name in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[name]='1'
os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),PYTHONDONTWRITEBYTECODE='1')
def read(p):return json.loads(Path(p).read_text())
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False)
def digest(x):return hashlib.sha256(canon(x).encode()).hexdigest()
def write(p,x):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+'\n')
def pin(p):
 p=Path(p);return dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
def elapsed():return (datetime.datetime.now(datetime.timezone.utc)-START).total_seconds()
def clock(stage,**kw):
 r=dict(stage=stage,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),awake_s=elapsed(),**kw)
 with (D/'CLOCK.jsonl').open('a') as f:f.write(canon(r)+'\n')
 print(canon(r),flush=True);assert elapsed()<14400;return r
def checkpoint(stage,**kw):write(D/(stage.upper()+'_CHECKPOINT.json'),clock(stage,**kw))
def load(name,path):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m;spec.loader.exec_module(m);return m
sys.path.insert(0,str(OLD))
import partb884 as B
os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),PYTHONDONTWRITEBYTECODE='1')
def plant(ident,trial,index,kind,arm='REF'):
 if kind=='GIBBS':
  s=B.SOURCE.draw(trial,index);pt=s['pt'];book=s['book'];lang=s['language'];info={k:v for k,v in s.items()if k!='pt'}
 else:
  lang='en'if index%2==0 else'fi';bs=[b for b in B.BOOKS if b['language']==lang];b=bs[(index//2)%len(bs)];book=b['book'];text=b['text'].lower().translate(str.maketrans({'ä':'a','å':'a','ö':'o'}));rng=random.Random(trial+884923);cut=rng.randrange(len(text)-1027);flat=['abcdefghijklmnopqrstuvwxyz '.index(c)for c in text[cut:cut+1027]];pt=[flat[o:o+n]for o,n in zip(B.OFF,B.L)];info=dict(cut=cut,literal=True)
 k=B.schedule(arm,B.basekey(884900000000+trial),trial+884915);B.PH.legal(k);ct=[B.PH.encrypt(k,b)for b in pt];assert B.decode(ct,k)==pt
 order=list(range(83));random.Random(884777000+trial).shuffle(order)
 a=dict(id=ident,trial=trial,index=index,kind=kind,language=lang,book=book,pt=pt,key=k,cipher=ct,unknown_order=order,source=info)
 write(G/'plants'/(ident+'.json'),a);return a
def packet(a,L,ident=None,actionkey=None):
 k=a['key'];unknown=a['unknown_order'][:L];rows=(actionkey or k)['swaps'];p=dict(id=ident or a['id']+'_L'+str(L),plant_id=a['id'],N=k['N'],A=k['A'],read=k['read'],partial_D=[-1 if c in unknown else c for c in k['D']],swaps=rows,cipher=a['cipher'],unknown_labels=unknown,L=L,kind=a['kind'],language=a['language'],book=a['book'],expected_lengths=list(map(len,a['cipher'])),ordered_bank_hash=digest(k['read']),actions_hash=digest(rows),null=False)
 write(G/'inputs'/(p['id']+'.json'),p);return p
PY='/Users/vycdev/eyeloop/venv/bin/python'
import asyncio,resource
async def solve_async(p,cap,arm='LU3',enumerate_all=False):
 B.validate(p);assert elapsed()+cap+30<14400
 path=G/'outputs'/(p['id']+'_'+arm);path.parent.mkdir(exist_ok=True)
 if arm=='LU3':
  txt=[f'{p["N"]} {p["A"]} {len(p["cipher"])} {cap} {int(enumerate_all)}',' '.join(map(str,p['read'])),' '.join(map(str,p['partial_D'])),' '.join(map(str,sum(B.maps(p),[])))]
  txt += [str(len(b))+' '+' '.join(map(str,b))for b in p['cipher']]
  path.with_suffix('.txt').write_text('\n'.join(txt)+'\n');cmd=[str(G/arm),str(path.with_suffix('.txt')),str(path.with_suffix('.json'))]
 else:cmd=[PY,str(D/'CDCL890.py'),str(G/'inputs'/(p['id']+'.json')),str(path.with_suffix('.json')),str(cap),str(int(enumerate_all))]
 env=os.environ.copy();env.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),PYTHONDONTWRITEBYTECODE='1')
 def limits():resource.setrlimit(resource.RLIMIT_AS,(2800*1024**2,2800*1024**2))
 proc=await asyncio.create_subprocess_exec(*cmd,stdout=asyncio.subprocess.PIPE,stderr=asyncio.subprocess.PIPE,env=env)
 try:out,err=await asyncio.wait_for(proc.communicate(),cap+30)
 except BaseException:
  if proc.returncode is None:proc.kill();await proc.wait()
  raise
 if proc.returncode:raise RuntimeError((p['id'],arm,proc.returncode,err.decode()))
 z=read(path.with_suffix('.json'));write(path.with_suffix('.seal.json'),dict(output=pin(path.with_suffix('.json')),before_grade=True))
 return z
async def batch(jobs):
 sem=asyncio.Semaphore(2)
 async def one(job):
  async with sem:
   p,a,cap,arm=job;z=await solve_async(p,cap,arm);r=grade(p,z,a,cap,arm)
   for k in ('variables','primary_variables','base_clauses','stored_clauses','learned_clauses','learned_literals','restarts','backjumps','backjump_sum','backjump_max','replay_calls','replay_seconds','clause_hist','jump_hist','certified_clauses','native_stats','peak_rss_bytes'):
    if k in z:r[k]=z[k]
   print('CASE',p['id'],arm,z['status'],z['deepest'],z['seconds'],flush=True);return r
 return await asyncio.gather(*(one(j)for j in jobs))
def solve(p,cap,arm='LU3',enumerate_all=False):return asyncio.run(solve_async(p,cap,arm,enumerate_all))
def run_batch(jobs):return asyncio.run(batch(jobs))
def grade(p,z,a,cap,arm):
 B.validate(p);assert not z.get('skip_reencryption',False)
 correct=sum(x==y for b,c in zip(z['plaintext'],a['pt'])for x,y in zip(b,c));complete=z['status']=='SAT';re=False
 if complete:
  assert z['seconds']<=cap,'capped run counted as SAT';k=B.recovered(p,z);B.PH.legal(k)
  assert all(v<0 or k['D'][i]==v for i,v in enumerate(p['partial_D'])),'supplied label changed'
  assert B.decode(p['cipher'],k)==z['plaintext'],'independent decode mismatch'
  re=[B.PH.encrypt(k,b)for b in z['plaintext']]==p['cipher'];assert re,'false physical witness'
  assert list(map(len,z['plaintext']))==p['expected_lengths'],'incomplete SAT'
 row={k:z[k]for k in ('status','nodes','seconds','deepest','decision_depth','witnesses','conflicts','branches')}
 row.update(id=p['id'],plant_id=p['plant_id'],L=p['L'],kind=p['kind'],language=p['language'],correct=correct,total=sum(p['expected_lengths']),complete=complete,reencrypt=re,cap_seconds=cap,pass_case=complete and re and correct>=.98*sum(p['expected_lengths']),arm=arm,input_pin=pin(G/'inputs'/(p['id']+'.json')),output_pin=pin(G/'outputs'/(p['id']+'_'+arm+'.json')))
 return row
def run_case(job):
 p,a,cap,arm=job;z=solve(p,cap,arm);return grade(p,z,a,cap,arm)
def csvwrite(path,rows):
 if not rows:Path(path).write_text('id,status\n');return
 keys=[k for k in rows[0]if not isinstance(rows[0][k],(dict,list))]
 with Path(path).open('w')as f:
  w=csv.DictWriter(f,keys,extrasaction='ignore',lineterminator='\n');w.writeheader();w.writerows(rows)
def label(pilot,curve,controls=True,complete=True):
 if not controls:return 'FAILED_CONTROL'
 if not complete:return 'INCOMPLETE'
 if not pilot:return 'LC_SAME'
 counts={(k,l):sum(r['pass_case']for r in curve if r['kind']==k and r['L']==l)for k in ('GIBBS','PLAIN')for l in (48,64,83)}
 if all(counts[k,83]>=3 for k in ('GIBBS','PLAIN')):return 'LC_OPEN'
 if all(counts[k,64]>=3 for k in ('GIBBS','PLAIN')):return 'LC_MOVED'
 return 'LC_SAME'
