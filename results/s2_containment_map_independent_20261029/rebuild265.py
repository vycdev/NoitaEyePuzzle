#!/usr/bin/env python3
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'): os.environ[k]='1'
import json, math, hashlib, itertools, collections, datetime, time
from pathlib import Path
from fractions import Fraction
import numpy as np
from scipy.stats import binom, beta
O=Path(__file__).resolve().parent; G=O/'generated'
A=Path('/Users/vycdev/code/NoitaEyePuzzle/results/joint_corner_encoder_20261029')
B=Path('/Users/vycdev/code/NoitaEyePuzzle-lane8/results/tb3_fresh_onset_baseline_20261029')
H=Path('/Users/vycdev/code/NoitaEyePuzzle-lane11/results/s2_containment_power_map_20261029')
GRID=[32,48,64,96,128,192,256,384,512,768,1024]
START=time.monotonic()
def clock(stage):
 assert time.monotonic()-START<10800
 print(datetime.datetime.now(datetime.timezone.utc).isoformat(),stage,flush=True)
def dump(path,x): path.write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n')
def pin(p):
 b=Path(p).read_bytes(); return {'path':str(p),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def readlines(p):
 with open(p) as f:return [json.loads(s) for s in f]
def ranks(n):return (n+39)//40,(39*n+39)//40
def dist(parts):
 a=np.array([1.])
 for n,p in parts:
  assert n>=0 and 0<=p<=1
  a=np.convolve(a,binom.pmf(np.arange(n+1),n,p))
 return a
def law(parts):
 n=sum(x[0] for x in parts); lo,hi=ranks(n)
 l=dist([(m,p+e) for m,p,e in parts]); h=dist([(m,p) for m,p,e in parts])
 x=float(sum(l[:lo])); y=float(sum(h[hi:]));return [1-x-y,x,y]
def other(parts):
 n=sum(x[0] for x in parts);lo,hi=ranks(n)
 def tail(ps,cut,upper):
  # Conditional on the last stratum, evaluate the preceding convolution's CDF.
  a=dist(ps[:-1]);m,p=ps[-1]; ks=np.arange(m+1);w=binom.pmf(ks,m,p)
  pref=np.r_[0,np.cumsum(a)]
  idx=np.clip(cut-ks,0,len(a)); vals=pref[idx]
  return float(np.dot(w,1-vals if upper else vals))
 return [tail([(m,p+e) for m,p,e in parts],lo,False),tail([(m,p) for m,p,e in parts],hi,True)]
def cp(x,n,alpha=.0125):return [0. if x==0 else float(beta.ppf(alpha/2,x,n-x+1)),1. if x==n else float(beta.ppf(1-alpha/2,x+1,n-x))]
def recount(s):
 count=opp=0
 for a,b in itertools.combinations(s,2):
  z=min(len(a),len(b));d=0
  while d<z and a[d]==b[d]:d+=1
  assert 0<d<z
  for k in range(1,min(33,z-d)):
   opp+=1;count+=a[d+k]==b[d+k]
 assert opp>0
 return count,opp
def recount2(s):
 count=0
 for i in range(len(s)):
  for j in range(i):
   a,b=s[i],s[j]; z=min(len(a),len(b)); diff=[k for k in range(z) if a[k]!=b[k]];assert diff and diff[0]>0
   d=diff[0]; count+=sum(a[t]==b[t] for t in range(d+1,min(z,d+33)))
 return count
def controls():
 clock('capability start');cases=0
 for n in range(1,8):
  for weights in [(1,0,0),(0,1,0),(0,0,1),(1,1,1),(2,1,3)]:
   p=[Fraction(w,sum(weights)) for w in weights]; sums=[Fraction(0)]*3;lo,hi=ranks(n)
   for x in itertools.product(range(3),repeat=n):
    v=sorted(x); c=0 if v[lo-1]<=1<=v[hi-1] else (1 if v[lo-1]>1 else 2)
    sums[c]+=math.prod(p[t] for t in x)
   got=law([(n,float(p[0]),float(p[1]))]);assert max(abs(a-float(b)) for a,b in zip(got,sums))<1e-12;cases+=1
 for n,m in [(2,3),(3,4)]:
  p=[Fraction(1,4),Fraction(1,2),Fraction(1,4)];q=[Fraction(2,3),Fraction(0),Fraction(1,3)];tot=[Fraction(0)]*3;lo,hi=ranks(n+m)
  for x in itertools.product(range(3),repeat=n+m):
   v=sorted(x);c=0 if v[lo-1]<=1<=v[hi-1] else (1 if v[lo-1]>1 else 2);tot[c]+=math.prod(p[t] for t in x[:n])*math.prod(q[t] for t in x[n:])
  got=law([(n,float(p[0]),float(p[1])),(m,float(q[0]),float(q[1]))]);assert max(abs(a-float(b)) for a,b in zip(got,tot))<1e-12;cases+=1
 assert ranks(40)==(1,39) and ranks(41)==(2,40)
 rng=np.random.default_rng(265000000); simulations=[]
 # Bonferroni simultaneous CP intervals for six predetermined experiments.
 for n in (64,128):
  for name,p in [('below',(1.,0.,0.)),('sides',(.15,.05,.8)),('null',(.5,0.,.5))]:
   v=rng.choice([65,66,67],size=(4096,n),p=p);v.sort(axis=1);lo,hi=ranks(n);k=int(((v[:,lo-1]<=66)&(v[:,hi-1]>=66)).sum()); exact=law([(n//2,p[0],p[1]),(n//2,p[0],p[1])])[0]; interval=cp(k,4096,.001/6)
   assert interval[0]<=exact<=interval[1];simulations.append(dict(n=n,name=name,k=k,exact=exact,interval=interval))
  assert simulations[-2]['exact']-simulations[-3]['exact']>=.8
 dump(O/'CAPABILITY.json',dict(status='PASS',rational_cases=cases,simulations=simulations,seed=265000000,simultaneous_alpha=.001));clock('capability checkpoint')
def auth():
 clock('authenticate start'); auth=json.loads((H/'INPUT_AUTH.json').read_text()); pins=[]
 for x in auth['selected']:
  y=pin(x['path']);assert y==x,(x,y);pins.append(y)
 for sealname in ('MAP_SEAL.json','PREDICTION_SEAL.json','OUTPUT_SEAL.json'):
  seal=json.loads((H/sealname).read_text());assert seal['status']=='SEALED'
  for x in seal['files']:
   y=pin(x['path']);assert y==x;pins.append(y)
 records=[]; packets=[]
 for study,base,prefix in [('229',A,'pilot'),('234',B,'main_v2')]:
  jobs=json.loads((base/'generated'/f'{prefix}_jobs.json').read_text()); ps=readlines(base/'generated'/f'{prefix}_packets.jsonl'); ss=readlines(base/'generated'/f'{prefix}_scores.jsonl');assert len(jobs)==len(ps)==len(ss)==(384 if study=='229' else 512)
  ids=set()
  for j,p,s in zip(jobs,ps,ss):
   ident=(p['id'],p['trial'],p.get('control',False));assert ident not in ids;ids.add(ident);assert all(p[k]==v for k,v in j.items());assert (s['id'],s['trial'],s.get('control',False))==ident
   assert p['book']==s['book'] and p['language']==s['language']==p['book']['language']==('en' if p['trial']%9<3 else 'fi');v,op=recount(p['S']);assert v==recount2(p['S'])==p['values']['S2']==s['S2'] and op==p['values']['opportunities32']
   records.append(dict(study=study,proxy=p['id']+('-assignment' if p.get('control',False) else ''),language=p['language'],book=p['book']['id'],S2=v,trial=p['trial']));packets.append(p)
  if study=='229':
   sizes=collections.Counter(p['trial'] for p in ps);assert len(sizes)==32 and set(sizes.values())=={12}
  else:
   for p,q in zip(ps[::2],ps[1::2]):
    assert (p['id'],q['id'])==('T0','TB3') and p['trial']==q['trial'] and p['book']==q['book'] and p['key']==q['key'] and p['source_hash']==q['baseline_source_hash']
 fresh=readlines(H/'generated/main_packets.jsonl');assert len(fresh)==64 and len({p['trial'] for p in fresh})==64
 for p in fresh:
  v,op=recount(p['S']);assert v==recount2(p['S'])==p['values']['S2'] and op==p['values']['opportunities32']
 dump(G/'records.json',records);dump(O/'AUTH.json',dict(status='PASS',pins=pins,fresh_pin=pin(H/'generated/main_packets.jsonl'),rows=len(records),fresh=len(fresh),groups={str(k):v for k,v in collections.Counter((x['study'],x['proxy'],x['language']) for x in records).items()}));clock('authenticate checkpoint')
def probs(rows):
 n=len(rows);assert n;v=[x['S2'] for x in rows];assert all(type(x)==int and 0<=x<=1152 for x in v);return [sum(x<66 for x in v)/n,sum(x==66 for x in v)/n,sum(x>66 for x in v)/n]
def compute(records):
 groups=collections.defaultdict(list)
 for r in records:groups[(r['study'],r['proxy'],r['language'])].append(r)
 names=sorted({(s,p) for s,p,l in groups}); assert len(names)==14
 table=[];bounds=[];books=[]
 for s,p in names:
  sub={l:groups[(s,p,l)] for l in ('en','fi')};P={l:probs(sub[l]) for l in sub};B={}
  for l in sub:
   rs=sub[l];v=[x['S2'] for x in rs];n=len(v);lt=sum(x<66 for x in v);le=sum(x<=66 for x in v);B[l]=[cp(lt,n),cp(le,n)]
   bounds.append(dict(study=s,proxy=p,language=l,n=n,less=lt,equal=le-lt,greater=n-le,probabilities=P[l],p_lt_bound=B[l][0],p_le_bound=B[l][1],simultaneous_confidence='at least 95% per proxy across 4 binomial quantities, Bonferroni'))
  for n in GRID:
   parts=[(n//2,P[l][0],P[l][1]) for l in sub];v=law(parts);a,b=other(parts);assert abs(v[1]-a)<1e-10 and abs(v[2]-b)<1e-10
   lo,hi=ranks(n)
   def tail(which,endpoint,cut,above):
    ps=[(n//2,B[l][which][endpoint]) for l in sub];d=dist(ps); x=float(sum(d[cut:]) if above else sum(d[:cut])); y=other([(m,p,0.) for m,p in ps])[1 if above else 0];assert abs(x-y)<1e-10;return x
   maxlow=tail(1,0,lo,False); maxhigh=tail(0,1,hi,True); minlow=tail(1,1,lo,False); minhigh=tail(0,0,hi,True)
   pool=probs(sub['en']+sub['fi']); pv=law([(n,pool[0],pool[1])]);table.append(dict(study=s,proxy=p,n=n,inclusion=v[0],exclusion_below=v[1],exclusion_above=v[2],inclusion_bounds=[max(0.,1-maxlow-maxhigh),min(1.,1-minlow-minhigh)],pooled_iid=pv))
 for n in GRID:
  alloc={};parts=[]
  for l in ('en','fi'):
   rows=groups[('234','TB3',l)];freq=collections.Counter(r['book'] for r in rows);a={str(k):(n//2*v)//len(rows) for k,v in freq.items()};order=sorted(freq,key=lambda k:(-((n//2*freq[k])%len(rows)),k))
   for k in order[:n//2-sum(a.values())]:a[str(k)]+=1
   alloc[l]=a
   for b,m in a.items():
    p=probs([r for r in rows if r['book']==int(b)]);parts.append((m,p[0],p[1]))
  v=law(parts);a,b=other(parts);assert abs(v[1]-a)<1e-10 and abs(v[2]-b)<1e-10;books.append(dict(n=n,allocation=alloc,probabilities=v))
 predictions={}
 for name,langs in [('en',['en']),('fi',['fi']),('pooled',['en','fi'])]:
  ps=[probs(groups[('234','TB3',l)]) for l in langs];parts=[(32,p[0],p[1]) for p in ps];intervals=[]
  for k in range(3):
   pairs=[(32,p[k]) for p in ps];cdf=np.cumsum(dist(pairs));ends=[int(np.searchsorted(cdf,.025)),int(np.searchsorted(cdf,.975))]
   for threshold,end in zip((.025,.975),ends):
    def conditional_cdf(t):
     if len(pairs)==1:return float(binom.cdf(t,*pairs[0]))
     m,p=pairs[-1];return float(sum(binom.pmf(j,m,p)*binom.cdf(t-j,*pairs[0]) for j in range(m+1)))
    assert conditional_cdf(end)+1e-12>=threshold and (end==0 or conditional_cdf(end-1)<threshold+1e-12)
   intervals.append(ends)
  predictions[name]=dict(n=32*len(langs),probabilities=law(parts),category_intervals=intervals,category_order=['less','equal','greater'])
 return table,bounds,books,predictions
def freshresult(fresh,pred):
 observed={};comparisons={}
 for name,langs in [('en',['en']),('fi',['fi']),('pooled',['en','fi'])]:
  v=sorted(recount(p['S'])[0] for p in fresh if p['language'] in langs);n=len(v);lo,hi=ranks(n);counts=[sum(x<66 for x in v),sum(x==66 for x in v),sum(x>66 for x in v)];contains=v[lo-1]<=66<=v[hi-1]
  observed[name]=dict(n=n,ranks=[lo,hi],endpoints=[v[lo-1],v[hi-1]],categories=counts,contains=contains)
  comparisons[name]=dict(containment=contains,in_intervals=[a<=x<=b for x,(a,b) in zip(counts,pred[name]['category_intervals'])])
 return dict(observed=observed,comparisons=comparisons,packets=len(fresh),characters=sum(sum(map(len,p['S'])) for p in fresh),accepted_plans=len(fresh),rejected_plans=sum(len(p['rejected_plans']) for p in fresh),status='PASS')
def physical(q):
 k=q['key'];deck=k['deck'];reads=k['read'];A=len(reads);assert sorted(deck)==list(range(83)) and len(set(reads))==A
 cache={}
 def randomizer(h,a):
  payload=json.dumps([214000000,'action','DP2',k['trial'],h,a],separators=(',',':')).encode();state=int.from_bytes(hashlib.sha256(payload).digest()[:4],'little')
  def below(n):
   nonlocal state
   mask=2**32-1;state=(state+0x6D2B79F5)&mask;t=((state^(state>>15))*(1|state))&mask;t=((t+(((t^(t>>7))*(61|t))&mask))&mask)^t
   return ((t^(t>>14))&mask)*n//2**32
  def shuffled(xs):
   z=list(xs)
   for i in range(len(z)-1,0,-1):
    j=below(i+1);z[i],z[j]=z[j],z[i]
   return z
  for _ in range(100000):
   u=list(range(83));f=shuffled(k['F']);g=shuffled(k['N'])
   for x,y in zip(k['F'],f):u[x]=y
   for x,y in zip(k['N'],g):u[x]=y
   for x,y in zip(shuffled(k['F']),shuffled(k['N'])):
    if below(10**9)/1e9<k['c']:u[x],u[y]=u[y],u[x]
   if reads[a] not in [u[x] for x in reads]:return u
  raise AssertionError('action cap')
 def action(h,a):
  if 'actions' in k:u=k['actions'][a]
  elif k['id']=='GX' and h[0]*(A+1)+h[1] not in k['gate_dp']:u=k['tc_actions'][a]
  else:
   tag=(*h,a)
   if tag not in cache:cache[tag]=randomizer(h,a)
   u=cache[tag]
  assert sorted(u)==list(range(83)) and reads[a] not in [u[x] for x in reads]
  return u
 pi=k.get('pi',list(range(A)))
 for pt,ct in zip(q['pt'],q['S']):
  d=deck[:];h=[A]*k.get('H',0)
  for letter,c in zip(pt,ct):
   physical_letter=pi[letter];assert d[reads[physical_letter]]==c
   inverse=[i for i,r in enumerate(reads) if d[r]==c];assert inverse==[physical_letter]
   u=action(h,physical_letter);d=[d[x] for x in u]
   if h:h=h[1:]+[physical_letter]
  assert len(pt)==len(ct) and all(x!=y for x,y in zip(ct,ct[1:]))
 assert q['language']==q['book']['language']
 return True
def compare(a,b,path=''):
 dif=[]
 if isinstance(a,dict) and isinstance(b,dict):
  for k in sorted(set(a)|set(b)):
   if k not in a or k not in b:dif.append(path+'/'+k+': missing')
   else:dif+=compare(a[k],b[k],path+'/'+k)
 elif isinstance(a,list) and isinstance(b,list):
  if len(a)!=len(b):dif.append(path+': length')
  for i,(x,y) in enumerate(zip(a,b)):dif+=compare(x,y,path+'/'+str(i))
 elif isinstance(a,(int,float)) and not isinstance(a,bool) and isinstance(b,(int,float)) and not isinstance(b,bool):
  if not math.isfinite(a) or not math.isfinite(b) or (isinstance(a,int) and isinstance(b,int) and a!=b) or abs(a-b)>1e-10:dif.append(path+': numeric')
 elif type(a)!=type(b) or a!=b:dif.append(path+': value')
 return dif
def finalizer(jobs,packets):
 assert len(jobs)==len(packets) and len({p['trial'] for p in packets})==len(packets)
 out=[]
 for j,p in zip(jobs,packets):
  assert all(p[k]==v for k,v in j.items());physical(p);v,op=recount(p['S']);assert v==p['values']['S2'] and v==recount2(p['S']) and op==p['values']['opportunities32']
  out.append({'trial':p['trial'],'S2':v,'language':p['language'],'book':p['book']['id']})
 return out
def file_finalizer(job_path,packet_path,output_path):
 jobs=json.loads(Path(job_path).read_text());packets=readlines(packet_path);result=finalizer(jobs,packets);dump(Path(output_path),{'status':'PASS','rows':result});return json.loads(Path(output_path).read_text())
def rehearsal():
 clock('rehearsal start');started=time.monotonic();records=json.loads((G/'records.json').read_text());fresh=readlines(H/'generated/main_packets.jsonl');jobs=json.loads((H/'generated/main_jobs.json').read_text()); assert len(jobs)==len(fresh)==64
 table,bounds,books,pred=compute(records);assert len(table)==154 and len(bounds)==28 and len(books)==11
 dump(G/'rehearsal_jobs.json',jobs[:8]);(G/'rehearsal_packets.jsonl').write_text(''.join(json.dumps(x)+'\n' for x in fresh[:8]));fin=file_finalizer(G/'rehearsal_jobs.json',G/'rehearsal_packets.jsonl',G/'rehearsal_final.json');assert len(fin['rows'])==8
 selected={}
 for base,prefix,study in [(A,'pilot','229'),(B,'main_v2','234')]:
  for p in readlines(base/'generated'/f'{prefix}_packets.jsonl'):selected.setdefault((study,p['id'],p.get('control',False),p['language']),p)
 assert len(selected)==28
 for packet in selected.values():physical(packet)
 # Full schema comparator with synthetic target and mutations in every output type.
 target={'MAP':table,'CATEGORY_BOUNDS':bounds,'BOOK_SENSITIVITY':books,'PREDICTIONS':pred,'FRESH_RESULT':freshresult(fresh,pred)}
 import copy
 assert not compare(target,copy.deepcopy(target))
 for key in target:
  corrupt=copy.deepcopy(target)
  if key=='MAP':corrupt[key][0]['inclusion']+=.01
  elif key=='CATEGORY_BOUNDS':corrupt[key][0]['less']+=1
  elif key=='BOOK_SENSITIVITY':corrupt[key][0]['probabilities'][0]+=.01
  elif key=='PREDICTIONS':corrupt[key]['fi']['category_intervals'][0][0]+=1
  else:corrupt[key]['comparisons']['fi']['in_intervals'][0]=not corrupt[key]['comparisons']['fi']['in_intervals'][0]
  # Rehashing corrupt science must not conceal comparison failure.
  dump(G/'corrupt.json',corrupt); assert pin(G/'corrupt.json')['sha256'] and compare(target,corrupt)
 corrupt=copy.deepcopy(target);corrupt['MAP'].pop();assert compare(target,corrupt)
 corrupt=copy.deepcopy(target);corrupt['MAP'].append(corrupt['MAP'][0]);assert compare(target,corrupt)
 try:finalizer(jobs[:8],fresh[:7])
 except AssertionError:pass
 else:raise ValueError('missing undetected')
 bad=copy.deepcopy(fresh[:8]);bad[1]=bad[0]
 try:finalizer(jobs[:8],bad);raise ValueError('duplicate undetected')
 except AssertionError:pass
 bad=copy.deepcopy(fresh[:1]);bad[0]['values']['S2']+=1
 try:finalizer(jobs[:1],bad);raise ValueError('scientific corruption undetected')
 except AssertionError:pass
 (G/'truncated.json').write_text('{"rows":[')
 try:json.loads((G/'truncated.json').read_text());raise ValueError('truncation undetected')
 except json.JSONDecodeError:pass
 for p in (0,.1,.5,.9,1):
  d=dist([(32,p),(32,p)]);assert abs(sum(d)-1)<1e-12
 assert law([(32,.1,.2),(32,.8,.0)])!=law([(64,.45,.1)])
 assert law([(32,.25,.1),(32,.25,.1)])==law([(64,.25,.1)]) or max(abs(a-b) for a,b in zip(law([(32,.25,.1),(32,.25,.1)]),law([(64,.25,.1)])))<1e-12
 for p in (0,.2,.5,.8,1):
  for q in (p,1):
   assert sum(dist([(64,p)])[:2])+1e-12>=sum(dist([(64,q)])[:2]);assert sum(dist([(64,p)])[63:])<=sum(dist([(64,q)])[63:])+1e-12
 try:probs([{'S2':-1}])
 except AssertionError:pass
 else:raise ValueError('corrupt category accepted')
 # Rational endpoint law: two independent Bernoulli strata enumerate all outcomes.
 for p,q in [(Fraction(1,4),Fraction(2,3)),(Fraction(0),Fraction(1))]:
  t=dist([(2,float(p)),(3,float(q))]);exact=[Fraction(0)]*6
  for x in itertools.product((0,1),repeat=5):exact[sum(x)]+=math.prod((p if z else 1-p) for z in x[:2])*math.prod((q if z else 1-q) for z in x[2:])
  assert max(abs(a-float(b)) for a,b in zip(t,exact))<1e-12
 # Enumerate a rational three-category uncertainty rectangle and verify the union bound.
 for p in (Fraction(1,4),Fraction(1,2)):
  for q in (Fraction(1,2),Fraction(3,4)):
   parts=[(2,float(p),float(q-p)),(3,float(p),float(q-p))];v=law(parts);assert 0<=v[0]<=1 and abs(sum(v)-1)<1e-12
   lower=max(0,1-law([(2,.25,.25),(3,.25,.25)])[1]-law([(2,.5,.25),(3,.5,.25)])[2]);upper=min(1,1-law([(2,.5,.25),(3,.5,.25)])[1]-law([(2,.25,.25),(3,.25,.25)])[2]);assert lower-1e-12<=v[0]<=upper+1e-12
 elapsed=time.monotonic()-started;forecast=elapsed*4+1500;assert forecast<10800-(time.time()-datetime.datetime.fromisoformat('2026-10-29T19:12:41+00:00').timestamp())
 dump(O/'REHEARSAL.json',dict(status='PASS',map_rows=len(table),physical_packets=8,proxy_physical_packets=28,elapsed_seconds=elapsed,forecast_seconds_with_25_min_reserve=forecast,checks=['full schema comparator corruption','correct hash wrong data','missing duplicate rows','truncated file','physical and count finalizer','unequal balanced and pooled','rational endpoint','normalization']))
 clock('rehearsal checkpoint')
def freeze():
 clock('controlling freeze');assert all(json.loads((O/f).read_text())['status']=='PASS' for f in ['CAPABILITY.json','AUTH.json','REHEARSAL.json'])
 dump(O/'FREEZE.json',dict(status='SEALED',utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),script=pin(O/'rebuild265.py'),protocol=pin(H/'PROTOCOL.json'),grid=GRID,comparison='all scientific fields of MAP, CATEGORY_BOUNDS, BOOK_SENSITIVITY, PREDICTIONS, FRESH_RESULT; execution-only elapsed, regeneration and replay counts excluded',exposure='254 published note fully read before design; prediction and allocation code inspected; schema-only projection before freeze; no blindness claim'))
def production():
 clock('production start');assert json.loads((O/'FREEZE.json').read_text())['script']==pin(O/'rebuild265.py')
 records=json.loads((G/'records.json').read_text());table,bounds,books,pred=compute(records);fresh=readlines(H/'generated/main_packets.jsonl');jobs=json.loads((H/'generated/main_jobs.json').read_text());file_finalizer(H/'generated/main_jobs.json',H/'generated/main_packets.jsonl',G/'independent_final.json')
 selected={}
 for base,prefix,study in [(A,'pilot','229'),(B,'main_v2','234')]:
  for p in readlines(base/'generated'/f'{prefix}_packets.jsonl'):
   key=(study,p['id']+('-assignment' if p.get('control',False) else ''),p['language'])
   if key not in selected:selected[key]=p
 assert len(selected)==28
 for p in selected.values():physical(p)
 freshout=freshresult(fresh,pred)
 for name,obj in [('MAP',table),('CATEGORY_BOUNDS',bounds),('BOOK_SENSITIVITY',books),('PREDICTIONS',pred),('FRESH_RESULT',freshout)]:dump(O/(name+'.json'),obj)
 crossings=[]
 for study,proxy in sorted({(x['study'],x['proxy']) for x in table}):
  rows=[x for x in table if (x['study'],x['proxy'])==(study,proxy)];first=lambda field,t:next((x['n'] for x in rows if field(x)>=t),None)
  crossings.append(dict(study=study,proxy=proxy,inclusion_80=first(lambda x:x['inclusion'],.8),inclusion_95=first(lambda x:x['inclusion'],.95),exclusion_80=first(lambda x:x['exclusion_below']+x['exclusion_above'],.8),exclusion_95=first(lambda x:x['exclusion_below']+x['exclusion_above'],.95)))
 dump(O/'CROSSINGS.json',crossings)
 clean=G/'clean';clean.mkdir(exist_ok=True)
 regenerated=compute(json.loads((G/'records.json').read_text()))
 for name,obj in zip(('MAP','CATEGORY_BOUNDS','BOOK_SENSITIVITY','PREDICTIONS'),regenerated):
  dump(clean/(name+'.json'),obj);assert not compare(obj,json.loads((O/(name+'.json')).read_text()))
 dump(O/'AUDIT.json',dict(status='PASS',physical_proxy=28,physical_fresh=64,independent_recounts=960,map_rows=154,endpoint_cross_checks=616,regenerated=[pin(clean/(name+'.json')) for name in ('MAP','CATEGORY_BOUNDS','BOOK_SENSITIVITY','PREDICTIONS')],max_probability_sum_error=max(abs(x['inclusion']+x['exclusion_below']+x['exclusion_above']-1) for x in table)))
 dump(O/'OUTPUT_SEAL.json',dict(status='SEALED',files=[pin(O/(name+'.json')) for name in ('MAP','CATEGORY_BOUNDS','BOOK_SENSITIVITY','PREDICTIONS','FRESH_RESULT','CROSSINGS','AUDIT')],physical_fresh=64,physical_proxy=28,recount=960));clock('production sealed')
def comparison():
 clock('comparison start');seal=json.loads((O/'OUTPUT_SEAL.json').read_text());assert all(pin(x['path'])==x for x in seal['files']);dif={}
 for name in ('MAP','CATEGORY_BOUNDS','BOOK_SENSITIVITY','PREDICTIONS','FRESH_RESULT'):
  a=json.loads((O/(name+'.json')).read_text());b=json.loads((H/(name+'.json')).read_text())
  if name=='FRESH_RESULT':
   for k in ('elapsed_seconds','clean_regeneration','seed_replays'):b.pop(k)
  dif[name]=compare(a,b)
 dump(O/'COMPARISON.json',dict(status='PASS' if not any(dif.values()) else 'DISCREPANCY',differences=dif));clock('comparison checkpoint')
if __name__=='__main__':
 import sys
 {'controls':controls,'auth':auth,'rehearsal':rehearsal,'freeze':freeze,'production':production,'compare':comparison}[sys.argv[1]]()
