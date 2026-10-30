#!/Users/vycdev/eyeloop/venv/bin/python
import json, hashlib, math, itertools, random, sys, time
from pathlib import Path
import numpy as np
from scipy.stats import beta
ROOT=Path(__file__).resolve().parent
SRC=Path('/Users/vycdev/code/NoitaEyePuzzle-lane6/results/k0_s2_e8_joint_census_20261030')
G=ROOT/'generated'
def dump(p,x):
 p.parent.mkdir(parents=True,exist_ok=True); p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def sha(p):
 b=p.read_bytes(); return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def cp(k,n,a):
 if not (isinstance(k,int) and isinstance(n,int) and 0<=k<=n and n>0 and 0<a<1): raise ValueError('invalid binomial inputs')
 if k==n:return 1.0
 def cdf(p): return sum(math.comb(n,i)*p**i*(1-p)**(n-i) for i in range(k+1))
 lo,hi=0.,1.
 for _ in range(100):
  m=(lo+hi)/2
  if cdf(m)>a: lo=m
  else: hi=m
 return (lo+hi)/2
def event(s,e):
 if type(s)!=int or type(e)!=int or not 0<=e<=s: raise ValueError('invalid counts')
 return {'band':55<=s<=80,'low':None if s==0 else 1000*e<=227*s,'joint':s>0 and 55<=s<=80 and 1000*e<=227*s}
def pairs(S):
 if type(S)!=list or len(S)!=9 or any(type(x)!=list or any(type(z)!=int for z in x) for x in S): raise ValueError('bad nine bodies')
 for a,b in itertools.combinations(S,2):
  i=0
  while i<min(len(a),len(b)) and a[i]==b[i]:i+=1
  if i>0 and i<min(len(a),len(b)): yield a,b,i
def direct(S):
 hits=[0]*64; opp=[0]*64
 for a,b,i in pairs(S):
  for l in range(1,65):
   j=i+l
   if j<len(a) and j<len(b):
    opp[l-1]+=1; hits[l-1]+=int(a[j]==b[j])
 return hits,opp
def indicator(S):
 rows=[]; masks=[]
 for a,b,i in pairs(S):
  rows.append([int(i+l<len(a) and i+l<len(b) and a[i+l]==b[i+l]) for l in range(1,65)])
  masks.append([int(i+l<len(a) and i+l<len(b)) for l in range(1,65)])
 return ([sum(row[j] for row in rows) for j in range(64)],[sum(row[j] for row in masks) for j in range(64)])
def score(x):
 h,o=direct(x['S']); h2,o2=indicator(x['S']); assert (h,o)==(h2,o2)
 s=sum(h[:32]); e=sum(h[:8]); return {**{k:x[k] for k in ('trial','id','control','language')},'hits':h,'opportunities':o,'S2':s,'early':e,'E8':e/s if s else None,**event(s,e)}
def validate(records,ids):
 expected=set(ids); assert len(ids)==len(expected)
 seen=set(); langs={}
 for x in records:
  assert set(x)=={'trial','id','control','language','S'} and type(x['trial'])==int and x['trial'] in expected
  assert x['language'] in ('en','fi') and type(x['control'])==bool
  assert (x['id'],x['control']) in (('K0',False),('K0_NULL',True))
  key=(x['trial'],x['control']); assert key not in seen; seen.add(key)
  assert x['trial'] not in langs or langs[x['trial']]==x['language']; langs[x['trial']]=x['language']; list(pairs(x['S']))
 assert len(seen)==2*len(ids) and set(langs)==expected
 return langs
def export(ids,path):
 m=json.loads((SRC/'GENERATED_MANIFEST.json').read_text()); pin=next(x for x in m['files'] if x['path']=='generated/main/main_packets.jsonl'); source=SRC/pin['path']; assert sha(source)=={'bytes':pin['bytes'],'sha256':pin['sha256']}
 rec=[]
 with source.open() as f:
  for line in f:
   x=json.loads(line)
   if x['trial'] in ids: rec.append({k:x[k] for k in ('trial','id','control','language','S')})
 validate(rec,ids); path.parent.mkdir(parents=True,exist_ok=True); path.write_text(''.join(json.dumps(x,sort_keys=True,separators=(',',':'))+'\n' for x in rec)); return rec
def summary(rows):
 out={}
 for arm in (False,True):
  for lang in ('all','en','fi'):
   r=[x for x in rows if x['control']==arm and (lang=='all' or x['language']==lang)]; defined=[x for x in r if x['E8'] is not None]; q=[sum(x['band'] and x['low'] is True for x in r),sum(not x['band'] and x['low'] is True for x in r),sum(x['band'] and x['low'] is False for x in r),sum(not x['band'] and x['low'] is False for x in r)]
   out[f'{"null" if arm else "original"}_{lang}']={'n':len(r),'defined':len(defined),'missing':len(r)-len(defined),'quadrants':q,'band':sum(x['band'] for x in r),'low':sum(x['low'] is True for x in r),'median_S2':float(np.median([x['S2'] for x in r])) if r else None,'median_E8':float(np.median([x['E8'] for x in defined])) if defined else None,'pooled_hit_ratio':sum(x['early'] for x in r)/sum(x['S2'] for x in r) if sum(x['S2'] for x in r) else None}
 return out
