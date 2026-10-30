#!/usr/bin/env python3
"""Step 537 bounded synthetic audit. One process, one numerical thread."""
import os
for v in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'): os.environ[v]='1'
import json, hashlib, math, itertools, time, sys, csv, copy
from pathlib import Path
from fractions import Fraction
from collections import Counter
import numpy as np
ROOT=Path(__file__).resolve().parent
OLD=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/rising_hazard_theory_20261030')
PFX=[24,24,2,2,2,2,2,2,24,2,2,2,2,2,2,2,2,2,2,2,2,5,5,5,5,5,5,9,9,9,5,5,5,20,20,20]
PAIRS=[(a,b,d) for (a,b),d in zip(itertools.combinations(range(9),2),PFX)]
LENS=[98,102,117,101,136,123,118,119,113]
SPLITS=[2,5,9,20,24]
def save(path,x): Path(path).write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def load(p): return json.loads(Path(p).read_text())
def stamp(label,**k):
 with (ROOT/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(dict(stage=label,utc=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),monotonic=time.monotonic(),**k))+'\n')
def validkey(k):
 U=k['actions'];r=k['read'];n=len(k['deck']);a=len(r)
 assert sorted(k['deck'])==list(range(n)) and len(set(r))==a and all(0<=x<n for x in r)
 assert len(U)==a and all(sorted(u)==list(range(n)) for u in U)
 assert all(U[x][r[y]]!=r[x] for x in range(a) for y in range(a))
def physical(k,pt):
 out=[]
 for seq in pt:
  deck=k['deck'][:]; row=[]
  for a in seq:
   row.append(deck[k['read'][a]]);deck=[deck[i] for i in k['actions'][a]]
  assert all(x!=y for x,y in zip(row,row[1:]));out.append(row)
 return out
def literal_counts(s):
 early=sum(int(s[i][d+h]==s[j][d+h]) for i,j,d in PAIRS for h in range(1,5))
 late=0
 for h in range(5,9):
  for i,j,d in PAIRS: late+=int(s[i][d+h]==s[j][d+h])
 return early,late
def pair_step(H,U,diff):
 # H[x,y] = probability two decks carry the same label at sites x,y.
 # After actions a,b, a new site x contains the former site U_a[x].
 a=len(U);n=U.shape[1];same=np.zeros((n,n))
 for u in U:same+=H[np.ix_(u,u)]
 same/=a
 if not diff:return same
 avg=np.zeros((n,n))
 # Product of average permutation operators includes diagonal letter pairs.
 M=np.zeros((n,n));np.add.at(M,(np.tile(np.arange(n),a),U.ravel()),1/a)
 avg=M@H@M.T
 return (a*avg-same)/(a-1)
def reward(H,r,diff):
 Q=H[np.ix_(r,r)]; a=len(r)
 return (float(Q.sum()-np.trace(Q))/(a*(a-1))) if diff else float(np.trace(Q)/a)
def expected(k,events,T=32):
 U=np.asarray(k['actions'],dtype=int);r=k['read'];n=len(k['deck']);v=np.zeros(T)
 for d in SPLITS:
  H=pair_step(np.eye(n),U,True)
  for h in range(1,T+1):
   different=d+h in events
   v[h-1]+=PFX.count(d)*reward(H,r,different)
   if h<T:H=pair_step(H,U,different)
 return v.tolist()
def bounds(n,width,alpha=.025):
 return width*math.sqrt(math.log(2/alpha)/(2*n))
def required(g,width=1,alpha=.025,power=.8):
 if g<=0:return None
 raw=2*width*width*max(math.log(1/alpha),math.log(1/(1-power)))/(g*g)
 return 2*math.ceil(raw/2)
def toykey():
 n=7;r=[0,2,4];U=[]
 for x,y in [(1,3),(3,5),(1,5)]:
  p=list(range(n));p[x],p[y]=p[y],p[x]
  U.append([p[(i+1)%n] for i in range(n)])
 return dict(deck=list(range(n)),read=r,actions=U)
def brute_pair(k,law):
 # Enumerate complete paths of letter pairs with exact rational weights.
 paths=[(k['deck'][:],k['deck'][:],Fraction(1),[])]
 for tick in law:
  out=[]
  for da,db,p,hits in paths:
   for a,b,w in tick:
    hit=int(da[k['read'][a]]==db[k['read'][b]])
    out.append(([da[x] for x in k['actions'][a]],[db[x] for x in k['actions'][b]],p*w,hits+[hit]))
  paths=out
 return [sum((p*h[t] for _,_,p,h in paths),Fraction(0)) for t in range(len(law))],len(paths)
