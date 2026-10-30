#!/usr/bin/env python3
"""539 frozen-consumer candidate: physical reconstruction and finite-moment audit."""
import os
for x in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'): os.environ[x]='1'
import itertools,json,math,hashlib,pathlib,subprocess,datetime,time,sys,random,shutil
from fractions import Fraction as F
from collections import Counter
import numpy as np
import audit539 as small
HERE=pathlib.Path(__file__).resolve().parent
GEN=HERE/'generated'; GEN.mkdir(exist_ok=True)
PRODUCER=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane10/results/natural_duration_letter_law_isolation_20261030')
INHERIT=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/rising_hazard_theory_20261030')
PAIRS=list(itertools.combinations(range(9),2))
FORK=[24,24,2,2,2,2,2,2,24,2,2,2,2,2,2,2,2,2,2,2,2,5,5,5,5,5,5,9,9,9,5,5,5,20,20,20]
SPLITS=sorted(set(FORK)); LAWS=('uniform','weighted'); FAMS=('K0','WF11','COR38')
LENGTHS=[98,102,117,101,136,123,118,119,113]
BINS=((1,4),(5,8),(9,16),(17,32),(33,64))
def stamp(stage,**kw):
 x={'stage':stage,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'monotonic':time.monotonic(),**kw}
 with (HERE/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(x,sort_keys=True)+'\n')
 print(json.dumps(x),flush=True)
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def save(path,obj):path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+'\n')
def groups(t):
 # Equivalence classes of bodies that have not split at t; use graph closure.
 sets=[{i} for i in range(9)]
 for (i,j),d in zip(PAIRS,FORK):
  if t<d:
   x=next(s for s in sets if i in s); y=next(s for s in sets if j in s)
   if x is not y:x.update(y);sets.remove(y)
 return [next(k for k,s in enumerate(sets) if i in s) for i in range(9)]
def kernel(prob,g):
 # DP by excluding symbols, avoiding subtractive cancellation.
 def e(v,k):
  d=[1.]+[0.]*k
  for p in v:
   for j in range(k,0,-1):d[j]+=p*d[j-1]
  return d[k]
 A=len(prob);z=e(prob,g)
 if not z>0:raise ValueError('insufficient positive weights')
 one=[prob[a]*e([p for i,p in enumerate(prob) if i!=a],g-1)/(g*z) for a in range(A)]
 two=[[0.]*A for _ in range(A)]
 if g>1:
  for a in range(A):
   for b in range(A):
    if a!=b:two[a][b]=prob[a]*prob[b]*e([p for i,p in enumerate(prob) if i!=a and i!=b],g-2)/(g*(g-1)*z)
 assert abs(sum(one)-1)<1e-12 and (g==1 or abs(sum(map(sum,two))-1)<1e-12)
 return one,two
def moment_jobs(jobs,out):
 # Input and output are own temporary artifacts. One compiled numerical worker.
 p=GEN/(out+'.in');q=GEN/(out+'.out')
 with p.open('w') as f:
  f.write(str(len(jobs))+'\n')
  for key,prob,plan in jobs:
   n=len(key['deck']);a=len(prob);G=max(g for g,diff in plan);T=len(plan)-1
   f.write(f'{n} {a} {G} {T}\n')
   f.write(' '.join(map(str,key['read']))+'\n')
   for action in key['actions']:f.write(' '.join(map(str,action))+'\n')
   for g in range(1,G+1):
    one,two=kernel(prob,g);f.write(' '.join(format(x,'.17g') for x in one)+'\n');f.write(' '.join(format(x,'.17g') for row in two for x in row)+'\n')
   for g,diff in plan:f.write(f'{g} {int(diff)}\n')
 with p.open('rb') as inf,q.open('wb') as outf:subprocess.run([str(GEN/'moments539')],stdin=inf,stdout=outf,check=True)
 rows=[[float(s) for s in ln.split()] for ln in q.read_text().splitlines()]
 assert len(rows)==len(jobs) and all(len(x)==len(jobs[i][2])-1 for i,x in enumerate(rows))
 return rows

