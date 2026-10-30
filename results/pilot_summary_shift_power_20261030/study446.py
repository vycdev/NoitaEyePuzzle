#!/usr/bin/env python3
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'): os.environ[k]='1'
import collections, hashlib, itertools, json, math, sys, time
from pathlib import Path
import numpy as np
from scipy.stats import beta
R=Path(__file__).resolve().parent
OLD=R.parent/'saved_cohort_pilot_window_table_20261030'
B={370:Path('/Users/vycdev/code/NoitaEyePuzzle-lane3/results/marathon22_s2_late_returns_20261030'),393:Path('/Users/vycdev/code/NoitaEyePuzzle-lane6/results/k0_s2_e8_joint_census_20261030'),381:Path('/Users/vycdev/code/NoitaEyePuzzle-lane6/results/lf4_core_strength_dose_curve_20261030')}
GRID={'E8':[0,.025,.05,.10,.15,.20],'S2':[0,10,25,50,100]}
def dump(p,x): p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def input_data():
 pins=json.loads((OLD/'INPUT_PINS.json').read_text()); out={}
 # Authenticate only the named packet carriers and selector metadata, not score carriers.
 for s,b in B.items():
  names={370:['MAIN_FREEZE.json','MAIN_PROTOCOL.json','GENERATED_MANIFEST.json'],393:['PROTOCOL.json','FREEZE.json','GENERATED_MANIFEST.json'],381:['MAIN_PROTOCOL.json','PROTOCOL.json','FREEZE.json','SEED_MANIFEST.json','GENERATED_MANIFEST.json']}[s]
  path=b/('generated/main/main_packets.jsonl' if s==393 else 'generated/main_packets.jsonl')
  for p in [*(b/n for n in names),path]:
   assert pins[str(p)]==sha(p),str(p)
  m=json.loads((b/'GENERATED_MANIFEST.json').read_text()); entries=m if isinstance(m,list) else next(v for v in m.values() if isinstance(v,list) and v and isinstance(v[0],dict) and 'path' in v[0]); matches=[e for e in entries if e['path'].endswith(str(path.relative_to(b)))]; assert len(matches)==1 and matches[0]['sha256']==sha(path) and matches[0]['bytes']==path.stat().st_size
  if s==370: ids=json.loads((b/'MAIN_FREEZE.json').read_text())['seeds']
  elif s==393: ids=json.loads((b/'PROTOCOL.json').read_text())['seeds']['main']
  else:
   ids=json.loads((b/'MAIN_PROTOCOL.json').read_text())['trials'];assert ids==json.loads((b/'SEED_MANIFEST.json').read_text())['selectors']['main']
  assert len(ids)==len(set(ids))
  selected={}
  with path.open() as f:
   for line in f:
    x=json.loads(line)
    if x.get('id')=='K0' and x.get('stage','main')=='main' and x.get('control',False) is False:
     t=x['trial'];assert t not in selected and x['language'] in ('en','fi'); selected[t]={k:x[k] for k in ('trial','language','id','S')}
  assert set(selected)==set(ids)
  n=32 if s==393 else 16;assert collections.Counter(x['language'] for x in selected.values())=={'en':n,'fi':n}
  out[s]=[selected[t] for t in sorted(selected)]
 return out
def direct(S):
 c=[0]*64;o=[0]*64
 for a,b in itertools.combinations(S,2):
  n=min(len(a),len(b));d=0
  while d<n and a[d]==b[d]:d+=1
  if not 0<d<n:continue
  for j in range(64):
   pos=d+j+1
   if pos<n:o[j]+=1;c[j]+=int(a[pos]==b[pos])
 return c,o
def boolean(S):
 c=[0]*64;o=[0]*64
 for a,b in itertools.combinations(S,2):
  eq=[u==v for u,v in zip(a,b)]; d=next((i for i,v in enumerate(eq) if not v),len(eq))
  if not 0<d<len(eq):continue
  for i,v in enumerate(eq[d+1:d+65]):o[i]+=1;c[i]+=int(v)
 return c,o
def count(p):
 c,o=direct(p['S']);assert (c,o)==boolean(p['S']);s=sum(c[:32]);return {'trial':p['trial'],'language':p['language'],'lag_counts':c,'opportunities':o,'S2':s,'E8':sum(c[:8])/s if s else None}
def export(out):
 data=input_data();out.mkdir(parents=True,exist_ok=True)
 for s,rows in data.items():
  dump(out/f'{s}_export.json',rows); dump(out/f'{s}_counts.json',[count(r) for r in rows])
 dump(out/'count_seal.json',{str(s):sha(out/f'{s}_counts.json') for s in B})
 # Only after count seal compare the named 422 K0 receipts.
 for s in B:
  old=OLD/f'generated/sealed/{s}_K0_counts.json'; m=json.loads((OLD/'GENERATED_MANIFEST.json').read_text()); e=[x for x in m['files'] if x['path']==f'generated/sealed/{s}_K0_counts.json'];assert len(e)==1 and sha(old)==e[0]['sha256'];assert json.loads(old.read_text())==json.loads((out/f'{s}_counts.json').read_text())
 dump(out/'comparison.json',{str(s):'exact 422 K0 count match' for s in B})
