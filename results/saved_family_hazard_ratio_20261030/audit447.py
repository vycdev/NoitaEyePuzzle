#!/usr/bin/env python3
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'): os.environ[k]='1'
import json, re, hashlib, itertools, time, sys, pathlib, shutil, statistics
import numpy as np
P=pathlib.Path(__file__).resolve().parent; G=P/'generated'; G.mkdir(exist_ok=True)
A=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/discriminator_ceiling_v3_20261029')
B=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/k0_source_side_lateness_20261030')
REF=124/175; SEED=447000000; DEC=json.JSONDecoder()
def dump(x): return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n'
def write(p,x): pathlib.Path(p).write_text(dump(x))
def sha(p):
 h=hashlib.sha256()
 with open(p,'rb') as f:
  for b in iter(lambda:f.read(1048576),b''): h.update(b)
 return h.hexdigest()
def tick(s):
 with open(P/'CLOCK.jsonl','a') as f: f.write(dump({'stage':s,'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'elapsed_seconds':round(time.monotonic()-START,3)}))
def field(line,k):
 m=re.search(r'"'+re.escape(k)+r'"\s*:\s*',line)
 if not m: raise ValueError(k)
 return DEC.raw_decode(line,m.end())[0]
def direct(S):
 out=[[0]*64 for _ in range(4)]; pairs=[]
 for a,b in itertools.combinations(S,2):
  d=0
  while d<min(len(a),len(b)) and a[d]==b[d]: d+=1
  if d==0 or d==min(len(a),len(b)): continue
  n=min(64,min(len(a),len(b))-1-d); ev=next((l for l in range(1,n+1) if a[d+l]==b[d+l]),None)
  pairs.append([d,n,ev]);
  for l in range(1,n+1):
   out[2][l-1]+=a[d+l]==b[d+l]; out[3][l-1]+=1
   if ev is None or l<=ev: out[0][l-1]+=1; out[1][l-1]+=ev==l
 return out,pairs
def survival(S):
 out=[[0]*64 for _ in range(4)]
 for a,b in itertools.combinations(S,2):
  d=0
  for x,y in zip(a,b):
   if x!=y: break
   d+=1
  if not 0<d<min(len(a),len(b)): continue
  live=True
  for l in range(1,65):
   if d+l>=min(len(a),len(b)): break
   eq=a[d+l]==b[d+l]; out[3][l-1]+=1; out[2][l-1]+=eq
   if live: out[0][l-1]+=1; out[1][l-1]+=eq
   live=live and not eq
 return out
def count(rec):
 c,p=direct(rec['S']); assert c==survival(rec['S']); return dict(id=rec['id'],trial=rec['trial'],language=rec['language'],S=rec['S'],counts=c,pairs=p)
def sums(c): return [sum(x[:4]) for x in c]+[sum(x[4:8]) for x in c]
def metrics(c):
 r,e,rr,ro,R,E,RR,RO=sums(c); h=e/r if r else None; H=E/R if R else None
 return {'h1':h,'h2':H,'diff':h-H if h is not None and H is not None else None,'ratio':h/H if h is not None and H not in (None,0) else None,'recurrent_ratio':(rr/ro)/(RR/RO) if ro and RO and RR else None,'zero_numerator':r>0 and e==0,'zero_late_events':R>0 and E==0,'no_risk':r==0 or R==0}
def quant(x):
 x=sorted(v for v in x if v is not None)
 if not x:return None
 return [float(np.quantile(x,.025)),float(np.median(x)),float(np.quantile(x,.975))]
def aggregate(rows,seed,n=20000):
 m=[metrics(x['counts']) for x in rows]; c=np.array([x['counts'] for x in rows],dtype=np.int32); nrows=len(rows)
 pools=[np.array([i for i,x in enumerate(rows) if x['language']==lang],dtype=int) for lang in ('EN','FI')]; assert all(len(x)>0 for x in pools)
 rng=np.random.default_rng(seed); ix=np.concatenate([rng.choice(x,size=(n,len(x)),replace=True) for x in pools],axis=1)
 boot=[]
 for z in ix: boot.append(metrics(c[z].sum(axis=0).tolist()))
 pooled=metrics(c.sum(axis=0).tolist()); finite=[x['ratio'] for x in m if x['ratio'] is not None]
 result={'n':nrows,'languages':{k:sum(x['language']==k for x in rows) for k in ('EN','FI')},'per_group':{k:quant([x[k] for x in m]) for k in ('h1','h2','diff','ratio','recurrent_ratio')},'fraction':{k:sum(x[k] for x in m)/nrows for k in ('zero_numerator','zero_late_events','no_risk')},'finite_ratio_fraction':len(finite)/nrows,'rank_conditional_finite':{'lower_le':sum(v<=REF for v in finite)/len(finite) if finite else None,'upper_ge':sum(v>=REF for v in finite)/len(finite) if finite else None,'denominator':len(finite)},'pooled':pooled,'bootstrap':{k:{'interval':quant([x[k] for x in boot]),'undefined_fraction':sum(x[k] is None for x in boot)/n} for k in ('h1','h2','diff','ratio','recurrent_ratio')}}
 return result,ix.tolist()
def report(res):
 s='# Frozen numerical report\n\nPublished first-return reference 124/175 = %.9f; recurrent reference 4/11 = %.9f.\n\n'%(REF,4/11)
 for k,v in res.items():
  s+=f"## {k}\n\nGroups {v['n']}, language quotas {v['languages']}. Per-group [2.5%%, median, 97.5%%]: {dump(v['per_group']).strip()}\n\n"
  s+=f"Undefined/accounting {dump(v['fraction']).strip()}, finite ratio fraction {v['finite_ratio_fraction']:.9f}, conditional finite lower/upper ranks {dump(v['rank_conditional_finite']).strip()}.\n\n"
  s+=f"Pooled {dump(v['pooled']).strip()}; stratified whole-group bootstrap [2.5%, median, 97.5%] and undefined fractions {dump(v['bootstrap']).strip()}.\n\n"
 return s

def validate(rows, expected):
 ids=[(r['id'],r['trial']) for r in rows]; assert len(ids)==len(set(ids)) and set(ids)==set(expected)
 for r in rows:
  assert r==count({k:r[k] for k in ('id','trial','language','S')})
def build(rows,dest,n=20000):
 dest=pathlib.Path(dest); dest.mkdir(parents=True,exist_ok=True)
 write(dest/'rows.json',rows); res={}; draws={}
 for j,k in enumerate(('K0','TB3','LF4','NAT')):
  subset=[r for r in rows if r['id']==k]; res[k],draws[k]=aggregate(subset,SEED+j,n)
 write(dest/'summary.json',res); write(dest/'draws.json',draws); (dest/'report.md').write_text(report(res)); return res

def check_rebuild(rows, dest, n=20000):
 tmp=G/'empty_rebuild'; shutil.rmtree(tmp,ignore_errors=True); build(rows,tmp,n)
 for fn in ('rows.json','summary.json','draws.json','report.md'): assert (tmp/fn).read_bytes()==(dest/fn).read_bytes(),fn

def controls():
 # All boundary returns, post-event recurrence, unequal length, and exclusion cases.
 for lag in (1,4,5,8,9,64,None):
  a=list(range(80)); b=a[:2]+[999]+list(range(1000,1077));
  if lag: b[2+lag]=a[2+lag]
  if lag==4: b[8]=a[8]
  c,p=direct([a,b]); assert c==survival([a,b]); assert p[0][2]==lag
  if lag==4: assert c[1][3]==1 and c[0][5]==0 and c[2][5]==1
 assert direct([[1,2],[9,2]])[1]==[] and direct([[1,2],[1,2]])[1]==[]
 assert direct([[1,2,3],[1,9]])[0]==[[0]*64 for _ in range(4)]
 assert metrics([[0]*64 for _ in range(4)])['ratio'] is None
 # 64 groups per family plus eight NAT, two languages: early->late shift survives full renderer.
 def group(k,i,lag):
  a=list(range(75)); b=a[:1]+[1000+i]+list(range(2000,2073)); b[1+(lag if i%2==0 else 7)]=a[1+(lag if i%2==0 else 7)]
  return count(dict(id=k,trial=i,language=('EN' if i%2==0 else 'FI'),S=[a,b]))
 early=[group(k,i,2) for k,n in [('K0',64),('TB3',64),('LF4',64),('NAT',8)] for i in range(n)]
 late=[group(k,i,6) for k,n in [('K0',64),('TB3',64),('LF4',64),('NAT',8)] for i in range(n)]
 e=build(early,G/'control_early',100); l=build(late,G/'control_late',100); check_rebuild(early,G/'control_early',100)
 assert e['K0']['pooled']['h1']>l['K0']['pooled']['h1'] and e['K0']['pooled']['h2']<l['K0']['pooled']['h2']; assert (G/'control_early/report.md').read_text()!=(G/'control_late/report.md').read_text()
 exp=[(r['id'],r['trial']) for r in early]; validate(early,exp)
 import copy
 rejected=[]
 for mode in ('S','counts','pairs','id','missing','duplicate'):
  z=copy.deepcopy(early)
  if mode=='S':z[0]['S'][0][3]+=1
  if mode=='counts':z[0]['counts'][0][0]+=1
  if mode=='pairs':z[0]['pairs'][0][1]+=1
  if mode=='id':z[0]['id']='LF4'
  if mode=='missing':z.pop()
  if mode=='duplicate':z.append(z[0])
  # Serialized and freshly hashed corruption still fails semantic recomputation/identity.
  write(G/'corrupt.json',z); sha(G/'corrupt.json')
  try:validate(json.loads((G/'corrupt.json').read_text()),exp)
  except (AssertionError,ValueError):rejected.append(mode)
 assert len(rejected)==6
 x=(G/'control_early/report.md').read_text()+'changed prose'; assert hashlib.sha256(x.encode()).hexdigest()!=sha(G/'control_early/report.md')
 return {'status':'PASS','boundary_lags':[1,4,5,8,9,64],'unequal_and_excluded':True,'later_recurrence':True,'no_return_zero_risk_zero_late':True,'planned_size_groups':200,'shift_early':e['K0']['pooled'],'shift_late':l['K0']['pooled'],'corruptions_rejected':rejected+['report prose'],'empty_rebuild':True}

def load():
 paths=[(A/'generated/test_jobs.json','fc0fee592077c373bfea0e58231420e701fc32782f8a347aee8b83394a913212'),(A/'generated/test_packets.jsonl','44775ce0546b9cd5da8ebfaa0fa361e378d1412e444bbc3fdb9a1db4c9ed3e25'),(B/'generated/pilot/packets.jsonl','54f603c4075b215a6b4fcb4fea1f59cfefa525400037bad1280298bbf3391832')]
 for p,h in paths: assert sha(p)==h,(p,sha(p))
 jobs=json.loads(paths[0][0].read_text()); expected=[(x['id'],x['trial']) for x in jobs if x['id'] in ('K0','TB3','LF4')]; assert len(expected)==192 and len(set(expected))==192
 nat=json.loads((B/'PILOT_PROTOCOL.json').read_text())['trials']; assert len(nat)==8; expected += [('NAT',i) for i in nat]
 out=[]
 for path,kind in [(paths[1][0],'ref'),(paths[2][0],'nat')]:
  with open(path) as f:
   for line in f:
    k=field(line,'id'); trial=field(line,'trial')
    if (k,trial) not in expected: continue
    if kind=='nat' and field(line,'control'):continue
    out.append({x:field(line,x) for x in ('id','trial','language','S')})
 assert len(out)==200 and len({(x['id'],x['trial']) for x in out})==200
 out.sort(key=lambda x:(x['id'],x['trial'])); return out,expected

def main():
 global START
 START=time.monotonic(); tick('start controls')
 c=controls(); write(P/'CONTROLS.json',c); tick('controls complete')
 write(P/'FREEZE.json',{'code_sha256':sha(__file__),'controls_sha256':sha(P/'CONTROLS.json'),'seed':SEED,'bootstrap':20000,'reference': '124/175','undefined':'no pseudocount; no-risk or zero late hazard => undefined; report mass, finite conditional summaries','selector':'manifest-pinned 346 test jobs K0/TB3/LF4; 398 protocol NAT original trials','bootstrap_unit':'whole group by language','quantiles':'linear 2.5%, median, 97.5%','rank':'inclusive <= and >= among finite; report finite mass','stop':'any counter/control failure or forecast beyond cap minus 1200s'})
 tick('freeze complete before pilot'); data,expected=load(); tick('input projection complete before pilot')
 pilot=[]
 for k in ('K0','TB3','LF4','NAT'):
  for lang in ('EN','FI'):
   pilot += [x for x in data if x['id']==k and x['language']==lang][: (4 if k=='NAT' else 2)]
 t=time.monotonic(); rows=[count(x) for x in pilot]; build(rows,G/'pilot',20000); check_rebuild(rows,G/'pilot',20000); elapsed=time.monotonic()-t
 forecast=2*elapsed*(200/len(rows))+1200
 write(P/'PILOT.json',{'groups':len(rows),'elapsed_seconds':elapsed,'doubled_full_forecast_plus_reserve_seconds':forecast,'counter_agreement':True,'remaining_cap_seconds':10800-(time.monotonic()-START),'advance':forecast<10800-(time.monotonic()-START)})
 tick('pilot checkpoint'); assert forecast<10800-(time.monotonic()-START)
 tick('full census start'); rows=[count(x) for x in data]; validate(rows,expected); res=build(rows,G/'full'); tick('full census and bootstrap checkpoint'); check_rebuild(rows,G/'full'); tick('empty rebuild checkpoint')
 write(P/'SUMMARY.json',res); (P/'NUMERICAL_REPORT.md').write_text(report(res));
 write(P/'REBUILD.json',{'status':'PASS','compared':['projected group S and all risk/event/recurrent/censor records','20000 selection indices per cohort','summary and undefined mass','numerical report'],'code_sha256':sha(__file__)})
 tick('finish')
if __name__=='__main__': main()
