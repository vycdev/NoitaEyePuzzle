import json, hashlib, itertools, math, time, sys
from datetime import datetime, timezone
from pathlib import Path
import numpy as np
P=Path('results/eye_lag_profile_vs_families_20261030')
K=Path('/Users/vycdev/code/NoitaEyePuzzle-lane8/results/k0_nat_all_books_transfer_completed_20261030/generated/main')
L=Path('/Users/vycdev/code/NoitaEyePuzzle-lane6/results/lf4_core_strength_dose_curve_20261030/generated')
E=Path('/Users/vycdev/code/NoitaEyePuzzle-lane9/results/eye_first_hazard_schema_safe_recount_20261030/generated/projection.json')
B=[(1,1),(2,2),(3,3),(4,4),(5,8),(9,16),(17,32),(33,64)]
LEG=[(1,4),(5,8),(9,16),(17,32),(33,64)]
F=['K0','LF4-TC6']
def save(p,v):
 p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n')
def read(p):return json.loads(p.read_text())
def clock(stage):
 with (P/'CLOCK.jsonl').open('a') as f:f.write(json.dumps({'stage':stage,'utc':datetime.now(timezone.utc).isoformat(),'monotonic':time.monotonic()})+'\n')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def lines(p):
 with p.open() as f:return [json.loads(x) for x in f]
def count(b,drop=False):
 h=[0]*64;o=[0]*64;e=[0]*64;r=[0]*64
 for i,j in itertools.combinations(range(len(b)),2):
  if drop and (i,j)==(0,1):continue
  a,z=b[i],b[j];n=min(len(a),len(z));d=0
  while d<n and a[d]==z[d]:d+=1
  if d==0 or d==n:continue
  alive=True
  for k in range(1,min(64,n-d-1)+1):
   hit=int(a[d+k]==z[d+k]);ix=k-1;o[ix]+=1;h[ix]+=hit
   if alive:
    r[ix]+=1;e[ix]+=hit
    if hit:alive=False
 return {'h':h,'o':o,'e':e,'r':r}
def bins(c,bb=B,keys=('h','o')):return [[sum(c[keys[0]][a-1:b]),sum(c[keys[1]][a-1:b])] for a,b in bb]
def inputdata():
 assert sha(K/'raw.jsonl')=='98da68d09bce05e98777d2be3065fdb3cea47e58018a9e711c7f95a10d320dc5'
 assert sha(E)=='f1d9db4b9c6799bb8f144a04cd97393dcd6a150eff821bab7104165ae951dc0d'
 out={}; checks={}
 for fam,packet,score,sel in [(F[0],K/'raw.jsonl',K/'scores.jsonl',lambda x:True),(F[1],L/'main_packets.jsonl',L/'main_scores.jsonl',lambda x:x.get('id')=='TC6')]:
  packets=[x for x in lines(packet) if sel(x)];scores={x['trial']:x for x in lines(score) if sel(x)}
  assert len(packets)==len(scores)==(384 if fam=='K0' else 32)
  arr=[]
  for x in packets:
   c=count(x['S']);s=scores[x['trial']]
   assert c['h']==s['lag_counts'] and c['o']==s['opportunities'],(fam,x['trial'])
   arr.append({'trial':x['trial'],'language':s['language'],**c})
  assert len({x['trial'] for x in arr})==len(arr)
  assert sum(x['language']=='en' for x in arr)==len(arr)//2
  out[fam]=arr;checks[fam]={'groups_checked_all_64':len(arr),'packet_sha256':sha(packet),'score_sha256':sha(score)}
 return out,checks
def stage1():
 ex=read(P/'EXPECTED.json');toy=[]
 for t in ex['toys']:
  c=count([t['a'],t['b']]);got={name:[i+1 for i,v in enumerate(c[key]) if v] for name,key in [('hits','h'),('opportunities','o'),('first_events','e'),('first_risk','r')]}
  expected={k:t[k] for k in got};assert got==expected,(t['name'],got,expected);toy.append({'name':t['name'],'expected':expected,'observed':got})
 eye=count(read(E));drop=count(read(E),True)
 eb=bins(eye,LEG);ef=bins(eye,LEG,('e','r'));db=bins(drop,LEG)
 assert eb==ex['eye_bins_legacy'] and [sum(eye['h'][:8]),sum(eye['h'][:32])]==ex['eye_E8'] and ef[:2]==ex['eye_first_bins'] and db==ex['eye_drop_pair_legacy']
 data,checks=inputdata();pool={'h':[sum(x['h'][i] for x in data['K0']) for i in range(64)],'o':[sum(x['o'][i] for x in data['K0']) for i in range(64)]};assert bins(pool,LEG)==ex['k0_legacy_pooled']
 save(P/'generated/rows.json',data);save(P/'generated/eye.json',{'full':eye,'drop_pair':drop})
 save(P/'CONTROLS.json',{'status':'PASS','expected_declared_in':'EXPECTED.json before execution','toys':toy,'eye':{'expected_legacy':ex['eye_bins_legacy'],'observed_legacy':eb,'E8':ex['eye_E8'],'first_event_expected':ex['eye_first_bins'],'first_event_observed':ef[:2],'drop_pair_expected':ex['eye_drop_pair_legacy'],'drop_pair_observed':db,'sha256':sha(E)},'K0_expected':ex['k0_legacy_pooled'],'K0_observed':bins(pool,LEG),'score_vector_checks':checks,'fixes':[]})
def rates(rows):
 vv=[]
 for lang in ('en','fi'):
  rs=[x for x in rows if x['language']==lang];assert rs
  hh=[sum(x['h'][i] for x in rs) for i in range(64)];oo=[sum(x['o'][i] for x in rs) for i in range(64)];v=bins({'h':hh,'o':oo});vv.append([h/n for h,n in v])
 return [(a+b)/2 for a,b in zip(*vv)]
