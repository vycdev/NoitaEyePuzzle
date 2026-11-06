from m87_1091_census import *

def literal_encode(m,pt,sigma):
 # Independent scalar clock/chart evaluation. No production sites/encode call.
 n=m['n'];out=[]
 for b,row in enumerate(pt):
  fixedclock=m['switch']+(m['switch']//m['period'] if m['period'] else 0)
  locked={(a+fixedclock)%n for a in m['bank']};order=sorted(set(range(n))-locked,key=lambda x:((x*x+(b+1)*x)%n,x));p=list(range(n))
  if b:
   for j,x in enumerate(order):p[x]=order[(j+7*b+1)%len(order)]
  cy=[]
  for t,a in enumerate(row):
   x=(m['bank'][a]+t+(t//m['period'] if m['period'] else 0))%n
   cy.append(sigma[x if t<m['switch'] else p[x]])
  out.append(cy)
 return out

def brute(m,ct):
 n=m['n'];allclasses=set();keys=0
 # Enumerate every complete naming then invert all source letters literally.
 for sig in itertools.permutations(range(n)):
  pos={y:x for x,y in enumerate(sig)};pt=[];good=True
  for b,row in enumerate(ct):
   ph=[]
   for t,y in enumerate(row):
    matches=[]
    for a in range(m['A']):
     # Build the scalar rule at this precise clock without calling production.
     x=(m['bank'][a]+t)%n
     if t>=m['switch'] and b:
      fixed={(v+m['switch'])%n for v in m['bank']};route=sorted(set(range(n))-fixed,key=lambda x:((x*x+(b+1)*x)%n,x))
      if x in route:x=route[(route.index(x)+7*b+1)%len(route)]
     if x==pos[y]:matches.append(a)
    if len(matches)!=1:good=False;break
    ph.append(matches[0])
   if not good:break
   pt.append(ph)
  if good:keys+=1;allclasses.add(tuple(map(tuple,pt)))
 return allclasses,keys

def controls():
 clock('stage2_controls_before');kept=read(R/'PROPOSALS1091.json')['kept'];rows=[]
 for mi,name in enumerate(kept):
  m=recipe(name);reduced=[];full=[];faults=[]
  for n in [7,8]:
   sm=recipe(name,n,3);seed=1091020000+100*mi+n;rng=random.Random(seed);sig=list(range(n));rng.shuffle(sig);pt=[[rng.randrange(3) for _ in range(13+b)] for b in range(3)];ct=literal_encode(sm,pt,sig)
   assert encode(sm,pt,sig)==ct
   obj,call=solve(sm,ct,f'control_{name}_N{n}',cap=30);expected,keys=brute(sm,ct);actual={tuple(map(tuple,w['text'])) for w in obj['witnesses']}
   assert obj['status']=='COMPLETE' and actual==expected,(name,n,len(actual),len(expected))
   for w in obj['witnesses']:assert literal_encode(sm,w['text'],w['naming'])==ct
   artifact=G/f'controls/oracle_{name}_{n}.json';write(artifact,dict(recipe=sm,seed=seed,ciphertext=ct,truth=pt,naming=sig,classes=[list(map(list,x)) for x in sorted(expected)]))
   reduced.append(dict(n=n,all_namings=math.factorial(n),keys=keys,classes=len(actual),call=call,oracle=pin(artifact),complete_sets_equal=True))
  for k in range(2):
   seed=1091023000+100*mi+k;rng=random.Random(seed);sig=list(range(83));rng.shuffle(sig);pt=[[rng.randrange(27) for _ in range(n)] for n in L];ct=literal_encode(m,pt,sig);assert encode(m,pt,sig)==ct
   obj,call=solve(m,ct,f'supplied_{name}_{k}',supplied=sig,cap=30)
   assert obj['status']=='COMPLETE' and len(obj['witnesses'])==1 and obj['witnesses'][0]['text']==pt
   assert all(literal_encode(m,w['text'],w['naming'])==ct for w in obj['witnesses'])
   full.append(dict(seed=seed,characters=1027,call=call))
   for f in [1,2,3]:
    bad=encode(m,pt,sig,fault=f)
    assert bad!=ct
    # A fixed supplied naming and known text are the fault predicate.
    assert literal_encode(m,pt,sig)!=bad
    faults.append(dict(case=k,fault=f,sensitive=True,scope='Supplied full physical rule/text, not an assertion about all alternative namings.'))
  rows.append(dict(id=name,status='PASS',reduced=reduced,supplied=full,faults=faults))
  write(R/'CONTROLS1091.json',dict(rows=rows,status='PASS' if len(rows)==len(kept) else 'IN_PROGRESS'))
 clock('stage2_controls_complete',candidates=len(kept),reduced=2*len(kept),supplied=2*len(kept),faults=6*len(kept))
 checkpoint('stage2 exact matching census qualifies against complete reduced naming oracles')
if __name__=='__main__':controls()
