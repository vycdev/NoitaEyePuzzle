"""TCORACLE1300: exact lazy-domain practice puzzles, true reset names only."""
import os,sys
sys.dont_write_bytecode=True
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
import ast,collections,datetime as dt,hashlib,itertools,json,math,random,re,shutil,subprocess,time,unicodedata
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];G=ROOT/'generated/to1300';R=ROOT/'results/tcoracle_1300_20261111'
START=dt.datetime.fromisoformat('2026-11-11T04:19:01+00:00');PY='/Users/vycdev/eyeloop/venv/bin/python'
ABC='abcdefghijklmnopqrstuvwxyz ';L=[98,102,117,101,136,123,118,119,113]
NODES=[(2,[(0,1,2),(3,4,5,6,7,8)]),(5,[(3,),(4,6,7,8),(5,)]),(9,[(4,),(6,7,8)]),(20,[(6,),(7,),(8,)]),(24,[(0,),(1,),(2,)])]
for d in ('tmp','cache','inputs','answers','outputs'):(G/d).mkdir(parents=True,exist_ok=True)
R.mkdir(parents=True,exist_ok=True)
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'))
def utc():return dt.datetime.now(dt.timezone.utc).isoformat()
def read(p):return json.loads(Path(p).read_text())
def write(p,x):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);tmp=G/'tmp'/('atomic_'+hashlib.sha256(str(p).encode()).hexdigest());tmp.write_text(json.dumps(x,indent=2,sort_keys=True,ensure_ascii=False,allow_nan=False)+'\n');os.replace(tmp,p)
def dump(n,x):write(R/(n+'.json'),x)
def pin(p):
 p=Path(p);b=p.read_bytes();return dict(path=str(p.relative_to(ROOT)),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def event(n,x):
 with (R/(n+'.jsonl')).open('a') as f:f.write(json.dumps(dict(utc=utc(),**x))+'\n')
def clock(stage,solver=False,**kw):
 elapsed=(dt.datetime.now(dt.timezone.utc)-START).total_seconds();free=shutil.disk_usage(ROOT).free;event('CLOCK',dict(stage=stage,awake_seconds=elapsed,free_bytes=free,**kw));assert elapsed<12600,'AWAKE_LIMIT'
 if solver:assert free>=6*1024**3,'DISK_BELOW_6_GIB'
 return elapsed
def defs(path,names,ns):
 nodes=[n for n in ast.parse(Path(path).read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in names];assert {n.name for n in nodes}==set(names);exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),ns)
defs(ROOT/'scripts/tq1283_common.py',{'normalize','readers','inverse','defect','legal','keygen','encrypt','decrypt','certificate'},globals())
import numpy as np
defs(ROOT/'scripts/tq1283_model.py',{'source','Union','lm_score'},globals())
defs(ROOT/'scripts/tq1283_child.py',{'native_input'},globals())
defs(ROOT/'scripts/tb1291_replay.py',{'physical'},globals())
def launch(args,tag,timeout):
 clock('launch_'+tag,True);log=G/'tmp'/(tag+'.log');fd=log.open('w');c=subprocess.Popen(list(map(str,args)),stdout=fd,stderr=subprocess.STDOUT);event('CHILDREN',dict(event='launch',tag=tag,pid=c.pid,timeout=timeout));return dict(c=c,fd=fd,tag=tag,timeout=timeout,beg=time.monotonic(),log=log)
def reap(job):
 c=job['c'];capped=False
 try:rc=c.wait(timeout=max(.1,job['timeout']-(time.monotonic()-job['beg'])))
 except subprocess.TimeoutExpired:capped=True;c.kill();rc=c.wait()
 finally:
  if c.poll() is None:c.kill();c.wait()
  job['fd'].close()
 row=dict(event='reap',tag=job['tag'],pid=c.pid,returncode=rc,capped=capped,reaped=True,seconds=time.monotonic()-job['beg'],log=pin(job['log']));event('CHILDREN',row);return row
def child(args,tag,timeout):return reap(launch(args,tag,timeout))
def build():
 c=child(['clang++','-O3','-std=c++17',ROOT/'scripts/to1300_beam.cpp','-o',G/'beam'],'build',120);assert c['returncode']==0

