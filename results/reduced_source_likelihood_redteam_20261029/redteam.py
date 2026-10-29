#!/usr/bin/env python3
"""Independent sparse variable elimination and physical replay of step 157."""
import os
for v in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'): os.environ[v]='1'
import json, math, itertools, hashlib, importlib.util, time, datetime, sys
from pathlib import Path
R=Path(__file__).resolve().parent
P=Path('/Users/vycdev/code/NoitaEyePuzzle-lane5/results/soft_prior_crib_solver_20261029')
G=P/'generated/calibration'
MODEL=Path('/Users/vycdev/code/NoitaEyePuzzle-lane5/results/differential_crib_solver_20261029/model.py')
def load(p): return json.loads(p.read_text())
def dump(p,x): p.write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n')
def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def tree(pt):
 return [next((t for t,(x,y) in enumerate(zip(pt[i],pt[j])) if x!=y),min(len(pt[i]),len(pt[j]))) for i in range(len(pt)) for j in range(i+1,len(pt))]
def legal(k):
 n=k['n']; a=k['a']; ids=list(range(n)); reads=k['read']; S=k['S']
 if sorted(S)!=ids or len(reads)!=a or len(set(reads))!=a or any(x not in ids for x in reads) or len(k['actions'])!=a or len(k['pairs'])!=a or sorted(k['deck'])!=ids: return False
 for j in range(a):
  u=S[:]
  if len(k['pairs'][j])!=k['m']:return False
  for x,y in k['pairs'][j]:
   if x==y or x not in ids or y not in ids:return False
   u[x],u[y]=u[y],u[x]
  if u!=k['actions'][j] or reads[j] in [u[x] for x in reads]:return False
 return True
def decode(k,ct):
 out=[]
 for row in ct:
  deck=k['deck'][:]; text=[]
  for label in row:
   inverse={deck[s]:a for a,s in enumerate(k['read'])}
   if label not in inverse:return None
   a=inverse[label]; text.append(a); deck=[deck[x] for x in k['actions'][a]]
  out.append(text)
 return out
def encode(k,pt):
 result=[]
 for row in pt:
  deck=k['deck'][:]; c=[]
  for a in row:
   c.append(deck[k['read'][a]]); deck=[deck[x] for x in k['actions'][a]]
  result.append(c)
 return result

def likelihood(pt,p, logmode=True):
 """Eliminate independent background and BE, keeping only constrained motif symbols."""
 if tree(pt)!=p['prefix']:return -math.inf
 A=p['a']; B=len(pt); L=max(map(len,pt)); mat=[[0]*B for _ in range(B)]; z=0
 for i in range(B):
  for j in range(i+1,B):mat[i][j]=mat[j][i]=p['prefix'][z];z+=1
 opens=list(map(max,mat)); forks={t:ch for t,g,ch in p['forks']}; blocks={}
 for t,g,ch in p['forks']:
  for k in range(p['block_length']):
   assert t+1+k not in blocks; blocks[t+1+k]=ch
 cache={}
 def background(t,obs):
  key=(t,obs)
  if key in cache:return cache[key]
  children=forks.get(t,[]); assignments=list(itertools.permutations(range(A),len(children))) if children else [()]
  parent={i:j for j,c in enumerate(children) for i in c}; terms=[]
  for base in range(A):
   for vals in assignments:
    prob=1.0
    for i in obs:
     initial=vals[parent[i]] if i in parent else base
     prob*= (.88 if pt[i][t]==initial else .12/(A-1)) if t>opens[i] else float(pt[i][t]==initial)
    terms.append(prob)
  cache[key]=math.fsum(terms)/(A*len(assignments)); return cache[key]
 totals=[]
 for m in range(p['motif_min'],p['motif_max']+1):
  ranges=[range(opens[i]+1,len(pt[i])-m-off+1) for i,off in zip((1,2),p['motif_offsets'])]
  count=len(ranges[0])*len(ranges[1]); assert count
  for s1,s2 in itertools.product(*ranges):
   maps=[{} for _ in range(L)]
   for i,s,off in zip((1,2),(s1,s2),p['motif_offsets']):
    for shift in (0,off):
     for j in range(m):
      assert i not in maps[s+shift+j];maps[s+shift+j][i]=j
   states={(-1,)*m:1.0}; logscale=0.0
   for t in range(L):
    bodies=[i for i in range(B) if t<len(pt[i])]; choices=blocks.get(t,[[]]); options=[]
    for child in choices:
     active=set(child).intersection(bodies)
     if active and len({pt[i][t] for i in active})!=1:continue
     mass=(1/A if active else 1)/len(choices)
     constrained={i:j for i,j in maps[t].items() if i not in active}
     obs=tuple(i for i in bodies if i not in active and i not in constrained)
     mass*=background(t,obs)
     assign={}; valid=True
     for i,j in constrained.items():
      if j in assign and assign[j]!=pt[i][t]:valid=False;break
      assign[j]=pt[i][t]
     if valid and mass:options.append((assign,mass))
    nxt={}
    for state,weight in states.items():
     for assign,mass in options:
      if any(state[j]!=-1 and state[j]!=v for j,v in assign.items()):continue
      s=list(state)
      for j,v in assign.items():s[j]=v
      s=tuple(s);nxt[s]=nxt.get(s,0.0)+weight*mass
    states=nxt
    if not states:break
    if logmode:
     scale=max(states.values());states={s:v/scale for s,v in states.items()};logscale+=math.log(scale)
   if states:
    val=math.fsum(v*A**(-sum(x!=-1 for x in s)) for s,v in states.items())
    totals.append(math.log(val)+logscale-math.log(count)-math.log(p['motif_max']-p['motif_min']+1))
 if not totals:return -math.inf
 top=max(totals);return top+math.log(math.fsum(math.exp(x-top) for x in totals))

