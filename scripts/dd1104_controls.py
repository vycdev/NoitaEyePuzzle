"""Frozen physical permutation and independently proved fault controls."""
from dd1104_domain import *

def physical(m,ct,sigma,h,crib=None,trace=False):
 out=[]
 for bi,row in enumerate(ct):
  cards=list(sigma);p=[]
  for t,g in enumerate(row):
   found=[a for a,s in enumerate(m['bank'])if cards[s]==g]
   if len(found)!=1:return None
   a=found[0]
   if crib is not None and t<len(crib[bi])and a!=crib[bi][t]:return None
   p.append(a);old=cards;cards=[old[s]for s in m['actions'][h[a]]]
  out.append(p)
 return out

def reduced_model(name,n):
 m=recipe(name);m['n']=n;m['A']=3;m['k']%=n
 C=[(x+1)%n for x in range(n)];tau=list(range(n));tau[1],tau[m['k']]=tau[m['k']],tau[1]
 m['bank']=[(3*a+m['b'])%n for a in range(3)];m['actions']=[C,[tau[x]for x in C]]
 return m

def enumerate_packet(m,ct,crib=None):
 h=classes(m);w=[]
 for key in itertools.permutations(range(m['n'])):
  pt=physical(m,ct,key,h,crib)
  if pt is not None:w.append(dict(text=pt,naming=list(key),classmap=h))
 return w