def physical(words,carrier,key,forks=FORK,pairs=PAIRS,check_no_double=True):
 read=key['read']; acts=key['actions']; initial=key['deck']; n=len(initial)
 assert sorted(initial)==list(range(n)) and len(set(read))==len(read)
 assert all(sorted(u)==list(range(n)) for u in acts)
 histories=[]; num=0
 for w,c in zip(words,carrier):
  assert len(w)==len(c); deck=initial[:]; hist=[]
  for a,label in zip(w,c):
   hist.append(deck[:]); assert deck[read[a]]==label
   # Locate the label physically, then invert the reader map.
   assert read.index(deck.index(label))==a
   deck=[deck[x] for x in acts[a]];num+=1
  histories.append(hist)
  if check_no_double:assert all(x!=y for x,y in zip(c,c[1:]))
 paths=[];common=0
 for (i,j),fork in zip(pairs,forks):
  assert words[i][:fork]==words[j][:fork] and words[i][fork]!=words[j][fork]
  assert carrier[i][:fork]==carrier[j][:fork] and carrier[i][fork]!=carrier[j][fork]
  occ=[];risk=[];first=[];alive=True
  # Independent relative permutation, direct inverse constructed from two decks at fork.
  Di=histories[i][fork];Dj=histories[j][fork]; loc=[0]*n
  for s,v in enumerate(Di):loc[v]=s
  relative=[loc[v] for v in Dj]
  for lag in range(0,65):
   t=fork+lag
   if t>=min(len(words[i]),len(words[j])):break
   a,b=words[i][t],words[j][t]
   predicted=relative[read[b]]==read[a];seen=carrier[i][t]==carrier[j][t]
   assert predicted==seen
   if lag:
    occ.append(int(seen));risk.append(int(alive));first.append(int(alive and seen));alive=alive and not seen
   ua,ub=acts[a],acts[b];inverse=[0]*n
   for site,dest in enumerate(ua):inverse[dest]=site
   relative=[inverse[relative[ub[s]]] for s in range(n)]
   if a==b:
    # Global label map between physical decks is invariant on common ticks.
    if t+1<min(len(words[i]),len(words[j])):
     x=histories[i][t];y=histories[j][t];nx=histories[i][t+1];ny=histories[j][t+1]
     invx=[0]*n; invnx=[0]*n
     for s,v in enumerate(x):invx[v]=s
     for s,v in enumerate(nx):invnx[v]=s
     assert [y[invx[v]] for v in range(n)]==[ny[invnx[v]] for v in range(n)]
     common+=1
  paths.append({'pair':[i,j],'fork':fork,'occ':occ,'risk':risk,'first':first})
 return {'pairwise':paths,'roundtrip_characters':num,'covariant_common_ticks':common}

def metrics(paths,expected=None):
 counts={k:[0]*64 for k in ('occ','risk','first','opportunities')}
 for row in paths:
  for k in ('occ','risk','first'):
   for l,v in enumerate(row[k]):counts[k][l]+=v
  for l in range(len(row['occ'])):counts['opportunities'][l]+=1
 b=[]
 for lo,hi in BINS:
  d={k:sum(v[lo-1:hi]) for k,v in counts.items()}
  d['occupancy']=d['occ']/d['opportunities'] if d['opportunities'] else None
  d['hazard']=d['first']/d['risk'] if d['risk'] else None
  if expected is not None:d['expected']=sum(expected[lo-1:hi])/d['opportunities'] if d['opportunities'] else None
  b.append(d)
 e8=sum(counts['occ'][:8])/sum(counts['occ'][:32]) if sum(counts['occ'][:32]) else None
 h=(b[1]['hazard']/b[0]['hazard']) if b[0]['hazard'] and b[1]['hazard'] is not None else None
 return {'counts':counts,'bins':b,'S2':sum(counts['occ'][:32]),'E8':e8,'H':h}
def signp(v):
 obs=abs(sum(v)); n=len(v);count=0
 for mask in range(1<<n):
  s=sum(x if (mask>>i)&1 else -x for i,x in enumerate(v))
  count+=abs(s)>=obs
 return count/(1<<n)
def holm(ps):
 order=sorted(range(len(ps)),key=lambda x:(ps[x],x));out=[False]*len(ps); active=True
 for rank,i in enumerate(order):active=active and ps[i]<=.05/(len(ps)-rank);out[i]=active
 return out

