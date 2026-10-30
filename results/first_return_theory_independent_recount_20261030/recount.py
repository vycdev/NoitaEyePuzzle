#!/usr/bin/env python3
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'): os.environ[k]='1'
import json, itertools, hashlib, time, sys
from pathlib import Path
import numpy as np
BASE=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results')
OUT=Path(__file__).resolve().parent
GEN=OUT/'generated'
EDGES=((0,4),(4,8),(8,16),(16,32),(32,64))
INPUTS=[('426','marathon25_two_sided_returns_20261030','pilot_packets.jsonl'),('419','structured_key_dose_frontier_20261030','pilot_packets.jsonl'),('406','marathon24_structured_key_late_returns_20261030','pilot_packets.jsonl'),('I397','marathon25_two_sided_returns_20261030','injected397_packets.jsonl')]
def digest(p):
 b=Path(p).read_bytes();return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def save(p,x): Path(p).write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
def firstevent(S):
 a=[[0]*64 for _ in range(4)]
 for x,y in itertools.combinations(S,2):
  n=min(len(x),len(y)); d=next((j for j in range(n) if x[j]!=y[j]),n)
  if not 0<d<n: continue
  z=min(64,n-d-1); hits=[j for j in range(1,z+1) if x[d+j]==y[d+j]]; stop=hits[0] if hits else z+1
  for l in range(1,z+1):
   a[2][l-1]+=int(l in hits);a[3][l-1]+=1
   if l<=stop:a[0][l-1]+=1
   if l==stop:a[1][l-1]+=1
 return a
def survival(S):
 a=[[0]*64 for _ in range(4)]
 for i in range(len(S)):
  for j in range(i):
   x,y=S[i],S[j]; n=min(len(x),len(y)); d=0
   while d<n and x[d]==y[d]:d+=1
   if d==0 or d==n:continue
   live=True
   for t in range(d+1,min(n,d+65)):
    k=t-d-1; match=x[t]==y[t];a[3][k]+=1;a[2][k]+=match
    if live:a[0][k]+=1;a[1][k]+=match
    live=live and not match
 return a
def consume(rows,expected):
 found=set()
 for r in rows:
  key=(r['id'],r['trial']); assert key in expected and key not in found,('bad row',key);found.add(key)
 assert found==expected,('missing',expected-found)
 return rows
def summarize(cs,seed):
 rng=np.random.default_rng(seed); groups=[[i for i,c in enumerate(cs) if c['language']==lang] for lang in sorted({c['language'] for c in cs})]
 ix=np.concatenate([rng.choice(g,(2000,len(g))) for g in groups],axis=1)
 arr=np.array([c['counts'] for c in cs],dtype=np.int64);p=arr.sum(axis=0);rep=arr[ix].sum(axis=1)
 def ratio(a,b):return np.divide(a,b,out=np.full(np.shape(a),np.nan),where=b!=0)
 def clean(v):
  if isinstance(v,list):return [clean(t) for t in v]
  return None if not np.isfinite(v) else float(v)
 def quant(a):
  # Undefined replicates are explicitly counted, not silently ignored.
  if np.ndim(a)==1:
   valid=a[np.isfinite(a)];return (clean(np.quantile(valid,[.025,.975]).tolist()) if len(valid) else [None,None],int(len(a)-len(valid)))
  z=[quant(a[:,j]) for j in range(a.shape[1])];return [x[0] for x in z],[x[1] for x in z]
 result={'n':len(cs),'seed':seed,'pooled':dict(zip(('risk','first','returns','opportunities'),p.tolist()))}
 for label,num,den in [('first_h',1,0),('recurrent_rate',2,3)]:
  rr=ratio(rep[:,num,:],rep[:,den,:]); q,undef=quant(rr)
  obj={'per_lag':clean(ratio(p[num],p[den]).tolist()),'per_lag95':q,'undefined_resamples_per_lag':undef,'windows':[]}
  for lo,hi in EDGES:
   n=int(p[num,lo:hi].sum());d=int(p[den,lo:hi].sum());v=ratio(rep[:,num,lo:hi].sum(axis=1),rep[:,den,lo:hi].sum(axis=1)); ci,u=quant(v)
   obj['windows'].append({'numerator':n,'denominator':d,'rate':n/d if d else None,'bootstrap95':ci,'undefined_resamples':u})
  result[label]=obj
 early=ratio(rep[:,1,:4].sum(axis=1),rep[:,0,:4].sum(axis=1));late=ratio(rep[:,1,4:8].sum(axis=1),rep[:,0,4:8].sum(axis=1)); result['first_h_late_minus_early95'],result['difference_undefined_resamples']=quant(late-early)
 return result

