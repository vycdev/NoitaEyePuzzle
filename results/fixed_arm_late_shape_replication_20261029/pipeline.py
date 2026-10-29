#!/usr/bin/env python3
"""Step 287 owned exporter, physical validator and closed-stream analysis."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
import hashlib,json,math,random,statistics,time,subprocess,sys
from pathlib import Path
from fractions import Fraction
from collections import Counter
sys.dont_write_bytecode=True
from preflight import recount,direct,sign,clock,START
from physical import verify
P=Path(__file__).resolve().parent;G=P/'generated';ARMS=['TB3','FA16','RA12']; EDGES=[(0,4),(4,8),(8,16),(16,32),(32,64)]; NAMES=['S2','E8','early','late','slope','ratio']
EYE={'early':4/66,'late':34/66,'slope':.010473108393564188,'ratio':.4958886780518659}
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(p,z):Path(p).write_text(json.dumps(z,indent=2,allow_nan=False)+'\n')
def enc(x):
 if isinstance(x,float) and math.isinf(x):return '+inf' if x>0 else '-inf'
 if isinstance(x,dict):return {k:enc(v) for k,v in x.items()}
 if isinstance(x,(tuple,list)):return [enc(v) for v in x]
 return x
def dec(x):return float('inf') if x=='+inf' else float('-inf') if x=='-inf' else x
def js_hash(obj):return hashlib.sha256(json.dumps(obj,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
def measure(S):
 c,o=recount(S); assert (c,o)==direct(S)
 C=[sum(c[a:b]) for a,b in EDGES]; O=[sum(o[a:b]) for a,b in EDGES]; s=sum(C[:4]);early=late=slope=ratio=None
 if s and all(O[:4]):
  early=C[0]/s;late=C[3]/s;xx=[2.5,6.5,12.5,24.5];yy=[math.log((a+.5)/b) for a,b in zip(C[:4],O[:4])];w=O[:4];xm=sum(a*b for a,b in zip(xx,w))/sum(w);ym=sum(a*b for a,b in zip(yy,w))/sum(w)
  slope=sum(n*(x-xm)*(y-ym) for n,x,y in zip(w,xx,yy))/sum(n*(x-xm)**2 for n,x in zip(w,xx))
  plateau=Fraction(sum(C[1:4]),sum(O[1:4]));near=Fraction(sum(C[1:3]),sum(O[1:3]))
  if plateau and near:
   a=Fraction(C[0],O[0])/plateau;b=Fraction(C[3],O[3])/near
   ratio=float(a/b) if b else (float('inf') if a else None)
 return {'S2':s,'E8':sum(C[:2])/s if s else None,'E8_fraction':[sum(C[:2]),s] if s else None,'early':early,'late':late,'slope':slope,'ratio':ratio,'lag_counts':c,'opportunities':o,'bins':C,'bin_opportunities':O}
def row_score(q):return {'id':q['id'],'trial':q['trial'],'language':q['language'],'source_hash':q['source_hash'],'base_key_hash':q['base_key_hash'],**measure(q['S'])}
def make_scores(packet,dest):
 with open(dest,'x') as out:
  for line in open(packet):
   q=json.loads(line); out.write(json.dumps(enc(row_score(q)),separators=(',',':'),allow_nan=False)+'\n')
def read(p):return [json.loads(x) for x in open(p) if x.strip()]
def same(a,b):
 if isinstance(a,dict):return a.keys()==b.keys() and all(same(a[k],b[k]) for k in a)
 if isinstance(a,list):return len(a)==len(b) and all(same(x,y) for x,y in zip(a,b))
 if isinstance(a,(int,float)) and not isinstance(a,bool) and isinstance(b,(int,float)) and not isinstance(b,bool):return math.isclose(a,b,abs_tol=1e-9,rel_tol=1e-10)
 return a==b
def validate(packet,scores,ids,physical=True):
 packets=read(packet);ss=read(scores);assert len(packets)==len(ss)==3*len(ids)
 assert len(set(ids))==len(ids)
 lookup={};texts=0
 for q,r in zip(packets,ss):
  t=q['trial'];ident=q['id'];assert ident in ARMS and t in ids and (t,ident) not in lookup
  assert q['language']==('en' if t%9<3 else 'fi') or str(t).startswith('123') # fixtures retain original trial IDs
  assert q['source_hash']==js_hash(q['pt']);assert len(q['pt'])==len(q['S'])==9 and sum(map(len,q['pt']))==1027
  assert all(all(a!=b for a,b in zip(s,s[1:])) for s in q['S'])
  if physical:texts+=verify(q)
  assert same(enc(row_score(q)),r)
  lookup[t,ident]=q
 for t in ids:
  group=[lookup[t,a] for a in ARMS]
  assert len({q['source_hash'] for q in group})==1 and len({q['base_key_hash'] for q in group})==1
  assert all(q['pt']==group[0]['pt'] for q in group)
  b=group[0]['key'];fa=group[1]['key'];ra=group[2]['key']
  assert all(fa[k]==v for k,v in b.items() if k not in ('id','H'))
  assert all(ra[k]==v for k,v in b.items() if k not in ('id','H','actions'))
 return {'packets':len(packets),'characters':texts,'groups':len(ids),'status':'PASS'}
def quant(xs):
 vals=sorted(x for x in xs if x is not None and not math.isnan(x));n=len(vals)
 if not n:return {'n':0,'missing':len(xs),'median':None,'central95':None}
 l=math.ceil(.025*n);h=math.ceil(.975*n)
 return enc({'n':n,'missing':len(xs)-n,'infinite':sum(math.isinf(x) for x in vals),'median':statistics.median(vals),'central95':[vals[l-1],vals[h-1]],'ranks':[l,h]})
def delta(a,b):
 if a is None or b is None:return None
 x=a-b
 return None if math.isnan(x) else x

def aggregate(ss,bootstrap=True):
 by={(q['trial'],q['id']):q for q in ss};ids=sorted({q['trial'] for q in ss});out={};tests={}; pairs={}
 for arm in ARMS:
  out[arm]={}
  for lang in ['all','en','fi']:
   a=[q for q in ss if q['id']==arm and (lang=='all' or q['language']==lang)]
   z={k:quant([dec(q[k]) for q in a]) for k in NAMES}
   z['pooled_counts']=[sum(q['bins'][i] for q in a) for i in range(5)];z['pooled_opportunities']=[sum(q['bin_opportunities'][i] for q in a) for i in range(5)];z['pooled_rates']=[c/o if o else None for c,o in zip(z['pooled_counts'],z['pooled_opportunities'])]
   z['lag_counts']=[sum(q['lag_counts'][i] for q in a) for i in range(64)];z['lag_opportunities']=[sum(q['opportunities'][i] for q in a) for i in range(64)]
   out[arm][lang]=z
 for arm in ARMS[1:]:
  ds=[];pairrows=[]
  for t in ids:
   a=by[t,'TB3'];b=by[t,arm];ea=a['E8_fraction'];eb=b['E8_fraction'];ds.append(Fraction(*ea)-Fraction(*eb) if ea and eb else None)
   pairrows.append({'trial':t,'language':a['language'],**{k:delta(dec(a[k]),dec(b[k])) for k in NAMES}})
  good=[d for d in ds if d is not None];test=sign(good);test['missing']=len(ds)-len(good);test['p']=test['numerator']/test['denominator'];test['floor_pass']=test['holm_floor']<.01;tests[arm]=test
  pairs[arm]={lang:{k:quant([r[k] for r in pairrows if lang=='all' or r['language']==lang]) for k in NAMES} for lang in ['all','en','fi']}
  if bootstrap:
   rng=random.Random(287900000);strata={l:[r for r in pairrows if r['language']==l] for l in ['en','fi']}; samples={k:[] for k in NAMES}
   for _ in range(4096):
    draw=[rng.choice(strata[l]) for l in ['en','fi'] for _ in range(len(strata[l]))]
    for k in NAMES:
     xs=sorted(r[k] for r in draw if r[k] is not None)
     if xs:samples[k].append(statistics.median(xs))
   pairs[arm]['bootstrap']={k:quant(v) for k,v in samples.items()}
 order=sorted(ARMS[1:],key=lambda a:(tests[a]['p'],a));running=0
 for rank,a in enumerate(order):
  running=max(running,min(1,(2-rank)*tests[a]['p']));tests[a]['holm_p']=running
 for a in ARMS[1:]:tests[a]['outcome']='UNRESOLVED' if not tests[a]['floor_pass'] else ('SIGNIFICANT' if tests[a]['holm_p']<.01 else 'NOT SIGNIFICANT')
 return enc({'groups':len(ids),'cells':out,'paired_TB3_minus_arm':pairs,'directional':tests,'eye_marginal_scalars':EYE,'assumption':'Exchangeable independent group direction signs under the null; pairing alone does not establish this.','bootstrap':'4096 stratified whole-triplet resamples; conditional on finite books/source prior.'})
def runnode(ids,dest,mode='draw',secs=8500):
 env=os.environ.copy();env.update(EDIT_NAMESPACE='287000000',NOITA_DATA_ROOT='/Users/vycdev/code/NoitaEyePuzzle',UV_THREADPOOL_SIZE='1',TMPDIR=str(G),XDG_CACHE_HOME=str(G))
 subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(P/'adapter.cjs'),str(ids),str(dest),str(START+10800-1500),mode],env=env,check=True,timeout=secs)

def finalizer(scores,claim,bootstrap=False):
 expected=aggregate(read(scores),bootstrap)
 assert same(expected,claim), 'claimed aggregate differs from reconstructed stream'
 return {'status':'PASS','scores_sha256':sha(scores),'groups':expected['groups']}