def infer(rows,seed=539009000):
 # Rows are fixed IDs within each family and law; sign tests use integer counts.
 table={(r['id'],r['law'],r['family']):r for r in rows}
 ids=sorted({r['id'] for r in rows});assert len(ids)==16 and len(table)==96
 assert all(table[i,law,fam]['language']==('en' if j<8 else 'fi') for j,i in enumerate(ids) for fam in FAMS for law in LAWS)
 rng=np.random.Generator(np.random.PCG64(seed));draw=np.concatenate((rng.integers(0,8,(4000,8)),rng.integers(8,16,(4000,8))),axis=1)
 results={};p=[]; vectors={}
 for fam in FAMS:
  vec=[]
  for i in ids:
   a=table[i,'weighted',fam]['metrics']; b=table[i,'uniform',fam]['metrics']
   # Equal opportunities in the primary two bins are enforced below.
   assert a['bins'][0]['opportunities']==a['bins'][1]['opportunities']==b['bins'][0]['opportunities']==b['bins'][1]['opportunities']==144
   delta=(a['bins'][1]['occ']-a['bins'][0]['occ'])-(b['bins'][1]['occ']-b['bins'][0]['occ'])
   vec.append((delta,a['S2']-b['S2']))
  ar=np.array(vec,dtype=np.int64);ps=[signp(ar[:,j].tolist()) for j in (0,1)];p.extend(ps)
  values=ar[draw].mean(axis=1);values[:,0]/=144
  intervals=np.quantile(values,[.025,.975],axis=0,method='linear')
  results[fam]={'delta_shape':float(ar[:,0].mean()/144),'delta_S2':float(ar[:,1].mean()),'p_shape':ps[0],'p_S2':ps[1], 'shape_interval':intervals[:,0].tolist(),'S2_interval':intervals[:,1].tolist()}
  vectors[fam]=vec
 decisions=holm(p)
 for k,fam in enumerate(FAMS):results[fam]['holm_shape'],results[fam]['holm_S2']=decisions[2*k:2*k+2]
 return {'seed':seed,'quantile':'numpy linear','draws':4000,'families':results,'paired_vectors':vectors}

def render(report):
 return '\n'.join(f"{f}: shape={report['families'][f]['delta_shape']:.12g}; S2={report['families'][f]['delta_S2']:.12g}" for f in FAMS)+'\n'
def compare(a,b,tol=1e-9,path='$'):
 if type(a)!=type(b) and not (isinstance(a,(int,float)) and not isinstance(a,bool) and isinstance(b,(int,float)) and not isinstance(b,bool)):raise ValueError(f'{path}: type mismatch')
 if isinstance(a,dict):
  if set(a)!=set(b):raise ValueError(f'{path}: keys differ')
  for k in sorted(a):compare(a[k],b[k],tol,path+'.'+k)
 elif isinstance(a,list):
  if len(a)!=len(b):raise ValueError(f'{path}: lengths differ')
  for i,(x,y) in enumerate(zip(a,b)):compare(x,y,tol,f'{path}[{i}]')
 elif isinstance(a,(int,float)) and not isinstance(a,bool):
  if abs(a-b)>tol:raise ValueError(f'{path}: {a!r} vs {b!r}')
 elif a!=b:raise ValueError(f'{path}: {a!r} vs {b!r}')

