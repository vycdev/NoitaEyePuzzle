from ct1085_jump_solver import *
def oracle(m,ct,n,A,switch):
 found=set();legal=0
 # Independent literal inverse, enumerating ALL physical naming permutations.
 for sigma in itertools.permutations(range(n)):
  pos=[0]*n
  for x,y in enumerate(sigma):pos[y]=x
  base=[]
  for b,row in enumerate(ct):
   ip=[0]*n
   for x,y in enumerate(chart(m,b,n)):ip[y]=x
   base.append([pos[y]if t<switch else ip[pos[y]]for t,y in enumerate(row)])
  suffix=[];ok=True
  for row in base:
   a=[(y-x)%n-1 for x,y in zip(row,row[1:])]
   if any(x<0 or x>=A for x in a):ok=False;break
   suffix.append(a)
  if not ok:continue
  for q in range(n):
   first=[(row[0]-q)%n-1 for row in base]
   if all(0<=a<A for a in first):found.add(tuple(tuple([a]+r)for a,r in zip(first,suffix)));legal+=1
 return found,legal

def main():
 clock('stage3_controls_before');models=read(R/'PROPOSALS_JUMP1085.json')['kept'];assert models
 subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts/ct1085_graph.cpp'),'-o',str(G/'graph')],check=True)
 rows=[];full=[];prices=[]
 for mi,m in enumerate(models):
  for n in [7,8]:
   A=3;sd=1085050000+10*mi+n;rng=random.Random(sd);q=rng.randrange(n);sig=list(range(n));rng.shuffle(sig)
   for attempt in range(1000):
    pt=[[rng.randrange(A)for _ in range(19+b)]for b in range(3)];ct=encode(m,q,pt,sig,n,A,switch=7)
    if not any(a==b for row in ct for a,b in zip(row,row[1:])):break
   else:raise RuntimeError('Reduced no-double control cap')
   obj,call=solve(m,ct,f'control_{m}_{n}',n,A,60,7);expected,legal=oracle(m,ct,n,A,7);actual={tuple(map(tuple,w['text']))for w in obj['witnesses']};assert obj['status']=='COMPLETE'and actual==expected,(m,n,len(actual),len(expected));assert all(encode(m,w['key'],w['text'],w['naming'],n,A,switch=7)==ct for w in obj['witnesses']);p=G/f'outputs/oracle_{m}_{n}.json';write(p,dict(model=m,n=n,A=A,switch=7,plaintext=pt,ciphertext=ct,classes=[list(map(list,z))for z in sorted(expected)]));rows.append(dict(model=m,n=n,seed=sd,all_namings=math.factorial(n),all_resets=n,classes=len(actual),keys=legal,exact_class_sets=True,artifact=pin(p),call=call))
  sd=1085051000+mi;rng=random.Random(sd);q=rng.randrange(83);sig=list(range(83));rng.shuffle(sig);pt=[[rng.randrange(27)for _ in range(n)]for n in L];ct=encode(m,q,pt,sig);assert decode_key(m,q,ct,sig)==pt;faults=[encode(m,q,pt,sig,fault=f)!=ct for f in [1,2,3]];assert all(faults);p=G/f'outputs/full_{m}.json';write(p,dict(model=m,q=q,naming=sig,text=pt,ciphertext=ct));full.append(dict(model=m,seed=sd,faults=faults,artifact=pin(p)));obj,call=solve(m,ct,f'price_{m}',cap=60);prices.append(call)
 write(R/'CONTROLS_JUMP1085.json',dict(status='PASS',reduced=rows,full=full,sensitive_faults=3*len(full),prices=prices,scope='Faults test supplied physical key, not exclusion of every alternate key. Reduced controls compare entire plaintext class sets. Pricing is engineering only; no recovery credit.'))
 write(R/'IMPLEMENTATION_JUMP1085.json',dict(source=pin(ROOT/'scripts/ct1085_graph.cpp'),binary=pin(G/'graph'),wrapper=pin(ROOT/'scripts/ct1085_jump_solver.py'),controls=pin(R/'CONTROLS_JUMP1085.json'),extension='Every observed adjacent edge supplies its known previous/current body-chart inverse predicate; supports intersect across all occurrences and both directions. Same1079arc consistency, singleton alldifferent, Hall matching, DFS and all83resets. No degree filters from a single homogeneous graph are reused.',exactness='Every observed label is one global bijection variable. Unobserved naming completions are quotiented and filled ascending. Every complete embedding is inverted literally; fulltext classes deduplicated. Caps returnUNRESOLVED, never emptiness.',cap_seconds=120,class_limit=65536,selector='PinnedEnglishorder5 among COMPLETE classes only; A27v3reportonly; Finnishorder4pinned but not used forEnglish cohort.'))
 clock('stage3_controls_complete',models=models);checkpoint('qualify public register embedding with exhaustive reduced controls and sensitive faults')
if __name__=='__main__':main()