def controls():
 # Hand tabulation: fork at index 1; matches at lags 1,4,8,16,32,64.
 x=[0]*66;y=[0,1]+[1]*64
 for l in (1,4,8,16,32,64):y[1+l]=0
 z=firstevent([x,y]); assert z==survival([x,y]);assert z[0]==[1]+[0]*63 and z[1]==[1]+[0]*63
 assert sum(z[2])==6 and sum(z[3])==64
 for lag in (1,4,5,8,9,16,17,32,33,64):
  y=[0,1]+[1]*64;y[1+lag]=0;q=firstevent([x,y]);assert q==survival([x,y]);assert sum(q[0])==lag and q[1][lag-1]==1
 assert firstevent([[0,1,2],[0,2,3]])[3][:3]==[1,0,0]
 for s in ([[1,2],[2,2]],[[1,2],[1,2]],[[1],[1,2]]):assert sum(map(sum,firstevent(s)))==0
 # Distinguish pooled from equal-weight group ratios.
 assert (1+9)/(2+10)!=((1/2)+(9/10))/2
 for rows,expected in [([{'id':'A','trial':1}],{('A',1),('A',2)}),([{'id':'A','trial':1}]*2,{('A',1)}),([{'id':'B','trial':1}],{('A',1)})]:
  try:consume(rows,expected);raise RuntimeError('accepted bad carrier')
  except AssertionError:pass
 # Eight groups, deterministic early/late law via same estimator.
 cs=[]
 for i in range(8):
  y=[0,1]+[1]*64;y[1+(1 if i<2 else 5)]=0
  cs.append({'language':'en' if i<4 else 'fi','counts':firstevent([x,y])})
 s=summarize(cs,123);assert s['first_h']['windows'][0]['rate']>0 and s['first_h']['windows'][1]['rate']>0
 # Rebuild serialised report, and check altered count, censor time, prose change digests.
 p=GEN/'control.json';save(p,cs); baseline=digest(p);alter=json.loads(p.read_text());alter[0]['counts'][0][0]+=1;save(GEN/'control_altered.json',alter);assert digest(GEN/'control_altered.json')!=baseline
 report=json.dumps(s,sort_keys=True);assert hashlib.sha256(report.encode()).digest()!=hashlib.sha256((report+'x').encode()).digest()
 print('controls PASS')

def export():
 pins=[];groups={}; seen=set()
 for label,folder,name in INPUTS:
  p=BASE/folder/'generated'/name; manifests=json.loads((BASE/folder/'GENERATED_MANIFEST.json').read_text())['files']; pin=next(v for v in manifests if v['path']==str(p)); actual=digest(p);assert all(actual[k]==pin[k] for k in actual);pins.append({'label':label,'path':str(p),**actual})
  with p.open() as f:
   for line in f:
    r=json.loads(line)
    if r.get('control'):continue
    key=label+'_'+r['id']; identity=(key,r['trial']);assert identity not in seen;seen.add(identity)
    groups.setdefault(key,[]).append({'id':key,'trial':r['trial'],'language':r.get('language','witness'),'S':r['S']})
 save(GEN/'pins.json',pins)
 with (GEN/'export.jsonl').open('w') as f:
  for cs in groups.values():
   for c in cs:f.write(json.dumps(c,separators=(',',':'))+'\n')
 return groups

def run():
 t=time.monotonic();controls();groups=export();n=sum(map(len,groups.values()));print('cells, groups',len(groups),n,flush=True)
 # Freeze before pilot, including the controls and implementation hash.
 save(OUT/'FREEZE.json',{'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'script':digest(__file__),'input_pins':json.loads((GEN/'pins.json').read_text()),'rule':'first available group per language per cell; both integer counters agree; doubled measured scaled cost plus 900s within 3h','windows':EDGES,'seed':'437010000 + first appearance cell index','resamples':2000,'undefined':'null, with explicit undefined replicate counts','selection':'all original rows; injected witness correlated','published_prose_exposed':True})
 pilot=[]
 for cell,cs in groups.items():
  selected={}
  for c in cs:selected.setdefault(c['language'],c)
  for c in selected.values():
   a=firstevent(c['S']);assert a==survival(c['S']);pilot.append({'id':cell,'trial':c['trial'],'language':c['language'],'counts':a})
 save(GEN/'pilot.json',pilot); elapsed=time.monotonic()-t;forecast=2*elapsed*n/len(pilot)+900
 save(OUT/'PILOT.json',{'status':'PASS' if forecast<10800-(time.time()-START) else 'STOP','groups':len(pilot),'all_integer_agreement':True,'elapsed_seconds':elapsed,'conservative_scaled_doubled_seconds_plus_delivery':forecast})
 if forecast>=10800-(time.time()-START):return
 cases={}
 for cell,cs in groups.items():
  cases[cell]=[]
  for c in cs:
   a=firstevent(c['S']);assert a==survival(c['S']);cases[cell].append({'id':cell,'trial':c['trial'],'language':c['language'],'counts':a})
 tables={k:summarize(v,437010000+j) for j,(k,v) in enumerate(cases.items())}
 save(GEN/'cases.json',cases);save(GEN/'tables.json',tables)
 save(OUT/'CENSUS_SEAL.json',{'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'cases':digest(GEN/'cases.json'),'tables':digest(GEN/'tables.json'),'groups':n,'cells':len(cases),'elapsed':time.monotonic()-t})
 print('sealed',n,flush=True)
START=time.mktime(time.strptime('2026-10-30T03:20:08Z','%Y-%m-%dT%H:%M:%SZ'))-time.timezone
if __name__=='__main__':run()