def toy():
 k=toykey();validkey(k); A=3
 distinct=[(a,b,Fraction(1,6)) for a in range(3) for b in range(3) if a!=b]
 same=[(a,a,Fraction(1,3)) for a in range(3)]
 unequal=[(0,1,Fraction(1,3)),(1,2,Fraction(2,3))]
 nonuniform=[(0,0,Fraction(1,4)),(1,1,Fraction(1,4)),(2,2,Fraction(1,2))]
 cases=[ [distinct]+[same]*8, [distinct,same,distinct]+[same]*6, [unequal]+[nonuniform]*8 ]
 checks=[]
 for law in cases:
  brute,paths=brute_pair(k,law);H=np.eye(7);got=[]
  for tick in law:
   got.append(sum(float(w)*H[k['read'][a],k['read'][b]] for a,b,w in tick))
   H=sum(float(w)*H[np.ix_(k['actions'][a],k['actions'][b])] for a,b,w in tick)
  err=max(abs(float(x)-y) for x,y in zip(brute,got));assert err<1e-12
  checks.append(dict(paths=paths,expected=[str(x) for x in brute],max_error=err))
 # Three bodies: t0 all distinct, then shared iid letters for three ticks.
 # Count all three pairs and three post-fork ticks as one group.
 dist=Counter();tick_joint=Counter()
 for first in itertools.permutations(range(3)):
  for suffix in itertools.product(range(3),repeat=3):
   seq=[[first[i],*suffix] for i in range(3)];s=physical(k,seq)
   bits=[int(s[i][t]==s[j][t]) for i,j in itertools.combinations(range(3),2) for t in range(1,4)]
   dist[sum(bits)]+=1;tick_joint[tuple(bits)]+=1
 total=sum(dist.values());mu=sum(Fraction(x*c,total) for x,c in dist.items());var=sum(Fraction(c,total)*(x-mu)**2 for x,c in dist.items())
 marg=[sum(Fraction(c,total)*bits[i] for bits,c in tick_joint.items()) for i in range(9)]
 cov=[[sum(Fraction(c,total)*bits[i]*bits[j] for bits,c in tick_joint.items())-marg[i]*marg[j] for j in range(9)] for i in range(9)]
 assert sum(cov[i][j] for i in range(9) for j in range(9))==var
 conv=Counter({0:1})
 for _ in range(4):
  nxt=Counter()
  for a,c in conv.items():
   for b,d in dist.items():nxt[a+b]+=c*d
  conv=nxt
 # fixed threshold 1/4 with declared alternative mean, conservative bound route.
 alt=mu/9;gap=alt-Fraction(1,4)
 from scipy.stats import binom
 n=required(float(gap));threshold=(alt+Fraction(1,4))/2
 cutoff=math.floor(n*(3*float(threshold)-1)+1e-12)
 toy_miss=float(binom.cdf(cutoff,n,1/3));theory=math.exp(-n*float(gap)**2/2)
 assert gap>0 and toy_miss<=theory and theory<=.025 and 1-theory>=.8
 return dict(legal=True,N=7,A=3,prior='deterministic 7-cycle composed with three fixed swaps of odd output sites; not a typical K0 draw',full_horizon=checks,group_tree_paths=total,distribution={str(x):c for x,c in sorted(dist.items())},mean=str(mu),variance=str(var),tick_covariance=[[str(x) for x in row] for row in cov],convolution_n4={str(x):c for x,c in sorted(conv.items())},n196_miss=toy_miss,hoeffding_miss_bound=theory,midpoint=str(threshold),cutoff=cutoff,alternative_mean=str(alt),null='1/4',gap=str(gap),required_n=required(float(gap)) if gap>0 else None,
   wrong_iid_tail_ge6=str(sum(Fraction(math.comb(9,i))*Fraction(4,9)**i*Fraction(5,9)**(9-i) for i in range(6,10))),actual_tail_ge6=str(Fraction(dist[6],total)),perfect_dependence_variance='1/4 at Bernoulli(1/2)',constant_variance='0 at constant 1/2')
def expected_direct(k,events):
 U=np.asarray(k['actions'],dtype=int);r=k['read'];n=len(k['deck']);a=len(r);result=np.zeros(8)
 for d in SPLITS:
  H=np.eye(n)
  for h in range(9):
   diff=(h==0 or d+h in events)
   if h:
    Q=H[np.ix_(r,r)];reward0=(Q.sum()-np.trace(Q))/(a*(a-1)) if diff else np.trace(Q)/a
    result[h-1]+=PFX.count(d)*reward0
   if h==8:break
   new=np.zeros_like(H)
   if diff:
    for i in range(a):
     for j in range(a):
      if i!=j:new+=H[np.ix_(U[i],U[j])]
    new/=a*(a-1)
   else:
    for i in range(a):new+=H[np.ix_(U[i],U[i])]
    new/=a
   H=new
 return result

