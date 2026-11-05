from m86_1084_engine import *
def oracle(m,ct,N,A):
 T=table(m,N,A);D=[{y:a for a,y in enumerate(row)}for row in T];classes=set();legal=0
 for pos in itertools.permutations(range(N)):
  for q in range(N):
   pt=[];ok=True
   for r in ct:
    s=q;row=[]
    for y in r:
     a=D[s].get(pos[y])
     if a is None:ok=False;break
     row.append(a);s=pos[y]
    if not ok:break
    pt.append(tuple(row))
   if ok:classes.add(tuple(pt));legal+=1
 return classes,legal
def main():
 clock('stage2_build_before');pushed(R/'PROPOSALS1084.json');pushed(R/'INVARIANT_SCREEN1084.json');subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts/m86_1084_graph.cpp'),'-o',str(G/'graph')],check=True)
 subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/'scripts/rt1065_native.cpp'),'-o',str(G/'independent.dylib')],check=True)
 rows=[];rounds=[];prices=[]
 for mi,m in enumerate(MODELS):
  for N in [7,8]:
   seed=1084000100+10*mi+N;rng=random.Random(seed);q=rng.randrange(N);sig=list(range(N));rng.shuffle(sig);pt=[[rng.randrange(4)for _ in range(k)]for k in [19,17]];ct=encode(m,q,pt,sig,N,4);obj,call=solve(m,ct,f'control_{m}_{N}',N,4,60);expected,legal=oracle(m,ct,N,4);actual={tuple(map(tuple,w['text']))for w in obj['witnesses']};assert obj['status']=='COMPLETE'and actual==expected,(m,N,len(actual),len(expected));assert all(encode(m,w['key'],w['text'],w['naming'],N,4)==ct for w in obj['witnesses']);rows.append(dict(model=m,N=N,A=4,seed=seed,namings=math.factorial(N),resets=N,keys=legal,classes=len(actual),exact_class_sets=True,call=call))
  for i in range(2):
   seed=1084000200+10*mi+i;rng=random.Random(seed);q=rng.randrange(83);sig=list(range(83));rng.shuffle(sig);pt=[[rng.randrange(27)for _ in range(k)]for k in L];ct=encode(m,q,pt,sig);D=[{y:a for a,y in enumerate(row)}for row in table(m)];pos={y:x for x,y in enumerate(sig)};back=[]
   for row in ct:
    s=q;out=[]
    for y in row:out.append(D[s][pos[y]]);s=pos[y]
    back.append(out)
   assert back==pt;faults=[encode(m,q,pt,sig,fault=f)!=ct for f in [1,2,3]];assert all(faults);ap=G/f'outputs/full_{m}_{i}.json';write(ap,dict(model=m,key=q,naming=sig,text=pt,ciphertext=ct));rounds.append(dict(model=m,seed=seed,faults=faults,artifact=pin(ap)))
   if i==0:obj,call=solve(m,ct,f'price_{m}',cap=60);prices.append(call)
 # One explicitly authorized replay of a previously EMPTY1079Eye result.
 rp=ROOT/'results/marathon85_1079_20261105/CYL7_free_EYE1079.json';prior=read(rp);assert prior['verdict']=='EYE_EMPTY';saved=prior['call']['input'];candidates=[ROOT/saved['path'],ROOT.with_name('NoitaEyePuzzle-lane2')/saved['path']];src=next(p for p in candidates if p.exists());assert sha(src)==saved['sha256'];it=iter(map(int,src.read_text().split()));ct=[[next(it)for _ in range(next(it))]for _ in range(next(it))];T=[[(s+(a+1)*pow(1+(s//7)%27,-1,83))%83 for a in range(27)]for s in range(83)];obj,call=solve('CYL7',ct,'historical_CYL7_empty_replay',T=T);assert obj['status']=='COMPLETE'and not obj['witnesses'];historical=dict(status='PASS',historical_result=pin(rp),input=pin(src),call=call,new_coverage=False,scope='Explicitly requested exact prior Eye EMPTY replay; no new naming/model setting or recovery authorization consumed.')
 write(R/'HISTORICAL_REPLAY1084.json',historical);write(R/'CONTROLS1084.json',dict(status='PASS',reduced=rows,full=rounds,semantic_faults=24,semantic_scope='Complete supplied-key emit-before-update, missing body reset, final output corruption; no false claim all alternate keys excluded.',prices=prices))
 write(R/'IMPLEMENTATION1084.json',dict(before_any_plant=True,source=pin(ROOT/'scripts/m86_1084_graph.cpp'),binary=pin(G/'graph'),adapter=pin(ROOT/'scripts/m86_1084_engine.py'),controls=pin(R/'CONTROLS1084.json'),shared_path='Unchanged1079arc supports, singleton all-different, Hall feasibility, DFS, all83reset enumeration and plaintext dedup; only explicit table input replaces gear construction.',cap_seconds=120,maximum_allowed=600,storage_cap=65536,selector=pin(ROOT/read(OLD/'SELECTOR1076.json')['table']['path']),selector_order=5,selector_ties='Sequential binary64 log likelihood, plaintext, reset q, naming; no legality/language pruning.',exactness='All assignments enumerated unless time/storage capped; unused naming entries completed ascending. COMPLETE can be empty; cap always UNRESOLVED.',compiler=subprocess.check_output(['clang++','--version'],text=True).splitlines()[0],workers=1,threads=1))
 clock('stage2_controls_complete',oracles=len(rows),faults=24);checkpoint('qualify table adapter against brute force faults and historical empty replay')
if __name__=='__main__':main()