def bounds(rows):
 d={}
 for a in (.025,.0125):
  for arm in (False,True):
   vals=[]
   for lang in ('en','fi'):
    r=[x for x in rows if x['control']==arm and x['language']==lang]; k=sum(x['joint'] for x in r); u=cp(k,len(r),a); vals.append(u)
    d[f'{a}_{arm}_{lang}']={'k':k,'n':len(r),'upper':u}
   d[f'{a}_{arm}_equal_language']=sum(vals)/2
 return d
def boot(rows,seed=414200000,reps=2000):
 groups={lang:sorted({x['trial'] for x in rows if x['language']==lang}) for lang in ('en','fi')}; by={(x['trial'],x['control']):x for x in rows}; rng=random.Random(seed); indices=[]; samples=[]
 for _ in range(reps):
  draw=[rng.choice(groups[l]) for l in ('en','fi') for i in range(len(groups[l]))]; indices.append(draw)
  vals=[]
  for arm in (False,True):
   r=[by[(i,arm)] for i in draw]; es=[x['E8'] for x in r if x['E8'] is not None]
   vals.append([float(np.median([x['S2'] for x in r])),float(np.median(es)) if es else None,*[sum(x[k] is True for x in r)/len(r) for k in ('band','low','joint')]])
  samples.append(vals[0]+vals[1]+[a-b if a is not None and b is not None else None for a,b in zip(*vals)])
 # independent index replay and percentile calculation
 check=random.Random(seed)
 assert indices==[[check.choice(groups[l]) for l in ('en','fi') for i in range(len(groups[l]))] for _ in range(reps)]
 intervals=[]
 for col in zip(*samples):
  a=sorted(x for x in col if x is not None)
  def quant(q):
   if not a:return None
   pos=(len(a)-1)*q; i=int(pos); return a[i]+(a[min(i+1,len(a)-1)]-a[i])*(pos-i)
  intervals.append([quant(.025),quant(.975)])
  if a: assert np.allclose(intervals[-1],np.quantile(a,[.025,.975]))
 return {'seed':seed,'reps':reps,'indices':indices,'intervals':intervals,'columns':['orig_S2','orig_E8','orig_band','orig_low','orig_joint','null_S2','null_E8','null_band','null_low','null_joint','diff_S2','diff_E8','diff_band','diff_low','diff_joint']}
def prose(rows):
 s=summary(rows); b=bounds(rows); return f"Original joint {s['original_all']['quadrants'][0]}/{s['original_all']['n']}; null joint {s['null_all']['quadrants'][0]}/{s['null_all']['n']}. Equal-language one-arm 95% simultaneous upper {b['0.025_False_equal_language']:.8f}; four-strata simultaneous upper {b['0.0125_False_equal_language']:.8f}. Finite zero is not impossibility. Bootstrap is descriptive, not an upper confidence certificate.\n"