def read_inputs(law,g,fam,manifest,keys,check_direct=False):
 lang='en' if g<4 else 'fi'; base=OLD/'generated';sp=base/f'{law}_{g}_source.json';pp=base/f'{law}_{g}_{fam}_packet.json'
 for p in (sp,pp):
  z=manifest[str(p)]; assert p.stat().st_size==z['bytes'] and sha(p)==z['sha256']
 s=load(sp);p=load(pp);k=next(x for x in keys if x['language']==lang and x['family']==fam)
 assert p['key']==k and p['pt']==s['pt'];validkey(k)
 assert list(map(len,s['pt']))==LENS and set(s['K'])==set(map(str,SPLITS))
 E={t for d in SPLITS for t in range(d,d+int(s['K'][str(d)]))}
 assert sorted(E)==s['events'] and all(int(s['K'][str(d)])==1 for d in SPLITS) if law=='k1' else sorted(E)==s['events']
 for i,j,d in PAIRS:assert s['pt'][i][:d]==s['pt'][j][:d] and s['pt'][i][d]!=s['pt'][j][d]
 rebuilt=physical(k,s['pt']);assert rebuilt==p['S']
 z,l=literal_counts(rebuilt);e=expected(k,E)
 occ=[0]*64; risk=[0]*64; first=[0]*64; opportunities=[0]*64
 for i,j,d in PAIRS:
  alive=True
  for h in range(1,65):
   t=d+h
   if t>=min(len(rebuilt[i]),len(rebuilt[j])):continue
   opportunities[h-1]+=1; hit=rebuilt[i][t]==rebuilt[j][t];occ[h-1]+=hit
   if alive:
    risk[h-1]+=1
    if hit:first[h-1]+=1;alive=False
 assert (z,l)==(sum(occ[:4]),sum(occ[4:8]))
 if check_direct: assert np.max(np.abs(np.array(e[:8])-expected_direct(k,E)))<1e-11
 return dict(law=law,group=g,language=lang,family=fam,K=s['K'],events=s['events'],early=z,late=l,Z=z/144,L=l/144,D=(l-z)/144,counts=dict(occ=occ,risk=risk,first=first,opportunities=opportunities),expected_occ=e,expected_Z=sum(e[:4])/144,expected_L=sum(e[4:8])/144)
def historical_adapter(row):
 return dict(family=row['family'],law=row['law'],group=int(row['group']),language=row['language'],early=int(row['early_hits']),late=int(row['late_hits']),Z=float(row['Z']),L=float(row['late']),D=float(row['D']),expected_Z=float(row['expected_Z']),expected_L=float(row['expected_late']),expected_D=float(row['expected_D']),expected_early=float(row['expected_early_hits']),expected_late=float(row['expected_late_hits']))
def adapter_control():
 z=dict(family='K0',law='natural',group='0',language='en',early_hits='4',late_hits='11',Z=str(4/144),late=str(11/144),D=str(7/144),expected_Z='0.5',expected_late='0.25',expected_D='-0.25',expected_early_hits='72',expected_late_hits='36')
 a=historical_adapter(z);assert (a['early'],a['late'],a['group'])==(4,11,0)
 assert abs(a['Z']-a['early']/144)<1e-15 and abs(a['expected_D']-(a['expected_L']-a['expected_Z']))<1e-15
 return 'PASS synthetic row in real 522 column schema'