def contrib(row,ps):
 out=[]
 for (h,n),p in zip(bins(row),ps):
  assert 0<p<1 and 0<=h<=n
  a=h*math.log(h/(n*p)) if h else 0
  z=n-h;b=z*math.log(z/(n*(1-p))) if z else 0
  out.append(2*(a+b))
 return out
def power(data):
 ratesall={f:rates(data[f]) for f in F};t={}
 for fam in F:
  strat={}
  for lang in ('en','fi'):
   results=[]
   for ix,row in enumerate(data[fam]):
    if row['language']!=lang:continue
    own=rates(data[fam][:ix]+data[fam][ix+1:]);other=ratesall[F[1] if fam==F[0] else F[0]]
    a=sum(contrib(row,own));b=sum(contrib(row,other));results.append(1 if a<b else .5 if a==b else 0)
   strat[lang]={'n':len(results),'correct_tie_adjusted':sum(results),'accuracy':sum(results)/len(results)}
  t[fam]={'language':strat,'balanced_accuracy':sum(x['accuracy'] for x in strat.values())/2}
 acc=sum(t[f]['balanced_accuracy'] for f in F)/2
 return {'accuracy':acc,'families':t,'gate':.70,'status':'PASS' if acc>=.70 else 'NOT_SEPARABLE'}
def q(v):
 s=sorted(v);return [s[math.ceil(len(s)*p)-1] for p in (.025,.5,.975)]
def band(data):
 res={}
 for fam in F:
  ps=rates(data[fam]);rows=[bins(x) for x in data[fam]]
  res[fam]=[{'bin':f'{a}-{b}' if a!=b else str(a),'pooled_rate':p,'pooled_hits':sum(x[i][0] for x in rows),'pooled_opportunities':sum(x[i][1] for x in rows),'group_band':q([x[i][0]/x[i][1] for x in rows])} for i,((a,b),p) in enumerate(zip(B,ps))]
 return {'families':res,'quantiles':'nearest rank of group rates'}
def main(data,eye):
 rng=np.random.default_rng(57220261030);res={}
 for name,row in eye.items():
  res[name]={'counts':bins(row),'families':{}}
  for fam in F:
   ps=rates(data[fam]);obs=contrib(row,ps);d=sum(obs);ns=np.array([n for h,n in bins(row)]); sim=rng.binomial(ns,ps,size=(2000,8));ds=[]
   for hits in sim:
    z=0
    for h,n,p in zip(hits,ns,ps):
     h=int(h);n=int(n);z+=2*((h*math.log(h/(n*p)) if h else 0)+((n-h)*math.log((n-h)/(n*(1-p))) if h<n else 0))
    ds.append(z)
   empirical=[sum(contrib(g,ps)) for g in data[fam]]
   res[name]['families'][fam]={'D':d,'bootstrap_ge':sum(x>=d for x in ds),'bootstrap_p':(1+sum(x>=d for x in ds))/2001,'bootstrap_quantiles':q(ds),'empirical_ge':sum(x>=d for x in empirical),'empirical_p':(1+sum(x>=d for x in empirical))/(1+len(empirical)),'empirical_quantiles':q(empirical),'signed_pearson_residuals':[(h-n*p)/math.sqrt(n*p*(1-p)) for (h,n),p in zip(bins(row),ps)],'bin_deviance':obs,'leave_one_bin_out_D':[d-x for x in obs],'largest_reduction_bin':B[max(range(8),key=lambda i:obs[i])]}
  a=res[name]['families']['K0']['bootstrap_p'];b=res[name]['families']['LF4-TC6']['bootstrap_p']
  res[name]['verdict']='EYE_LAGS_FIT_LF4' if b>=.05 and a<.01 else 'EYE_LAGS_FIT_K0' if a>=.05 and b<.01 else 'EYE_LAGS_FIT_BOTH' if a>=.05 and b>=.05 else 'EYE_LAGS_FIT_NEITHER' if a<.01 and b<.01 else 'INDETERMINATE_THRESHOLD_GAP'
 return res
def rebuild():
 dest=P/'generated/rebuild';assert not dest.exists();dest.mkdir(parents=True)
 data,_=inputdata();ee={'full':count(read(E)),'drop_pair':count(read(E),True)}
 subset={f:data[f][:16 if f=='K0' else 8] for f in F};orig=read(P/'generated/rows.json');expected={f:orig[f][:16 if f=='K0' else 8] for f in F}
 obj={'eye':ee,'groups':subset};save(dest/'subset.json',obj)
 canonical=lambda x:json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)
 assert canonical(obj)==canonical({'eye':read(P/'generated/eye.json'),'groups':expected})
 save(P/'REBUILD.json',{'status':'PASS','comparison':'parsed JSON canonical sorted serialization equality','groups':{f:[x['trial'] for x in subset[f]] for f in F},'eye':'full and E1/W1 pair deleted','output_sha256':sha(dest/'subset.json')})
if __name__=='__main__':
 stage=sys.argv[1];clock('before_'+stage)
 if stage=='controls':stage1()
 elif stage=='power':save(P/'POWER.json',power(read(P/'generated/rows.json')))
 elif stage=='main':
  data=read(P/'generated/rows.json');save(P/'BANDS.json',band(data))
  if read(P/'POWER.json')['status']=='PASS':save(P/'EYE_PLACEMENT.json',main(data,read(P/'generated/eye.json')))
 elif stage=='rebuild':rebuild()
 clock('after_'+stage)
