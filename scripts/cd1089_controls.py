"""Complete reduced physical naming oracles and supplied-key crib faults."""
from cd1089_solver import *

def literal_encode(m,pt,sigma,h):
 out=[]
 for row in pt:
  deck=sigma[:];cy=[]
  for a in row:
   cy.append(deck[m['bank'][a]]);old=deck[:]
   for j in range(m['n']):deck[j]=old[m['actions'][h[a]][j]]
  out.append(cy)
 return out

def direct_oracle(m,ct,crib):
 found=set();keys=0
 hmaps=list(itertools.product(range(len(m['actions'])),repeat=m['A']))if m['rule']=='unknown'else[classes(m)]
 for sigma in itertools.permutations(range(m['n'])):
  for h in hmaps:
   out=[];ok=True
   for bi,row in enumerate(ct):
    deck=list(sigma);pt=[]
    for t,g in enumerate(row):
     choices=[a for a,x in enumerate(m['bank'])if deck[x]==g]
     if len(choices)!=1:ok=False;break
     a=choices[0]
     if crib is not None and t<len(crib[bi]) and a!=crib[bi][t]:ok=False;break
     pt.append(a);deck=[deck[m['actions'][h[a]][j]]for j in range(m['n'])]
    if not ok:break
    out.append(tuple(pt))
   if ok:found.add(tuple(out));keys+=1
 return found,keys

def main():
 clock('stage1_controls_before');rows=[];full=[];faults=[]
 for idx,name in enumerate(['TOPDECK','PORT7','H27']):
  for n in [7,8]:
   m=recipe(name,n,3);seed=1089001000+idx*100+n;rng=random.Random(seed);sigma=list(range(n));rng.shuffle(sigma);h=classes(m,seed)
   pt=[[rng.randrange(3)for _ in range(4+b)]for b in range(3)];ct=literal_encode(m,pt,sigma,h)
   for use in [False,True]:
    crib=[r[:2]for r in pt]if use else None;expected,keys=direct_oracle(m,ct,crib)
    label=f'control_{name}_{n}_{int(use)}';o,c=solve(m,ct,label,cap=40,crib=crib,first=False)
    actual={tuple(map(tuple,w['text']))for w in o['witnesses']}
    assert o['status']=='COMPLETE'and actual==expected,(label,o['status'],len(expected),len(actual))
    p=G/f'controls/{label}.json';write(p,dict(recipe=m,seed=seed,ciphertext=ct,crib=crib,expected=[list(map(list,z))for z in sorted(expected)]))
    rows.append(dict(recipe=name,n=n,crib=use,namings=math.factorial(n),classes=len(expected),keys=keys,exact_class_sets=True,artifact=pin(p),call=c))
 for idx,name in enumerate(['TOPDECK','PORT7','PORT10','BANK1','BANK2','H27']):
  m=recipe(name);seed=1089002000+idx;rng=random.Random(seed);sigma=list(range(83));rng.shuffle(sigma);h=classes(m,seed);pt=[[rng.randrange(27)for _ in range(n)]for n in L];ct=literal_encode(m,pt,sigma,h)
  crib=[r[:n]for r,n in zip(pt,[24,24,24,5,9,5,20,20,20])]
  o,c=solve(m,ct,f'full_{name}',cap=30,supplied=sigma,given_classmap=h,crib=crib)
  assert o['status']=='SAT'and len(o['witnesses'])==1 and o['witnesses'][0]['text']==pt
  p=G/f'controls/full_{name}.json';write(p,dict(recipe=m,ciphertext=ct,plaintext=pt,naming=sigma,classmap=h,crib=crib))
  full.append(dict(recipe=name,correct=1027,artifact=pin(p),call=c))
  if idx<4:
   bad=copy.deepcopy(crib);bad[0][0]=(bad[0][0]+1)%27
   o,c=solve(m,ct,f'wrong_forced_{name}',cap=30,supplied=sigma,given_classmap=h,crib=bad)
   assert o['status']=='COMPLETE'and not o['witnesses']
   faults.append(dict(recipe=name,fault='wrong crib letter at forced first site',empty=True,call=c))
 write(R/'CONTROLS1089.json',dict(status='PASS',reduced=rows,full=full,sensitive_faults=faults,scope='Complete physical7!/8! naming sets, including all2^3 H27 maps, with and without opening crib. Six supplied-full-key exact controls and four wrong-forced-letter EMPTY faults.'))
 clock('stage1_controls_complete',reduced=len(rows),full=len(full),faults=len(faults))
if __name__=='__main__':main()
