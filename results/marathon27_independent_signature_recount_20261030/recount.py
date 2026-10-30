import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'): os.environ[k]='1'
import json, hashlib, itertools, math, random, statistics, sys, time
from pathlib import Path
from collections import Counter
D=Path(__file__).resolve().parent
SRC=Path('/Users/vycdev/code/NoitaEyePuzzle-lane3/results/marathon27_opening_tree_20261030')
TARGET=[24,24,2,2,2,2,2,2,24,2,2,2,2,2,2,2,2,2,2,2,2,5,5,5,5,5,5,9,9,9,5,5,5,20,20,20]
CLADES={frozenset(x) for x in [(0,1,2),(3,4,5,6,7,8),(4,6,7,8),(6,7,8)]}
MASK='='*24+'!'*4+'='*4+'!'*4+'='*13
ARMS=['B0','RI3','STB','CGE']; FIELDS=('passages','extras','max_offsets','closures','noncommuting','triangle_agreements'); THRESH=(18,13,4,69,119,25)
def dump(p,v): Path(p).write_text(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def lcp(a,b):
 for n,(x,y) in enumerate(zip(a,b)):
  if x!=y:return n
 return min(len(a),len(b))
def tree(S):
 depths=[lcp(S[i],S[j]) for i,j in itertools.combinations(range(len(S)),2)]
 # Prefix equivalence classes at each observed pairwise split; only real forks.
 nodes=[]
 for d in sorted(set(depths)):
  groups={}
  for i,s in enumerate(S):
   if len(s)>=d:groups.setdefault(tuple(s[:d]),[]).append(i)
  for members in groups.values():
   if len(members)<2:continue
   children={}
   for i in members:children.setdefault(S[i][d] if d<len(S[i]) else None,[]).append(i)
   if len(children)>1:nodes.append({'members':members,'depth':d,'arity':len(children)})
 clades={frozenset(n['members']) for n in nodes if 1<len(n['members'])<len(S)}
 out={'depths':depths,'nodes':sorted(nodes,key=lambda x:(x['depth'],x['members'])),'clades':sorted([sorted(c) for c in clades],key=lambda x:(len(x),x)), 'binary_fraction':sum(n['arity']==2 for n in nodes)/len(nodes) if nodes else 0,'root_depth':min(depths) if depths else None,'internal_nodes':len(nodes),'largest_fanout':max((n['arity'] for n in nodes),default=0)}
 if len(S)==9:out['tree_distance']=len(clades^CLADES)+sum(abs(a-b) for a,b in zip(depths,TARGET))/1152
 return out
def detector(S,minlen=24,strength=3):
 cuts=[max([lcp(s,t) for t in S[:i]] or [0]) for i,s in enumerate(S)]; out=[]
 for i in range(len(S)):
  x=S[i]
  for j in range(i+1,len(S)):
   y=S[j]
   for off in range(1-len(x),len(y)):
    lo=max(cuts[i],cuts[j]-off,0,-off); hi=min(len(x),len(y)-off)
    if hi-lo<minlen:continue
    # Enumerate every right-maximal window; a new right edge identifies left-maximality.
    e=lo;last=-1; f={};r={}; counts={};equal=0
    for s in range(lo,hi):
     while e<hi:
      a=x[e];b=y[e+off]
      if (a in f and f[a]!=b) or (b in r and r[b]!=a):break
      if a not in f:f[a]=b;r[b]=a;counts[a]=0
      counts[a]+=1;equal+=a==b;e+=1
     L=e-s
     if e>last and L>=minlen and L-len(f)>=strength and 4*equal<=L:
      arrows=sorted([a,b] for a,b in f.items())
      assert len({a for a,b in arrows})==len({b for a,b in arrows})
      assert all(f[x[t]]==y[t+off] and r[y[t+off]]==x[t] for t in range(s,e))
      out.append(dict(i=i,j=j,start=s,end=e,other_start=s+off,other_end=e+off,offset=off,length=L,strength=L-len(f),distinct=len(f),literal_equalities=equal,arrows=arrows))
     last=e
     a=x[s];b=y[s+off];counts[a]-=1;equal-=a==b
     if not counts[a]:del counts[a];del f[a];del r[b]
 return out
def brute(S,minlen=2,strength=0):
 cuts=[max([lcp(s,t) for t in S[:i]] or [0]) for i,s in enumerate(S)];o=[]
 for i,j in itertools.combinations(range(len(S)),2):
  x,y=S[i],S[j]
  for off in range(1-len(x),len(y)):
   lo=max(cuts[i],cuts[j]-off,0,-off);hi=min(len(x),len(y)-off)
   def ok(a,b):
    z=list(zip(x[a:b],y[a+off:b+off]));return len(set(z))==len(set(a for a,b in z))==len(set(b for a,b in z))
   for s in range(lo,hi):
    for e in range(s+1,hi+1):
     if not ok(s,e) or (s>lo and ok(s-1,e)) or (e<hi and ok(s,e+1)):continue
     pairs=sorted(set(zip(x[s:e],y[s+off:e+off])));n=e-s;eq=sum(a==b for a,b in zip(x[s:e],y[s+off:e+off]))
     if n>=minlen and n-len(pairs)>=strength and 4*eq<=n:o.append(dict(i=i,j=j,start=s,end=e,other_start=s+off,other_end=e+off,offset=off,length=n,strength=n-len(pairs),distinct=len(pairs),literal_equalities=eq,arrows=[list(x) for x in pairs]))
 return o
def score(q):
 S=q['S'];H=detector(S);tr=tree(S);hits=[0]*32
 for a,b in itertools.combinations(S,2):
  d=lcp(a,b)
  if 0<d<min(len(a),len(b)):
   for k in range(1,min(33,len(a)-d,len(b)-d)):hits[k-1]+=a[d+k]==b[d+k]
 mask=''.join('=' if a==b else '!' for a,b in zip(S[0][:49],S[1][:49]));s2=sum(hits)
 return {'trial':q['trial'],'id':q['id'],'control':q['control'],'language':q['language'],'tree':tr,'H':H,'aligned_iso_length':sum(h['length'] for h in H if h['offset']==0 and h['start']>=lcp(S[h['i']],S[h['j']])), 'S2':s2,'E8':sum(hits[:8])/s2 if s2 else None,'mask49':mask,'mask_agreement':sum(a==b for a,b in zip(mask,MASK)),'mask_exact':mask==MASK}
def validate(qs,n=32):
 assert len(qs)==8*n
 cells={(q['trial'],q['id']):q for q in qs};assert len(cells)==len(qs)
 trials=sorted({q['trial'] for q in qs});assert len(trials)==n
 for t in trials:
  batch=[cells[t,a+s] for a in ARMS for s in ('','_NULL')]
  assert len({q['language'] for q in batch})==1
  assert all(q['control']==q['id'].endswith('_NULL') for q in batch)
 assert Counter(cells[t,'B0']['language'] for t in trials)=={'en':n//2,'fi':n//2}
 return cells,trials
def compare(cells,trials,arm,field,seed=479000001):
 def val(q):return q['tree'][field] if field in ('tree_distance','binary_fraction') else q[field]
 x=[val(cells[t,arm])-val(cells[t,'B0']) for t in trials]; y=[val(cells[t,arm])-val(cells[t,arm+'_NULL']) for t in trials];z=[val(cells[t,arm+'_NULL'])-val(cells[t,'B0']) for t in trials]
 rng=random.Random(seed); strata=[[i for i,t in enumerate(trials) if cells[t,'B0']['language']==lang] for lang in ('en','fi')]
 def stats(v):
  wins=sum(a>0 for a in v);loss=sum(a<0 for a in v);ties=len(v)-wins-loss;n=wins+loss
  p=sum(math.comb(n,k) for k in range(wins,n+1))/2**n if n else 1
  draws=[]
  for _ in range(2000):draws.append(sum(v[rng.choice(g)] for g in strata for i in g)/len(v))
  draws.sort();return {'mean':sum(v)/len(v),'wins':wins,'losses':loss,'ties':ties,'p':p,'ci':[draws[49],draws[1950]]}
 a,b,c=stats(x),stats(y),stats(z);ratio=abs(b['mean'])/abs(a['mean']) if a['mean'] else None
 return {'vs_B0':a,'vs_null':b,'null_vs_B0':c,'specificity_ratio':ratio,'null_reaches':c['p']<=.05/3 and c['mean']>0 and ratio is not None and ratio<=.1}
def verdict(c,floor_loss=False,control=True,target=None):
 if not control:return 'FAILED_CONTROL'
 if c['null_reaches']:return 'NULL_REACHES'
 if floor_loss:return 'FLOOR_LOSS'
 if c['vs_B0']['p']>.05/3 or c['vs_B0']['mean']<=0:return 'INDISTINGUISHABLE'
 if target is None:return 'UNAVAILABLE'
 return 'EYE_CONSISTENT_BOTH'
def project():
 manifest=json.loads((SRC/'GENERATED_MANIFEST.json').read_text());pins={Path(x['path']).name:x for x in manifest['files'] if '/generated/main/' in x['path']}
 for name in ('jobs.json','packets.jsonl'):
  path=SRC/'generated/main'/name;p=pins[name];assert path.stat().st_size==p['bytes'] and sha(path)==p['sha256']
 jobs=json.loads((SRC/'generated/main/jobs.json').read_text());out=[]
 for line in (SRC/'generated/main/packets.jsonl').open():
  q=json.loads(line);out.append({k:q[k] for k in ('trial','id','control','language','S','H')})
 assert len(jobs)==128 and {(q['trial'],q['id']) for q in jobs}=={(q['trial'],q['id']) for q in out if not q['control']}
 validate(out);return out
def controls():
 examples=[[[0,1,0,2,0,1,3],[4,5,4,6,4,5,7]],[[0,1,2,0,1,3],[4,5,6,4,5,7]],[[0,0,1,0,1,2],[3,3,4,3,4,5]]]
 for S in examples:
  assert detector(S,2,0)==brute(S,2,0)
  assert detector(S[::-1],2,0)==brute(S[::-1],2,0)
 assert tree([[1,2],[3,4]])['root_depth']==0
 assert tree([[1],[1]])['internal_nodes']==0
 assert tree([[1],[1,2]])['root_depth']==1
 assert score({'trial':0,'id':'x','control':False,'language':'en','S':[[i]*49 for i in range(9)]})['E8'] is None
 assert len(MASK)==49
 # actual serialized arithmetic carrier: paired shifts and null specificity.
 qs=[]
 for t in range(32):
  for a in ARMS:
   for suffix in ('','_NULL'):
    v=0 if a=='B0' else (2 if not suffix else 2)
    qs.append({'trial':t,'id':a+suffix,'control':bool(suffix),'language':'en' if t%2==0 else 'fi','tree':{'tree_distance':v,'binary_fraction':v},'aligned_iso_length':v})
 qs=json.loads(json.dumps(qs));cells,trials=validate(qs);c=compare(cells,trials,'RI3','tree_distance');assert verdict(c)=='NULL_REACHES'
 for t in trials:cells[t,'RI3_NULL']['tree']['tree_distance']=0
 c=compare(cells,trials,'RI3','tree_distance');assert not c['null_reaches'] and verdict(c,target=None)=='UNAVAILABLE'
 assert compare(cells,trials,'RI3','tree_distance')['vs_B0']['mean']==2
 for bad in (qs[:-1],qs+[qs[0]]):
  try:validate(bad);raise AssertionError('missing fault')
  except (AssertionError,KeyError):pass
 return {'pass':True,'brute_examples':len(examples),'serialized_null_reaches':True,'nonspecificity_failure':True,'missing_target_unavailable':True,'coverage_note':'Limited arithmetic and detector fixtures; no claim of physical cipher power.'}
def main():
 cmd=sys.argv[1];g=D/'generated';g.mkdir(exist_ok=True)
 if cmd=='controls':dump(D/'CONTROLS.json',controls());return
 if cmd=='project':
  out=project();dump(g/'projection.json',out);return
 if cmd in ('pilot','main'):
  qs=json.loads((g/'projection.json').read_text());cells,trials=validate(qs);sel=trials[:2] if cmd=='pilot' else trials
  start=time.monotonic(); rows=[score(cells[t,a+s]) for t in sel for a in ARMS for s in ('','_NULL')];dump(g/(cmd+'_measurements.json'),rows)
  errors=[]
  for row in rows:
   original=cells[row['trial'],row['id']]
   if row['H']!=original['H']:errors.append([row['trial'],row['id'],'H'])
  dump(D/(cmd.upper()+'_SEAL.json'),{'measurements_sha256':sha(g/(cmd+'_measurements.json')),'rows':len(rows),'elapsed_seconds':time.monotonic()-start,'saved_H_disagreements':errors})
  assert not errors
 if cmd=='compare':
  rows=json.loads((g/'main_measurements.json').read_text());cells,trials=validate(rows)
  result={a:compare(cells,trials,a,f,479000000+i) for i,(a,f) in enumerate([('RI3','tree_distance'),('STB','binary_fraction'),('CGE','aligned_iso_length')])}
  for a in result:result[a]['verdict']=verdict(result[a])
  dump(D/'COMPARISONS.json',result)
if __name__=='__main__':main()