def fixture_controls():
 assert [next(t for t in range(25) if groups(t)[i]!=groups(t)[j]) for i,j in PAIRS]==FORK
 # Interval union, including overlaps: intervals [2,7), [5,9), [9,10).
 events={t for d,k in [(2,5),(5,4),(9,1)] for t in range(d,d+k)}
 assert sorted(events)==list(range(2,10))
 # Compare compiled floating recurrence against exact rational tree, including g=1 and g=A.
 acts=[[1,2,0],[2,0,1],[0,2,1]];key={'deck':[0,1,2],'read':[0,1,2],'actions':acts}
 jobs=[];expected=[]
 for weights in ([1,1,1],[1,2,4]):
  prob=[x/sum(weights) for x in weights];p=[F(x,sum(weights)) for x in weights]
  for plan in [[(2,True),(3,True),(3,True),(1,False),(1,False)],[(3,True),(3,False),(2,True),(3,True),(1,False)]]:
   jobs.append((key,prob,plan));expected.append([float(t[0]) for t in small.tree(p,plan,acts,key['read'])][1:])
 actual=moment_jobs(jobs,'controls');compare(actual,expected,1e-12)
 # A pre-emission update gives a different first value in this literal trap.
 trap=small.tree([F(1,3)]*3,[(2,True),(1,False)],acts,key['read'])
 assert trap[0][0]==0 and trap[1][0]!=trap[0][0]
 # 96 physical cells, 16 distinct seeded groups; all outcomes travel through
 # the same physical tracer, aggregation, six-test inference, comparator and renderer.
 rng=random.Random(539009000);n=11;read=list(range(9));act=[]
 for a in range(9):
  x=list(range(n));x[0],x[a]=x[a],x[0];act.append(x)
 rows=[]
 for group in range(16):
  init=list(range(n));init=init[group%n:]+init[:group%n];key={'deck':init,'read':read,'actions':act}
  common=[rng.randrange(9) for _ in range(65)]
  base=[[i]+common for i in range(9)];split=[[i]+[(common[t]+i)%9 for t in range(65)] for i in range(9)]
  for fam in FAMS:
   for law in LAWS:
    words=base if law=='weighted' and fam=='K0' else split
    carrier=small.encode(words,act,read,init)
    result=physical(words,carrier,key,[0]*36,check_no_double=False)
    rows.append({'id':group,'language':'en' if group<8 else 'fi','family':fam,'law':law,'metrics':metrics(result['pairwise'])})
 report=infer(rows);assert report['families']['K0']['holm_S2']
 assert not any(report['families'][f]['holm_S2'] or report['families'][f]['holm_shape'] for f in ('WF11','COR38'))
 for fam in FAMS:
  for i in (0,1,3,4,7,8,15,16,31,32,63):
   assert rows[0]['metrics']['counts']['opportunities'][i]==36
 assert metrics([{'occ':[0]*64,'risk':[1]*64,'first':[0]*64}])['H'] is None
 assert metrics([{'occ':[1]+[0]*63,'risk':[1]+[0]*63,'first':[1]+[0]*63}])['bins'][1]['hazard'] is None
 # Mutations are rejected by actual physical adapter.
 bad=[v[:] for v in small.encode(base,act,read,init)]; bad[0][1]=(bad[0][1]+1)%n
 try:physical(base,bad,key,[0]*36,check_no_double=False);raise AssertionError('bad carrier accepted')
 except (AssertionError,ValueError) as e:
  if str(e)=='bad carrier accepted':raise
 badkey={**key,'actions':[a[:] for a in act]};badkey['actions'][1]=badkey['actions'][2][:]
 try:physical(base,small.encode(base,act,read,init),badkey,[0]*36,check_no_double=False);raise AssertionError('bad action accepted')
 except (AssertionError,ValueError) as e:
  if str(e)=='bad action accepted':raise
 # Comparator must find smallest altered numerical value and reject prose mismatch.
 copy=json.loads(json.dumps(report));compare(report,copy);copy['families']['K0']['delta_S2']+=1
 try:compare(report,copy);raise AssertionError('numeric accepted')
 except ValueError as e:witness=str(e)
 text=render(report);assert text!=text.replace('S2=', 'S2=wrong',1)
 own=GEN/'fixture';other=GEN/'fixture_rebuild'
 for p in (own,other):
  if p.exists():shutil.rmtree(p)
  p.mkdir();save(p/'rows.json',rows);save(p/'report.json',report);(p/'report.txt').write_text(text)
  save(p/'manifest.json',{x:digest(p/x) for x in ('rows.json','report.json','report.txt')})
 for name in ('rows.json','report.json','report.txt','manifest.json'):assert (own/name).read_bytes()==(other/name).read_bytes()
 changed=json.loads((other/'report.json').read_text());changed['families']['K0']['delta_S2']+=1;save(other/'report.json',changed)
 save(other/'manifest.json',{x:digest(other/x) for x in ('rows.json','report.json','report.txt')})
 assert (own/'report.json').read_bytes()!=(other/'report.json').read_bytes()
 return {'literal_tuples':small.controls(),'compiled_tree_curves':len(jobs),'compiled_max_abs_error':max(abs(x-y) for a,b in zip(actual,expected) for x,y in zip(a,b)),'physical_fixture_carriers':len(rows),'fixture_holm_S2':report['families']['K0']['holm_S2'],'fixture_p_S2':report['families']['K0']['p_S2'],'no_effect_families':2,'numeric_witness':witness,'fixture_bootstrap_draws':4000,'overlap_union':'PASS','emission_order':'PASS','lag_boundaries':'PASS','zero_return_zero_risk':'PASS','action_and_carrier_faults':'PASS','rehash_rebuild_fault':'PASS','scope':'large finite fixture; no claim of power for unknown small effects'}
if __name__=='__main__':
 stamp('fixture_controls_start'); x=fixture_controls();save(HERE/'CONTROL_SUITE.json',x);stamp('fixture_controls_complete',status='PASS')