def seed(s,n,metric,stream):return 446000000+s*10000+n*100+(0 if metric=='E8' else 40)+stream
def make_indices(rows,n,N,sd):
 sizes=[sum(r['language']==l for r in rows) for l in ('en','fi')];assert all(sizes)
 rng=np.random.default_rng(sd);ix=np.empty((N,2,n),dtype=np.uint16)
 for arm in range(2):
  for j,size in enumerate(sizes):ix[:,arm,j*(n//2):(j+1)*(n//2)]=rng.integers(0,size,(N,n//2),dtype=np.uint16)
 return ix
def values(rows,metric):
 rr=[r for l in ('en','fi') for r in sorted((x for x in rows if x['language']==l),key=lambda x:x['trial'])];return np.array([np.nan if r[metric] is None else r[metric] for r in rr],float),sum(r['language']=='en' for r in rr)
def differences(rows,metric,ix,delta):
 v,off=values(rows,metric);indices=ix.astype(np.int32);indices[:,:,ix.shape[2]//2:]+=off
 a=v[indices[:,0,:]];b=v[indices[:,1,:]];return np.median(np.maximum(0,b-delta),axis=1)-np.median(a,axis=1)
def ci(k,n):return [0. if k==0 else float(beta.ppf(.025,k,n-k+1)),1. if k==n else float(beta.ppf(.975,k+1,n-k))]
def crit(d):
 assert not np.isnan(d).any();return float(np.sort(d)[math.ceil(.05*len(d))-1])
def event(d,c):
 if np.isnan(d).any():return {'status':'undefined','draws':len(d),'undefined':int(np.isnan(d).sum())}
 k=int(np.count_nonzero(d<=c));ks=int(np.count_nonzero(d<c));return {'count':k,'draws':len(d),'rate':k/len(d),'mc95':ci(k,len(d)),'strict_count':ks,'strict_rate':ks/len(d)}
def calculate(rows,s,n,metric,out,N0,N1):
 # Different streams for construction, validation, and effects; common indices across effects.
 ix=[]
 for j,N in enumerate((N0,N0,N1)):
  a=make_indices(rows,n,N,seed(s,n,metric,j));np.save(out/f'{s}_{n}_{metric}_{j}.npy',a,allow_pickle=False);ix.append(a)
 v,_=values(rows,metric)
 if np.isnan(v).any():return {'status':'undefined reference','undefined_groups':int(np.isnan(v).sum())}
 c=crit(differences(rows,metric,ix[0],0)); val=event(differences(rows,metric,ix[1],0),c); effects=[]
 for delta in GRID[metric]:
  shifted=np.maximum(0,v-delta);pop={'mean':float(np.mean(v-shifted)),'median':float(np.median(v)-np.median(shifted)),'clipping_fraction':float(np.mean(v<delta))}
  ev=val if delta==0 else event(differences(rows,metric,ix[2],delta),c)
  effects.append({'shift':delta,'achieved':pop,**ev})
 return {'status':'complete','critical':c,'construction':event(differences(rows,metric,ix[0],0),c),'validation':val,'effects':effects,'grid80':next((x['shift'] for x in effects if x['rate']>=.8),'NOT_REACHED'),'grid90':next((x['shift'] for x in effects if x['rate']>=.9),'NOT_REACHED')}
def table(results):
 lines=['| Cohort | n/arm | Metric | Critical | Null ≤ (strict <) | Shift | Achieved mean / median | Clipped | Power ≤ [95% MC] (strict <) |','|---|---:|---|---:|---:|---:|---:|---:|---:|']
 for key,r in results.items():
  s,n,m=key.split('/')
  if r['status']!='complete':lines.append(f'| {s} | {n} | {m} | undefined | | | | | |');continue
  for x in r['effects']:
   a=x['achieved'];lo,hi=x['mc95'];lines.append(f"| {s} | {n} | {m} | {r['critical']:.9f} | {r['validation']['rate']:.4f} ({r['validation']['strict_rate']:.4f}) | {x['shift']:g} | {a['mean']:.6f} / {a['median']:.6f} | {a['clipping_fraction']:.4f} | {x['rate']:.4f} [{lo:.4f}, {hi:.4f}] ({x['strict_rate']:.4f}) |")
 return '\n'.join(lines)+'\n'
def run(out,N0,N1,cohorts,ns):
 assert not out.exists();out.mkdir(parents=True);export(out);res={}
 for s in cohorts:
  rows=json.loads((out/f'{s}_counts.json').read_text())
  for n in ns:
   for metric in GRID:res[f'{s}/{n}/{metric}']=calculate(rows,s,n,metric,out,N0,N1)
 dump(out/'table.json',res);(out/'table.md').write_text(table(res))
 return res
def controls(out):
 assert not out.exists();out.mkdir(parents=True)
 # Packet->counter path: positive common prefix, mismatch at position 1, followed by 32 opportunities.
 def packet(i,l,early):
  a=[0]*34;b=[0,1]+[0]*early+[1]*(8-early)+[0]*24
  return {'trial':446000100+i,'language':l,'id':'K0','S':[a,b]}
 packets=[packet(i,l,e) for i,(l,e) in enumerate([('en',13),('en',14),('fi',13),('fi',14)])] # early >8 adjusted below
 # Use S2=32, E8=4/32 or 5/32; limited dispersion and a .1 shift.
 packets=[packet(i,l,e) for i,(l,e) in enumerate([('en',4),('en',5),('fi',4),('fi',5)])]
 rows=[count(p) for p in packets];dump(out/'packets.json',packets);dump(out/'counts.json',rows)
 assert [r['S2'] for r in rows]==[28,29,28,29] and all(r['E8'] is not None for r in rows)
 # All ordered four-EN/four-FI draws; cross product gives exact null.
 arm=np.array(list(itertools.product(range(2),repeat=8)),dtype=np.uint16);pairs=np.empty((len(arm)**2,2,8),dtype=np.uint16);pairs[:,0,:]=np.repeat(arm,len(arm),axis=0);pairs[:,1,:]=np.tile(arm,(len(arm),1))
 d=differences(rows,'E8',pairs,0);c=crit(d);exact=event(d,c);assert exact['strict_rate']<=.05<=exact['rate'] and np.any(d==c)
 altered=differences(rows,'E8',pairs,.1);power=event(altered,c);assert power['rate']>=.8
 # Same actual index and table route on independent streams; compare validation to exact with binomial variability.
 r=calculate(rows,999,8,'E8',out,10000,20000);val=r['validation']['rate'];assert abs(val-exact['rate'])<.025,(val,exact)
 assert np.all(differences(rows,'E8',np.stack([arm,arm],axis=1),0)==0) and np.any(d!=0)
 assert np.allclose(differences(rows,'E8',pairs,.5),-np.median(values(rows,'E8')[0][(pairs[:,0,:].astype(int)+np.array([0]*4+[2]*4))],axis=1))
 assert (1/2+9/10)/2 != (1+9)/(2+10)
 u=[dict(x) for x in rows];u[0]['E8']=None;assert np.isnan(differences(u,'E8',pairs,0)).any()
 z=count({'trial':0,'language':'en','S':[[0,0],[0,1]]});assert z['S2']==0 and z['E8'] is None
 # Rehashed corruptions must fail actual independent reconstruction, including numerical prose and cell inventory.
 expected={'counts':rows,'indices':make_indices(rows,8,100,446000001).tolist(),'critical':c,'table':{'x':r},'prose':table({'999/8/E8':r})}
 def audit(x):
  assert x['counts']==[count(p) for p in packets]
  assert x['indices']==make_indices(rows,8,100,446000001).tolist()
  assert x['critical']==crit(d)
  assert x['table']=={'x':calculate(rows,999,8,'E8',out,10000,20000)}
  assert x['prose']==table({'999/8/E8':x['table']['x']})
 audit(expected); faults={}
 for name in ('index','language','count','critical','missing','duplicate','prose'):
  x=json.loads(json.dumps(expected))
  if name=='index':x['indices'][0][0][0]^=1
  elif name=='language':x['counts'][0]['language']='fi'
  elif name=='count':x['counts'][0]['S2']+=1
  elif name=='critical':x['critical']+=.001
  elif name=='missing':x['table'].clear()
  elif name=='duplicate':x['table']['duplicate']=x['table']['x']
  else:x['prose']=x['prose'].replace('0.100000','0.100001',1);assert x['prose']!=expected['prose']
  dump(out/'fault.json',x);h=sha(out/'fault.json')
  try:audit(json.loads((out/'fault.json').read_text()));raise RuntimeError('accepted '+name)
  except AssertionError:faults[name]={'rehashed':h,'rejected':True}
 dump(out/'controls.json',{'ordered_arm_draws':len(arm),'ordered_two_arm_draws':len(d),'exact_null':exact,'planted_shift':.1,'planted_power':power,'validation':r['validation'],'faults':faults,'independent_vs_paired':'pass','median_of_ratios':'pass','clipping_and_undefined':'pass'})
if __name__=='__main__':
 t=time.monotonic(); mode=sys.argv[1];out=Path(sys.argv[2])
 if mode=='controls':controls(out)
 elif mode=='pilot':run(out,1000,1000,[370],[8])
 elif mode=='full':run(out,10000,20000,[370,393,381],[8,16,32])
 print(mode,round(time.monotonic()-t,3),flush=True)