def get_model():
 spec=importlib.util.spec_from_file_location('generator142',MODEL);mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod);return mod

def setup():
 manifest=load(P/'GENERATED_MANIFEST.json'); allow={x['path']:x for x in manifest['files'] if any(x['path']==f'generated/calibration/{prefix}_{tag}.json' for tag in range(157000100,157000108) for prefix in ('input','wrong_keys','rows'))}
 assert len(allow)==24
 for name,x in allow.items():
  f=P/name;assert f.stat().st_size==x['bytes'] and digest(f)==x['sha256'],name
 model=get_model(); cases=[]
 for tag in range(157000100,157000108):
  packet,truth=model.plant(model.params(11),tag);saved=load(G/f'input_{tag}.json');assert packet==saved
  cases.append((tag,packet,truth,load(G/f'wrong_keys_{tag}.json'),load(G/f'rows_{tag}.json')))
 return cases

def run(which):
 cases=setup(); calibration={c['case']:c for c in load(P/'CALIBRATION.json')['cases']}; results=[]; cache={}; discrepancies=[]; maxerr=0; start=time.monotonic()
 selected={(157000100,0),(157000100,1),(157000100,9),(157000100,54)}
 for tag,packet,truth,keys,rows in cases:
  if which=='pilot' and tag not in (157000100,157000101):continue
  pt=truth['plaintext'];k=truth['key'];ct=packet['ciphertext']; assert legal(k) and decode(k,ct)==pt and encode(k,pt)==ct
  def score(text):
   key=tuple(map(tuple,text))
   if key not in cache:cache[key]=likelihood(text,packet['params'])
   return cache[key]
  st=score(pt);err=abs(st-calibration[tag]['true_score']);maxerr=max(maxerr,err)
  if err>1e-9:discrepancies.append([tag,'reference',err])
  closure=set(k['read'])
  while True:
   new=closure|{u[x] for x in closure for u in k['actions']}
   if new==closure:break
   closure=new
  for ordinal,(key,row) in enumerate(zip(keys,rows)):
   if which=='pilot' and (tag,ordinal) not in selected:continue
   assert ordinal==row['ordinal']; ok=legal(key); decoded=decode(key,ct) if ok else None
   if decoded is not None: assert encode(key,decoded)==ct
   value=score(decoded) if decoded is not None else -math.inf
   cat='hard' if decoded is None else 'zero' if not math.isfinite(value) else 'tie' if decoded==pt else 'different'
   expected='hard' if not row['full_decode'] else 'zero' if not row['source_positive'] else 'tie' if row['same_plaintext'] else 'different'
   delta=abs(value-row['score']) if math.isfinite(value) and isinstance(row['score'],(int,float)) else (0 if value==-math.inf and row['score']=='-inf' else math.inf)
   maxerr=max(maxerr,delta)
   cert=cat=='tie' and key['read']==k['read'] and all(key['actions'][a][x]==k['actions'][a][x] for a in range(k['a']) for x in closure)
   if not ok or cat!=expected or delta>1e-9:discrepancies.append([tag,ordinal,cat,expected,delta if math.isfinite(delta) else 'inf'])
   results.append({'case':tag,'ordinal':ordinal,'category':cat,'certificate':cert,'score':value if math.isfinite(value) else '-inf','gap':st-value if math.isfinite(value) else '+inf'})
  print(tag,which,'elapsed',round(time.monotonic()-start,2),flush=True)
  if which=='pilot' and discrepancies: break
 if which=='full':
  for pt in list(cache):
   if math.isfinite(cache[pt]):
    p=cases[0][1]['params']; x=likelihood(pt,p,False)
    if abs(x-cache[pt])>1e-9:discrepancies.append(['accumulation',abs(x-cache[pt])])
    rotated=[[ (a+1)%p['a'] for a in row] for row in pt]; x=likelihood(rotated,p)
    if abs(x-cache[pt])>1e-9:discrepancies.append(['rename',abs(x-cache[pt])])
 result={'stage':which,'seconds':time.monotonic()-start,'max_error':maxerr,'discrepancies':discrepancies,'distinct_texts':len(cache),'records':results}
 dump(R/(which.upper()+'.json'),result)
 if discrepancies:sys.exit(1)
if __name__=='__main__':run(sys.argv[1])
