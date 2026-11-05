from m85_1079_solver import *
def oracle(m,ct,N,A):
 T=table(m,N,A);D=[{y:a for a,y in enumerate(row)}for row in T];classes=set();legal=0
 for sig in itertools.permutations(range(N)):
  pos=[0]*N
  for x,y in enumerate(sig):pos[y]=x
  for q in range(N):
   pt=[];ok=True
   for r in ct:
    s=q;row=[]
    for y in r:
     a=D[s].get(pos[y]);
     if a is None:ok=False;break
     row.append(a);s=pos[y]
    if not ok:break
    pt.append(tuple(row))
   if ok:classes.add(tuple(pt));legal+=1
 return classes,legal

def main():
 clock('stage2_engine_controls');pushed(R/'FREEZE1079.json');rows=[];rounds=[];prices=[]
 for mi,m in enumerate(KEPT):
  for j,N in enumerate([7,8]):
   ss=1079000100+10*mi+j;rng=random.Random(ss);A=4;q=rng.randrange(N);sig=list(range(N));rng.shuffle(sig);pt=[[rng.randrange(A)for _ in range(n)]for n in [19,17]];ct=encode(m,q,pt,sig,N,A);obj,call=solve(m,ct,f'control_{m}_{N}',cap=60,n=N,A=A);expected,legal=oracle(m,ct,N,A);actual={tuple(map(tuple,w['text']))for w in obj['witnesses']};assert obj['status']=='COMPLETE'and actual==expected,(m,N,obj['status'],len(actual),len(expected))
   for w in obj['witnesses']:assert encode(m,w['key'],w['text'],naming(w,N),N,A)==ct
   rows.append(dict(model=m,N=N,A=A,seed=ss,all_namings=math.factorial(N),all_resets=N,bruteforce_legal_keys=legal,plaintext_classes=len(actual),equal_complete_class_sets=True,call=call))
  for i in range(4):
   ss=1079000200+10*mi+i;rng=random.Random(ss);q=rng.randrange(83);sig=list(range(83));rng.shuffle(sig);pt=[[rng.randrange(27)for _ in range(n)]for n in L];ct=encode(m,q,pt,sig);T=table(m);D=[{y:a for a,y in enumerate(row)}for row in T];pos={y:x for x,y in enumerate(sig)};dec=[]
   for r in ct:
    s=q;p=[]
    for y in r:a=D[s][pos[y]];p.append(a);s=pos[y]
    dec.append(p)
   assert dec==pt;faults=[encode(m,q,pt,sig,fault=f)!=ct for f in [1,2,3]];assert all(faults);art=G/'outputs'/f'roundtrip_{m}_{i}.json';write(art,dict(machine=m,key=q,naming=sig,text=pt,ciphertext=ct));rounds.append(dict(machine=m,seed=ss,characters=sum(L),all3_semantic_faults_miss=faults,artifact=pin(art)))
   if i==0:
    obj,call=solve(m,ct,f'price_{m}_free',cap=60);prices.append(call)
 write(R/'CONTROLS1079.json',dict(reduced=rows,full_roundtrips=rounds,semantic_faults='Supplied complete key tests: emit previous state; omit body reset; corrupt final label. No claim all alternate keys are impossible.',all_pass=True))
 write(R/'PRICES1079.json',dict(before_fresh_plants=True,prices=prices,engineering_input='Uniform source with full1027length, independently decoded full-key control. Prose may be harder; caps remain UNRESOLVED.'))
 from m85_1079_readability import model
 model();assert sha(G/'readability27.npy')=='2b01ef8ccd90d54b41737d4b5e94c131a96f4bbf3891c130585f759277546fd3'
 write(R/'IMPLEMENTATION1079.json',dict(before_fresh_plants=True,models=KEPT,files=[pin(ROOT/'scripts'/v)for v in ['m85_1079_graph.cpp','m85_1079_models.py','m85_1079_solver.py','m85_1079_readability.py']],binary=pin(G/'graph'),controls=pin(R/'CONTROLS1079.json'),selector=pin(G/'readability27.npy'),free_cap_seconds=300,affine_cap_seconds=300,storage_cap_classes=65536,budget_reason='60second engineering price establishes actual free-call cost before this maximum300second freeze; no production outcome changes a cap.',exactness='One variable per observed glyph, global injectivity plus every directed reset-prefix-trie edge. Pair arc support combines both edge directions; singleton all-different and exact Hall-feasibility matching. Every assignment visited unless capped. Each complete naming decodes all83q, dedup by full9body plaintext. Unobserved glyphs ascending-completed, whose permutations never affect observed ciphertext.',unresolved='Time/storage cap never rejection or absent-witness conclusion. True-class rankUNKNOWN for incomplete sets.'))
 clock('stage2_engine_qualified');checkpoint('qualify exact free naming solver and freeze300second production caps')
if __name__=='__main__':main()