def compare(rows):
 previous=load(OLD/'PILOT_ROWS.json');mine={(r['law'],r['group'],r['family']):r for r in rows};errors=[];maxerr=0
 assert len(previous)==len(mine)==48
 for old in previous:
  key=(old['law'],old['group'],old['family']);r=mine[key]
  for field in ('language','K','events','counts'):
   if old[field]!=r[field]:errors.append([list(key),field])
  delta=max(abs(a-b) for a,b in zip(old['expected_occ'],r['expected_occ']));maxerr=max(delta,maxerr)
  if delta>1e-11:errors.append([list(key),'moments',delta])
 path=Path('results/duration_pilot_whole_group_sample_bounds_20261030/ROWS.csv');other=list(csv.DictReader(path.open()));assert len(other)==48
 for z in other:
  a=historical_adapter(z);r=mine[(a['law'],a['group'],a['family'])]
  for field in ('language','early','late','Z','L','D','expected_Z','expected_L'):
   if isinstance(a[field],str): ok=a[field]==r[field]
   else:ok=abs(a[field]-r[field])<1e-11
   if not ok:errors.append([[a['law'],a['group'],a['family']],'522 '+field])
  for field,x in [('expected_D',r['expected_L']-r['expected_Z']),('expected_early',sum(r['expected_occ'][:4])),('expected_late',sum(r['expected_occ'][4:8]))]:
   if abs(a[field]-x)>1e-11:errors.append([[a['law'],a['group'],a['family']],'522 '+field])
 result=load(path.parent/'RESULT.json');toy522=load(path.parent/'TOY.json')
 save(ROOT/'COMPARISON.json',dict(rows_490=len(previous),rows_522=len(other),max_moment_error=maxerr,errors=errors,result522=result,toy522=toy522,chronology='490 implementation was exposed before derivation; 522 schema names only read before freeze; detailed rows and results first read after own seal.'))
 return errors
def semantic_controls():
 # A freshly rehashed alteration must still violate mathematical constraints.
 import hashlib
 k=toykey();validkey(k); failures=[]
 def rejected(name,fn):
  try:fn()
  except (AssertionError,ValueError,KeyError):failures.append(name)
 bad=copy.deepcopy(k);bad['read'][1]=bad['read'][0]
 rejected('key',lambda:validkey(bad))
 def plan(d):assert sorted({x for a,b in d['K'] for x in range(a,a+b)})==d['events']
 plan0=dict(K=[(2,3),(4,2)],events=[2,3,4,5]);plan(plan0)
 bad=copy.deepcopy(plan0);bad['K'][0]=(2,2);bad['events']=[2,3,4] # omits second interval endpoint
 rejected('plan',lambda:plan(bad))
 def stratum(g,lang):assert lang==('en' if g<4 else 'fi') and 0<=g<8
 rejected('stratum',lambda:stratum(4,'en'))
 def row(z):assert z['early'] in range(145) and abs(z['Z']-z['early']/144)<1e-15
 rejected('row',lambda:row(dict(early=1,Z=.5)))
 def moment(x):assert abs(x-1/3)<1e-15
 rejected('moment',lambda:moment(.4))
 # The rejection above is a positive invariant; separately perturb the claimed n.
 def ncheck(n):assert n==required(.04) and n%2==0
 rejected('n_fault',lambda:ncheck(required(.04)-2))
 def rangecheck(x):assert -1<=x<=1
 rejected('range',lambda:rangecheck(1.01))
 def reportcheck(text):assert text=='conditional synthetic fixed-key only'
 rejected('report',lambda:reportcheck('fresh-key population'))
 assert set(failures)=={'key','plan','stratum','row','moment','n_fault','range','report'},failures
 # Rehashing does not affect the predicates: demonstration over changed data.
 payload=json.dumps({'faults':failures},sort_keys=True).encode();digest=hashlib.sha256(payload).hexdigest()
 return dict(status='PASS',rejected=failures,rehash=digest,scope='unit semantic predicates; does not establish end-to-end historical adapter corruption coverage')
def pilot_faults(row,key):
 baseline=dict(key=key,group=row['group'],language=row['language'],K=row['K'],events=row['events'],early=row['early'],Z=row['Z'],expected=row['expected_occ'][:8],n=required(.04),report='conditional synthetic fixed-key only')
 def validate(v):
  assert v['key']==key;validkey(v['key'])
  assert v['language']==('en' if v['group']<4 else 'fi') and v['group']==row['group']
  assert v['K']==row['K'] and v['events']==sorted({t for d in SPLITS for t in range(d,d+int(v['K'][str(d)]))})
  assert v['early']==row['early'] and v['Z']==v['early']/144 and 0<=v['Z']<=1
  assert max(abs(a-b) for a,b in zip(v['expected'],expected(v['key'],set(v['events']),8)))<1e-11
  assert v['n']==required(.04) and v['n']%2==0
  assert v['report']=='conditional synthetic fixed-key only'
 validate(baseline);badfields=['key','plan','stratum','row','moment','n','range','report']; rejected=[]
 for f in badfields:
  v=copy.deepcopy(baseline)
  if f=='key':v['key']['read'][0]=v['key']['read'][1]
  if f=='plan':v['K']['2']+=1
  if f=='stratum':v['language']='fi'
  if f=='row':v['early']+=1
  if f=='moment':v['expected'][0]+=.1
  if f=='n':v['n']-=2
  if f=='range':v['Z']=2
  if f=='report':v['report']='fresh key population'
  raw=json.dumps(v,sort_keys=True).encode();digest=hashlib.sha256(raw).hexdigest();assert hashlib.sha256(raw).hexdigest()==digest
  try:validate(v)
  except (AssertionError,ValueError,KeyError):rejected.append(f)
 assert rejected==badfields
 return dict(status='PASS',rehashed_faults_rejected=rejected,scope='pilot semantics versus frozen inputs, physical row and recurrence')