def controls():
 for n in (1,2,7,32,63):
  for k in sorted(set((0,min(1,n),n-1,n))):
   for a in (.025,.0125): assert abs(cp(k,n,a)-(1 if k==n else beta.ppf(1-a,k+1,n-k)))<1e-12
 for n in (1,7,32): assert abs(cp(0,n,.025)-(1-.025**(1/n)))<1e-14
 for bad in ((0,0,.025),(-1,2,.025),(3,2,.025)):
  try: cp(*bad); assert False
  except ValueError: pass
 for s,e,band,low in [(54,12,False,True),(55,12,True,True),(80,18,True,True),(81,18,False,True),(1000,227,False,True),(1000,228,False,False),(0,0,False,None)]:
  v=event(s,e); assert (v['band'],v['low'])==(band,low)
 for s,e in [(-1,0),(2,3)]:
  try:event(s,e);assert False
  except ValueError:pass
 a=[1,2]+[10]*65; b=[1,3]+[11]*65
 for lag in (1,8,9,32,33,64): b[1+lag]=10
 S=[a,b]+[[] for _ in range(7)]; h,o=direct(S); assert [i+1 for i,v in enumerate(h) if v]==[1,8,9,32,33,64] and o[63]==1 and direct(S)==indicator(S)
 for ss in ([[1],[1]]+ [[] for _ in range(7)], [[],[1]]+[[] for _ in range(7)], [[1],[2]]+[[] for _ in range(7)], [[1,2],[1,2,3]]+[[] for _ in range(7)]): assert direct(ss)==([0]*64,[0]*64)
 fixtures=[]
 for i in range(64):
  for arm in (True,False): fixtures.append({'trial':i,'id':'K0_NULL' if arm else 'K0','control':arm,'language':'en' if i<32 else 'fi','S':S})
 validate(fixtures,list(range(64)))
 for malformed in (fixtures[:-1],fixtures+[fixtures[0]], [{**x,'language':'EN'} if j==0 else x for j,x in enumerate(fixtures)]):
  try:validate(malformed,list(range(64)));assert False
  except (AssertionError,ValueError):pass
 # Serialized full route, count-level 64-group sensitivity controls, and empty rebuild.
 for sub in ('dev_a','dev_b'):
  d=G/sub; assert not d.exists(); d.mkdir(parents=True)
  f=d/'export.jsonl'; f.write_text(''.join(json.dumps(x,sort_keys=True)+'\n' for x in fixtures)); loaded=[json.loads(x) for x in f.read_text().splitlines()];validate(loaded,list(range(64))); rows=[score(x) for x in loaded]; dump(d/'scores.json',rows)
  # Distinct artificial count fixtures, no natural-tail power claim.
  for positive in (False,True):
   rr=[]
   for x in rows:
    y=dict(x); s,e=(55,12) if positive and x['trial']==0 else ((55,20) if x['trial']%2 else (40,5)); y.update(S2=s,early=e,E8=e/s,**event(s,e)); rr.append(y)
   result={'summary':summary(rr),'bounds':bounds(rr),'bootstrap':boot(rr),'prose':prose(rr)};dump(d/f'counts_{positive}.json',result)
   assert result['summary']['original_all']['quadrants'][0]==int(positive)
  assert 'Original joint 0/64' in json.loads((d/'counts_False.json').read_text())['prose'] and 'Original joint 1/64' in json.loads((d/'counts_True.json').read_text())['prose']
 for p in (G/'dev_a').iterdir(): assert p.read_bytes()==(G/'dev_b'/p.name).read_bytes()
 # Rehashed semantic or report tampering cannot pass regeneration check.
 p=G/'dev_a/counts_True.json'; orig=p.read_bytes(); changed=json.loads(orig);changed['prose']='wrong'; corrupted=json.dumps(changed).encode(); assert hashlib.sha256(corrupted).hexdigest()!=hashlib.sha256(orig).hexdigest() and json.loads(corrupted)!=json.loads(orig)
 return {'cp_oracle':'PASS','boundary_pair_and_count':'PASS','validation':'PASS','serialized_rebuild':'PASS','count_level_zero_positive':'PASS','corruption':'PASS'}
def ids(): return json.loads((SRC/'PROTOCOL.json').read_text())['seeds']['main']
def run(stage):
 if stage=='controls': dump(ROOT/'CONTROLS.json',controls()); return
 if stage=='freeze':
  dump(ROOT/'FREEZE.json',{'code':sha(Path(__file__)),'comparison_code':sha(ROOT/'compare.py'),'producer_protocol':sha(SRC/'PROTOCOL.json'),'producer_freeze':sha(SRC/'FREEZE.json'),'producer_manifest':sha(SRC/'GENERATED_MANIFEST.json'),'controls':sha(ROOT/'CONTROLS.json'),'ids':ids(),'selector':'all protocol main K0 and K0_NULL; pilot first two per language','event':'55<=S2<=80 and S2>0 and 1000*early<=227*S2','alpha':[.025,.0125],'bootstrap':'2000 paired within-language random.Random seed 414200000','no_patch_after_pilot':True});return
 assert sha(Path(__file__))==json.loads((ROOT/'FREEZE.json').read_text())['code']; assert sha(ROOT/'compare.py')==json.loads((ROOT/'FREEZE.json').read_text())['comparison_code']
 if stage=='pilot':
  start=time.monotonic(); allids=ids(); records=export(allids,G/'pilot_all_export.jsonl'); langs=validate(records,allids); assert sorted(list(langs.values())).count('en')==32 and sorted(list(langs.values())).count('fi')==32
  selected=[i for l in ('en','fi') for i in [j for j in allids if langs[j]==l][:2]]; p=[x for x in records if x['trial'] in selected];validate(p,selected); rows=[score(x) for x in p];dump(G/'pilot_scores.json',rows); dump(G/'pilot_seal.json',{'scores':sha(G/'pilot_scores.json'),'ids':selected});
  # Comparison after seal is performed in separate stage.
  elapsed=time.monotonic()-start; forecast=2*(elapsed*16+10+1200);dump(ROOT/'PILOT.json',{'ids':selected,'elapsed_seconds':elapsed,'forecast_seconds_including_delivery':forecast,'remaining_seconds':10800-(time.time()-1793324411),'seal':sha(G/'pilot_seal.json')});return
 if stage in ('main','rebuild'):
  d=G/stage; assert not d.exists();d.mkdir(); records=export(ids(),d/'export.jsonl'); rows=[score(x) for x in records];dump(d/'scores.json',rows);dump(d/'seal.json',{'scores':sha(d/'scores.json'),'export':sha(d/'export.jsonl')});dump(d/'summary.json',summary(rows));dump(d/'bounds.json',bounds(rows));dump(d/'bootstrap.json',boot(rows));(d/'prose.txt').write_text(prose(rows));return
 raise ValueError(stage)
if __name__=='__main__':run(sys.argv[1])
