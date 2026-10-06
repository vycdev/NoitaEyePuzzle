import itertools,json,math,random,hashlib
from pathlib import Path
R=Path(__file__).resolve().parents[1]; O=R/'results'/'recency_small_pool_design_v1'/'attempt_06'; O.mkdir(parents=True,exist_ok=True)
refs=[R/'notes'/'HOMOPHONES.md',R/'results'/'recency_pool_root_review_v1'/'result.json']
h=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
source_hashes=[{'path':str(p.resolve()),'sha256':h(p)} for p in [Path(__file__),*refs]]
( O/'STARTED.json').write_text(json.dumps({'status':'STARTED','scope':'synthetic controls only; no actual data opened','fixed_menu':{'n':83,'pool_sizes':[1,2,3],'seed':620261006},'source_hashes':source_hashes},indent=2)+'\n')
def gaps(bodies,n):
 g=[[] for _ in range(n)]
 for w in bodies:
  last={}
  for i,a in enumerate(w):
   if a in last:g[a].append(sum(1<<x for x in set(w[last[a]+1:i])))
   last[a]=i
 return g
def ok(S,g):
 return all(not(S>>a&1) or all(x&S for x in g[a]) for a in range(len(g)))
def literal(w,S):
 p=[a for a in w if S>>a&1]
 return all(p[i]!=p[i+1] for i in range(len(p)-1))
checks=0
for n in range(1,8):
 for w in itertools.product(range(3),repeat=n):
  g=gaps([w],3)
  for S in range(1,8):
   if ok(S,g)!=literal(w,S):raise Exception('oracle mismatch')
   checks+=1
rng=random.Random(620261006); labels=list(range(83));rng.shuffle(labels)
plant=[labels[i:i+2] for i in range(0,80,2)]+[[x] for x in labels[80:]]
bodies=[]
for _ in range(6):
 cls=[rng.randrange(40) for _ in range(240)];cls[:3]=[40,41,42]
 phase=[rng.randrange(len(p)) for p in plant];w=[]
 for c in cls:
  p=plant[c];w.append(p[phase[c]%len(p)]);phase[c]+=1
 bodies.append(w)
g=gaps(bodies,83);L=[4]*83;tested=0
for k in (1,2,3):
 for c in itertools.combinations(range(83),k):
  S=sum(1<<a for a in c);tested+=1
  if ok(S,g):
   for a in c:L[a]=min(L[a],k)
for p in plant:
 S=sum(1<<a for a in p)
 if not ok(S,g) or not all(literal(w,S) for w in bodies):raise Exception(('plant control failed',p))
K=math.floor(sum(1/x for x in L))
receipt={'status':'PASS_EXACT_SYNTHETIC_CONTROLS','source_hashes':source_hashes,'actual_data_used':False,'tiny_oracle':{'words':'all lengths 1..7 over 3 labels','nonempty_subsets':7,'comparisons':checks,'result':'all exact matches'},'physical_plant':{'alphabet':83,'bodies':6,'length_each':240,'partition_sizes':{'pairs':40,'singletons':3},'r':1,'candidate_pools_enumerated':tested,'all planted pools passed literal and mask tests':True},'L_histogram':{str(x):L.count(x) for x in sorted(set(L))},'per_label_L':L,'K_upper_bound':K,'proof':'For a true pool P of size m, each a in P has L[a] <= m, so sum over a in P of 1/L[a] >= m/m=1. Summing over pools gives K <= sum_a 1/L[a], hence integer K <= floor(sum).','bound_conclusion':'Cannot exclude at-most-alphabet pool models: one pool is legal for every r=1 stream without adjacent equal labels. The upper bound could constrain a plaintext hypothesis that independently demands more than K pools, reducing candidate class assignments, but cannot alone reject the encoder or decode plaintext.'}
(O/'CONTROL_RECEIPT.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps({'out':str(O.resolve()),'receipt':receipt},indent=2))