def setup():
 clock('stage0_before',True)
 prot=read(ROOT/'results/tclazy_1294_20261111/PROTOCOL.json');pins=prot['pins']
 for pp in pins:assert pin(ROOT/pp['path'])==pp
 old=read(ROOT/'results/tcladder_1283_20261110/v2/PROTOCOL.json')
 for pp in old['pins']:assert pin(ROOT/pp['path'])==pp
 sources=read(ROOT/'results/tcladder_1283_20261110/v2/SOURCES.json');models=read(ROOT/'results/tcladder_1283_20261110/v2/LM.json')
 for b in sources['books']:assert pin(ROOT/b['body']['path'])==b['body']
 for row in models['models']:
  lang=row['language']
  for key,suffix in (('native_table','bin'),('tables','npz')):
   src=ROOT/'generated/tf1297'/f'lm_{lang}.{suffix}';assert pin(src)['sha256']==row[key]['sha256'];shutil.copyfile(src,G/f'lm_{lang}.{suffix}')
 plants=[]
 for li,lang in enumerate(('en','fi')):
  books=[b for b in sources['books'] if b['language']==lang and b['role']=='plant']
  for i in range(4):
   tag=f'dev_{lang}_{i}';seed=1297003000000+1000*li+i;b=books[i%2]
   pt,draws=source((ROOT/b['body']['path']).read_text(),seed);key,tries=keygen(seed+10**13,83)
   pp=dict(n=83,a=27,language=lang,readers=readers(83),ciphertext=encrypt(pt,key,83),crib=[[None]*len(rr) for rr in pt])
   oldp=ROOT/'generated/tf1297/inputs'/f'scaling83_{lang}_{i}.json';olda=ROOT/'generated/tf1297/answers'/f'scaling83_{lang}_{i}.json'
   assert read(oldp)==pp;oa=read(olda);assert oa==dict(q=key['q'],seed=seed,book=b['id'])
   assert decrypt(pp['ciphertext'],key,83)==pt and certificate(pp,key,pt)
   write(G/'inputs'/(tag+'.json'),pp);write(G/'answers'/(tag+'.json'),dict(key=key,plaintext=pt,seed=seed,book=b['id'],draw_offsets=draws,rejection_attempts=tries))
   plants.append(dict(tag=tag,replayed_1297=True,old_input=pin(oldp),old_answer=pin(olda),input=pin(G/'inputs'/(tag+'.json')),answer=pin(G/'answers'/(tag+'.json'))))
 dump('RESTORE',dict(status='PASS',pins=pins+old['pins'],LM=models,plants=plants,regeneration='source seed1297003000000+1000*language_index+case; key seed+10^13; same 1283 source() and L1249 keygen(), p83 readers3j'))
 build();j=child([G/'beam','--selftest'],'toy',240);assert j['returncode']==0,(G/'tmp/toy.log').read_text();dump('TOY',read(G/'tmp/toy.log'))
 trips=[]
 for i in range(3):
  key,_=keygen(130000100+i,83);rng=random.Random(130000200+i);pt=[[rng.randrange(27) for _ in range(nn)] for nn in L]
  p=dict(n=83,a=27,readers=readers(83),ciphertext=encrypt(pt,key,83),crib=[[None]*nn for nn in L],language='en')
  ip=G/'tmp'/f'roundtrip{i}.in';op=G/'tmp'/f'roundtrip{i}.json';native_input(p,ip)
  with ip.open('a') as f:f.write(' '.join(map(str,[1,*key['q'],*sum(key['T'],[])]))+'\n')
  c=child([G/'beam',ip,G/'lm_en.bin',op,20,64,8,'-'],f'roundtrip{i}',25);assert c['returncode']==0
  out=read(op);assert out['plaintext']==pt and certificate(p,out['key'],pt);chars=physical(p,out['key'],pt);assert abs(lm_score(pt,'en')-out['lm'])<1e-7
  trips.append(dict(case=i,characters=chars,correct=chars,certificate=True))
 dump('ROUNDTRIPS',dict(status='PASS',rows=trips,characters=3081))
 # Truth reads are restricted to this diagnostic program, never to selection.
 for lang in ('en','fi'):
  ans=read(G/'answers'/f'dev_{lang}_0.json');p=read(G/'inputs'/f'dev_{lang}_0.json');ip=G/'tmp'/f'audit_{lang}.in';native_input(p,ip)
  with ip.open('a') as f:f.write(' '.join(map(str,[2,*ans['key']['q']]))+'\n')
  obs=observer(p,ans,'audit_'+lang)
  c=child([G/'beam','--audit',ip,obs,G/'tmp'/f'audit_{lang}.json'],f'audit_{lang}',240);assert c['returncode']==0,(G/'tmp'/f'audit_{lang}.log').read_text()
 dump('EXACTNESS',dict(status='PASS',rows=[read(G/'tmp'/f'audit_{lang}.json') for lang in ('en','fi')]))
 dump('STAGE0',dict(status='PASS',toy=True,p83_roundtrips=3,diagnostic_true_path_plants=2));clock('stage0_checkpoint')

def observer(p,ans,tag):
 path=G/'tmp'/(tag+'.observer');vals=[p['n'],p['a'],len(p['ciphertext']),*ans['key']['q'],*sum(ans['key']['T'],[])]
 for rr in ans['plaintext']:vals.extend([len(rr),*rr])
 path.write_text(' '.join(map(str,vals))+'\n');return path

def prepare(tag,base,fraction,q=None,diagnostic=True):
 p=read(G/'inputs'/(base+'.json'));ans=read(G/'answers'/(base+'.json'))
 p['crib']=[[x if t<int(fraction*len(rr)) else None for t,x in enumerate(rr)] for rr in ans['plaintext']]
 p['fixed_q']=q if q is not None else ans['key']['q'];write(G/'inputs'/(tag+'.json'),p);write(G/'answers'/(tag+'.json'),ans)
 ip=G/'inputs'/(tag+'.in');native_input(p,ip)
 with ip.open('a') as f:f.write(' '.join(map(str,[2,*p['fixed_q']]))+'\n')
 obs=observer(p,ans,tag) if diagnostic else '-'
 return p,ip,obs