def main():
 save(ROOT/'FREEZE_OWN.json',dict(utc=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),code_sha256=sha(__file__),scope='No new random keys, plans or groups; 48 frozen carriers; physical and pair recurrence; fixed bounds and comparisons.'));stamp('controls_start'); t=toy();save(ROOT/'TOY_OWN.json',t);save(ROOT/'ADAPTER_CONTROL.json',dict(status=adapter_control()));save(ROOT/'SEMANTIC_CONTROLS.json',semantic_controls());stamp('controls_finish',toy_paths=t['group_tree_paths']);
 manifest={x['path']:x for x in load(OLD/'GENERATED_MANIFEST.json')['files']};keys=load(OLD/'KEYS.json')['keys']
 stamp('pilot_start');start=time.monotonic();pilot=[read_inputs('natural',g,'K0',manifest,keys,True) for g in (0,4)];save(ROOT/'PILOT_OWN.json',pilot);save(ROOT/'PILOT_FAULTS.json',pilot_faults(pilot[0],next(k for k in keys if k['family']=='K0' and k['language']=='en')));elapsed=time.monotonic()-start
 # Feasibility conservative measured projection for 48 carriers twice.
 forecast=elapsed*48;stamp('pilot_end',seconds=elapsed,doubled_census_forecast_seconds=forecast)
 if forecast>9000:stamp('TIME_LIMIT');return
 stamp('census_start');rows=[read_inputs(law,g,fam,manifest,keys) for law in ('k1','natural') for g in range(8) for fam in ('K0','WF11','COR38')];save(ROOT/'ROWS_OWN.json',rows)
 metrics={}
 for fam in ('K0','WF11','COR38'):
  for law in ('k1','natural'):
   subset=[r for r in rows if r['family']==fam and r['law']==law];arr=np.array([[r['Z'],r['L'],r['D']] for r in subset]);exp=np.array([[r['expected_Z'],r['expected_L']] for r in subset]);
   metrics[fam+'_'+law]=dict(observed=arr.mean(0).tolist(),expected=exp.mean(0).tolist(),by_language={lang:dict(observed=arr[sl].mean(0).tolist(),expected=exp[sl].mean(0).tolist(),covariance=np.cov(arr[sl],rowvar=False,ddof=1).tolist()) for lang,sl in [('en',slice(0,4)),('fi',slice(4,8))]},pooled_covariance=np.cov(arr,rowvar=False,ddof=1).tolist(),within_covariance=((np.cov(arr[:4],rowvar=False,ddof=1)+np.cov(arr[4:],rowvar=False,ddof=1))/2).tolist())
 gap=metrics['K0_natural']['expected'][0]-4/144
 table={str(n):dict(Z_L=bounds(n,1),D=bounds(n,2)) for n in [8,16,32,64,128,256,512,1024]}
 b=dict(alpha=.025,power=.8,gap=gap,required_n={str(g):required(g) for g in [.01,.02,.04,gap]},precision=table,discrimination='fixed null, midpoint threshold, one-sided Hoeffding; even total n balanced independently within two strata')
 save(ROOT/'METRICS_OWN.json',metrics);save(ROOT/'BOUNDS_OWN.json',b)
 pins={f:sha(ROOT/f) for f in ('audit537.py','TOY_OWN.json','PILOT_OWN.json','ROWS_OWN.json','METRICS_OWN.json','BOUNDS_OWN.json')};save(ROOT/'SEAL.json',dict(utc=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),pins=pins));stamp('census_sealed',rows=len(rows));
 stamp('rebuild_start');again=[read_inputs(law,g,fam,manifest,keys) for law in ('k1','natural') for g in range(8) for fam in ('K0','WF11','COR38')];assert again==rows
 save(ROOT/'REBUILD.json',dict(status='PASS',carrier_rows=len(again),note='Independent second pass from authenticated source and packet files; identical complete rows.'));stamp('rebuild_end')
 stamp('historical_comparison_start');errors=compare(rows);stamp('historical_comparison_end',errors=len(errors))
if __name__=='__main__':main()
