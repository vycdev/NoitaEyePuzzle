from theory882 import *
def tiny_encode(k,word,guard):
 D=list(range(len(k['S'])));ct=[];selected=[];active=[]
 for t,a in enumerate(word):
  sh=sum(x+1 for x in word[max(0,t-k['window']):t]);site=k['read'][(a+sh)%len(k['read'])];last=ct[-1]if ct else-1
  act=last in [D[p]for p in k['read']];hit=D[site]==last
  if guard and hit:site=next(p for p in range(len(D))if p not in k['read']);selected.append(t)
  if act:active.append(t)
  ct.append(D[site]);old=word[t-k['d']]if t>=k['d']else None;U=k['S']if old is None else k['actions'][old];D=[D[p]for p in U]
 return ct,selected,active
def run():
 checkpoint('guard_recheck_before');rng=random.Random(882033000);examples=[];checks=[]
 for i in range(32):
  N=5;A=2;rd=[0,2];S=[1,2,3,4,0];actions=[]
  for a in range(A):
   while True:
    u=list(range(N));rng.shuffle(u)
    if not any(u[p]==rd[a]for p in rd):break
   actions.append(u)
  k=dict(S=S,read=rd,actions=actions,d=0,window=3)
  raw=sum(brute(k,t,1,0)[2]for t in range(5));sel=sum(brute(k,t,1,1)[1]for t in range(5));checks.append(dict(raw_G1=raw,selected_guards=sel,difference=sel-raw))
  if len(examples)<3 and abs(raw-sel)>1e-12:
   for word in itertools.product(range(A),repeat=6):
    a,_,_=tiny_encode(k,word,False);b,s,act=tiny_encode(k,word,True);rr=sum(x==y for x,y in zip(a,a[1:]))
    if len(s)!=rr:examples.append(dict(key=k,word=word,unguarded=a,guarded=b,unguarded_G1=rr,selected_ticks=s,active_ticks=act,expected_raw_G1=raw,expected_selected=sel));break
 assert examples,'no guard counterexample'
 rows=read(G/'full_theory.json');groups={};slacks=[];zvalues=[]
 for A in [27,30]:
  for d,w in SETTINGS:
   for route in ['W','K']:
    v=[r for r in rows if(r['A'],r['route'],r['d'],r['w'])==(A,route,d,w)];delta=np.array([np.array(r['observed_mean'])-np.array(r['expected'][1:])for r in v]);ses=np.sqrt(np.sum(np.array([r['observed_se']for r in v])**2,axis=0))/len(v);z=np.mean(delta,axis=0)/ses
    if route=='W':zvalues.extend(z.tolist())
    if w>d:
     vals=[3*r['expected'][0]+2*r['expected'][1]+r['expected'][2]-r['rhs']for r in v];slacks.extend(vals)
    groups[f'A{A}_{route}_G{d}{w}']=dict(physical_minus_raw_mean=np.mean(delta,axis=0).tolist(),paired_mc_se=ses.tolist(),z=z.tolist())
 assert min(slacks)>-1e-10;assert max(map(abs,zvalues))<6
 write(D/'GUARD_RECHECK.json',dict(passed=True,tiny_keys=32,tiny_G1_disagreements=sum(abs(q['difference'])>1e-12 for q in checks),tiny_examples=examples,raw_bank_bonferroni_minimum_finite_slack=min(slacks),full_W_max_MC_z=max(map(abs,zvalues)),full_groups=groups,meaning='Selected guards count nominal reads of the last emitted face, while active guards count last-face membership in the bank. Neither is the unredirected bank-chain G1 generally. Selected redirection starts the emitted face at spare, then the unchanged action pull transports that face. The guard changes the return kernel without changing the action tape. The Bonferroni identity remains valid for raw candidate-bank sets; replacing its G1 by redirects needs a new guard-aware derivation.'))
 checkpoint('guard_recheck_complete',examples=len(examples))
if __name__=='__main__':run()