def main():
 clock('stage1_controls_before');assert (R/'DOMAIN_SOUNDNESS1104.md').exists();rows=[];full=[];faults=[]
 for n in [7,8]:
  for name in ['TOPDECK','PORT10','BANK2']:
   for case in range(2):
    seed=1104100000+100*n+10*['TOPDECK','PORT10','BANK2'].index(name)+case;rng=random.Random(seed);m=reduced_model(name,n);sigma=list(range(n));rng.shuffle(sigma);h=classes(m)
    pt=[[0,1]+[rng.randrange(3)for _ in range(15+b)]for b in range(3)];ct=encode(m,pt,sigma,h);w=enumerate_packet(m,ct);assert w
    d=Domain(m,ct).run();s=d.summary();assert (d.fail is not None)==(len(w)==0)
    for z in w:assert d.witness_check(z['text'],z['naming'],z['classmap'])
    path=G/f'controls/reduced_{n}_{name}_{case}.json';write(path,dict(seed=seed,recipe=m,ciphertext=ct,plant=dict(text=pt,naming=sigma,classmap=h),witnesses=w,domain=s))
    rows.append(dict(n=n,recipe=name,case=case,permutations=math.factorial(n),legal_namings=len(w),classes=len({canon(z['text'])for z in w}),all_witnesses_survive=True,EMPTY_agrees=True,artifact=pin(path)))
 # Three explicit Hall faults also receive complete7!/8!physical enumerations.
 for name,n in [('TOPDECK',7),('PORT10',8),('BANK2',7)]:
  m=reduced_model(name,n);ct=[[0],[1]];crib=[[0],[0]];w=enumerate_packet(m,ct,crib);assert not w
  d=Domain(m,ct,crib=crib).run();mutant=Domain(m,ct,crib=crib,use_matching=False).run();assert d.fail and mutant.fail is None
  rows.append(dict(n=n,recipe=name,fault='shared_forced_site_two_glyphs',permutations=math.factorial(n),legal_namings=0,EMPTY_agrees=True,domain=d.summary(),matching_off_status=mutant.summary()['status']))
 for i,name in enumerate(['PORT10','TOPDECK','BANK2','H27']):
  m=recipe(name);seed=1104110000+i;rng=random.Random(seed);sigma=list(range(83));rng.shuffle(sigma);h=classes(m,seed)
  pt=[[rng.randrange(27)for _ in range(n)]for n in L];pt=[pt[0][:2]+r[2:]for r in pt];ct=encode(m,pt,sigma,h);assert physical(m,ct,sigma,h)==pt
  statuses=[]
  for supplied in [None,sigma]:
   d=Domain(m,ct,supplied=supplied,given_classmap=h if supplied is not None else None).run();assert d.witness_check(pt,sigma,h);statuses.append(d.summary())
  path=G/f'controls/full_{name}.json';write(path,dict(seed=seed,recipe=m,ciphertext=ct,plaintext=pt,naming=sigma,classmap=h,domains=statuses));full.append(dict(recipe=name,characters=sum(map(len,pt)),all_true_states_survive=True,artifact=pin(path)))
 # Every premise is saved before the production domain call.
 m=recipe('PORT10');sigma=list(range(83));pt=[[0,3,7,4],[0,3,6,4]];ct=encode(m,pt,sigma);h=classes(m)
 for name in ['one_cell_F','wrong_parity_pair','wrong_bank_site','mismatched_shared_position']:
  mm=copy.deepcopy(m);cc=copy.deepcopy(ct);crib=None;key=None;hm=None;premise={}
  if name=='one_cell_F':
   cc[0][1]=cc[0][0];B=set(m['bank']);nextsites={U[s]for U in m['actions']for s in m['bank']};assert not B&nextsites
   premise=dict(reason='Equal glyph in first two cells needs one naming preimage in disjoint occupied sets.',first_sites=sorted(B),second_sites=sorted(nextsites),independent_EMPTY=True)
  elif name=='wrong_parity_pair':
   crib=[[0,3],[0,3]];key=sigma;hm=h[:];hm[0]=1;assert physical(mm,cc,key,hm,crib)is None
   premise=dict(reason='Supplied naming and forced0then3; wrong first action maps bank9 to1instead of10.',independent_EMPTY=True)
  elif name=='wrong_bank_site':
   crib=[[0],[0]];key=sigma;mm['bank'][0],mm['bank'][1]=mm['bank'][1],mm['bank'][0];assert physical(mm,cc,key,h,crib)is None
   premise=dict(reason='Forced letter0now reads naming[3], whereas first observed glyph is naming[0].',independent_EMPTY=True)
  else:
   cc=[[0],[1]];crib=[[0],[0]]
   premise=dict(reason='Two reset bodies force the same bank site to carry distinct glyphs0and1; bijective naming impossible.',independent_EMPTY=True,Hall_glyphs=[0,1],Hall_neighbors=[0])
  p=G/f'controls/premise_{name}.json';write(p,dict(before_solver=True,fault=name,recipe=mm,ciphertext=cc,crib=crib,supplied=key,given_classmap=hm,**premise))
  d=Domain(mm,cc,crib=crib,supplied=key,given_classmap=hm).run();assert d.fail
  mut=Domain(mm,cc,crib=crib,supplied=key,given_classmap=hm,use_matching=False).run()
  if name=='mismatched_shared_position':assert mut.fail is None
  faults.append(dict(fault=name,premise=pin(p),domain=d.summary(),matching_off_status=mut.summary()['status']))
 write(R/'DOMAIN_CONTROLS1104.json',dict(status='PASS',reduced=rows,full=full,faults=faults,matching_mutant_admits_fault=True,total_physical_namings=sum(z['permutations']for z in rows)))
 # Independent matching edge oracle on small arbitrary bipartite graphs.
 rng=random.Random(1104120000);checks=0
 for n in [3,4,5,6]:
  for k in range(32):
   dom=[rng.randrange(1,1<<n)for _ in range(n)];legal=[p for p in itertools.permutations(range(n))if all(dom[g]>>p[g]&1 for g in range(n))];out,cert=matching(dom,n)
   assert (out is None)==(not legal)
   if legal:assert out==[sum(1<<s for s in {p[g]for p in legal})for g in range(n)]
   checks+=1
 write(R/'MATCHING_CONTROLS1104.json',dict(status='PASS',graphs=checks,exact_edge_support_vs_complete_permutations=True))
 clock('stage1_controls_complete',reduced=len(rows),full=len(full),faults=len(faults))
if __name__=='__main__':
 try:main()
 except Exception as e:
  write(R/'DOMAIN_CONTROL_FAIL1104.json',dict(status='DOMAIN_CONTROL_FAIL',error=repr(e)));raise