def grade(tag):
 p=read(G/'inputs'/(tag+'.json'));ans=read(G/'answers'/(tag+'.json'));out=read(G/'outputs'/(tag+'.json'))
 pt=out.get('plaintext',[]);full=len(pt)==9 and all(len(rr)==len(cc) for rr,cc in zip(pt,p['ciphertext']));correct=sum(x==y for rr,tt in zip(pt,ans['plaintext']) for x,y in zip(rr,tt));cert=full and 'key'in out and certificate(p,out['key'],pt)
 prefix=physical(p,out['key'],pt) if 'key'in out else 0
 if 'key'in out:assert out['key']['q']==p['fixed_q']
 row=dict(tag=tag,language=p['language'],known=sum(x is not None for rr in p['crib'] for x in rr),correct=correct,covered=sum(map(len,pt)),certificate=cert,success=cert and correct>=1007,status=out['status'],events=out['events'],total_events=out['total_events'],branches=out['branches'],rejected=out['rejected'],seconds=out['seconds'],width=out['width'],selected_LM=lm_score(pt,p['language']) if pt else None,true_matched_prefix_LM=lm_score([rr[:len(tt)]for rr,tt in zip(ans['plaintext'],pt)],p['language']) if pt else None,true_LM=lm_score(ans['plaintext'],p['language']),physical_prefix_characters=prefix)
 curve=Path(str(G/'outputs'/(tag+'.json'))+'.survival.jsonl')
 if curve.exists():
  cc=[json.loads(v)for v in curve.read_text().splitlines()];row['survival']=dict(first_loss=next((v for v in cc if not v['true_survives']),None),last=cc[-1] if cc else None,events=len(cc));write(R/(tag+'.survival.json'),cc)
 dump('GRADE_'+tag,row);return row

def batch(specs,cap=1200,width=2048,mode=0):
 assert len(specs)<=2;clock('batch_before',True);jobs=[];done={}
 for tag,base,fraction,q,diagnostic in specs:
  seal=R/('SEAL_'+tag+'.json')
  if seal.exists():
   ss=read(seal);assert pin(ROOT/ss['output']['path'])==ss['output'];done[tag]=read(R/('GRADE_'+tag+'.json'));continue
  p,ip,obs=prepare(tag,base,fraction,q,diagnostic);op=G/'outputs'/(tag+'.json')
  jobs.append((tag,launch([G/'beam',ip,G/f'lm_{p["language"]}.bin',op,cap-2,width,64,'-',obs,mode],tag,cap)))
 reaped={}
 try:
  for tag,j in jobs:reaped[tag]=reap(j)
 finally:
  for tag,j in jobs:
   if tag not in reaped:reaped[tag]=reap(j)
 for tag,j in jobs:
  c=reaped[tag];op=G/'outputs'/(tag+'.json');assert op.exists(),(tag,c)
  # A deadline-killed cleanup is acceptable only after a complete saved result.
  assert c['returncode']==0 or c['capped'],(tag,c)
  dump('SEAL_'+tag,dict(utc=utc(),output=pin(op),child=c));done[tag]=grade(tag);print(json.dumps(done[tag]),flush=True)
 clock('batch_after');return[done[s[0]]for s in specs]

def pilot(mode=0):
 assert read(R/'STAGE0.json')['status']=='PASS';clock('stage1_before')
 freeze=dict(frozen_utc=utc(),source=pin(ROOT/'scripts/to1300_beam.cpp'),driver=pin(ROOT/'scripts/to1300_run.py'),binary=pin(G/'beam'),width=2048 if not mode else 8192,diversity=64,cap=1200,LM='unchanged1283 float64 fourgram primary',auxiliary='constant0, no unknown-name smoother in names-clamped mode',law='L1249 p83 A27 readers3j; all83 names clamped; letter0 identity; no-double',mode=mode,success='>=1007/1027 plus exact legal all-nine reencryption',exactness='Image-domain partitions exact; beam truncation heuristic, exhaustion after any pruning is NOT UNSAT.',one_change='Mode1 uses admissible LM bound to stop layer expansion after pool full: only if identical current LM and zero tie, later candidates cannot strictly outrank the retained pool. This changes beam tie selection, not hard constraints.' if mode else None)
 dump('PILOT_FREEZE'+str(mode),freeze)
 rows=batch([(f'pilot{mode}_{lang}',f'dev_{lang}_0',.5,None,True)for lang in ('en','fi')],width=freeze['width'],mode=mode)
 dump('STAGE1_'+str(mode),dict(rows=rows,passes=sum(r['success']for r in rows)));clock('stage1_checkpoint',mode=mode)
if __name__=='__main__':
 cmd=sys.argv[1]
 if cmd=='setup':setup()
 elif cmd=='pilot':pilot(int(sys.argv[2])if len(sys.argv)>2 else 0)
