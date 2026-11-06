"""Physical permutation oracles; all negative premises certified before CP calls."""
from op1099_leaf import *
def physical_encode(m,pt,sigma,h=None):
 h=classes(m)if h is None else h;out=[]
 for row in pt:
  cards=sigma[:];cy=[]
  for a in row:
   cy.append(cards[m['bank'][a]]);old=cards[:];cards=[old[m['actions'][h[a]][x]]for x in range(m['n'])]
  out.append(cy)
 return out

def physical_decode(m,ct,sigma,h=None):
 h=classes(m)if h is None else h;pt=[]
 for row in ct:
  cards=sigma[:];seq=[]
  for g in row:
   bank=[cards[x]for x in m['bank']]
   if g not in bank:return None
   a=bank.index(g);seq.append(a);old=cards[:];cards=[old[m['actions'][h[a]][x]]for x in range(m['n'])]
  pt.append(seq)
 return pt

def brute(m,ct):
 found=set();keys=0
 for sigma in itertools.permutations(range(m['n'])):
  p=physical_decode(m,ct,list(sigma))
  if p is not None:found.add(tuple(map(tuple,p)));keys+=1
 return found,keys

def reduced():
 clock('stage1_reduced_before');rows=[]
 for n in [7,8]:
  m=recipe('PORT10',n,3);rng=random.Random(1099100000+n);sigma=list(range(n));rng.shuffle(sigma)
  pt=[[0,1]+[rng.randrange(3)for _ in range(13+b)]for b in range(3)];ct=physical_encode(m,pt,sigma);expected,keys=brute(m,ct)
  actual=set();leaves=[]
  for pair in itertools.product(range(27),repeat=2):
   q=leaf(m,ct,pair,f'control_reduced{n}_{pair[0]}_{pair[1]}',cap=10,limit=65536)
   assert q['status']!='UNRESOLVED'
   o=read(ROOT/q['call']['output']['path']);actual.update(tuple(map(tuple,w['text']))for w in o['witnesses']);leaves.append(q)
  assert actual==expected
  p=G/f'controls/reduced{n}.json';write(p,dict(recipe=m,ciphertext=ct,plaintext=pt,naming=sigma,expected=[list(map(list,z))for z in sorted(expected)],leaves=leaves))
  rows.append(dict(n=n,permutations=math.factorial(n),keys=keys,classes=len(expected),leaves=729,empty=sum(q['status']=='EMPTY'for q in leaves),legal=sum(q['status']=='SELECTED'for q in leaves),union_exact=True,production_finalizer=True,artifact=pin(p)))
 write(R/'REDUCED_CONTROLS1099.json',dict(status='PASS',rows=rows));clock('stage1_reduced_complete')

def full():
 clock('stage1_full_before');rows=[];faults=[]
 for i in range(2):
  m=recipe('PORT10');rng=random.Random(1099110000+i);sigma=list(range(83));rng.shuffle(sigma)
  pt=[[0,3]+[rng.randrange(27)for _ in range(n-2)]for n in L];ct=physical_encode(m,pt,sigma)
  assert physical_decode(m,ct,sigma)==pt
  q=leaf(m,ct,[0,3],f'control_full{i}',30,64,supplied=sigma)
  o=read(ROOT/q['call']['output']['path']);assert q['status']=='SELECTED'and len(o['witnesses'])==1 and o['witnesses'][0]['text']==pt
  rows.append(q)
  if i==0:
   for fault in ['wrong_parity_pair','wrong_bank_site','mismatched_shared_position']:
    mm=copy.deepcopy(m);crib=[[0,3]for _ in ct];hm=classes(m)
    if fault=='wrong_parity_pair':
     hm[0]=1;reason='With known naming, forced first letter0 now swaps sites1/10; the second glyph for bank9 cannot match forced letter3.'
    elif fault=='wrong_bank_site':
     mm['bank'][0],mm['bank'][1]=mm['bank'][1],mm['bank'][0];reason='Known first glyph is naming[0]; swapped bank requires naming[3] for forced letter0, distinct by permutation.'
    else:crib[1][0]=2;reason='Equal reset ciphertext prefixes force the same source letters; the two cribs demand0and2.'
    decoded=physical_decode(mm,ct,sigma,hm);empty=decoded is None or any(decoded[b][:len(c)]!=c for b,c in enumerate(crib))
    assert empty
    premise=G/f'controls/premise_{fault}.json';write(premise,dict(before_solver=True,independent_unique_physical_decode=decoded,EMPTY=True,reason=reason,recipe=mm,crib=crib,ciphertext=ct,naming=sigma,classmap=hm))
    z=leaf(mm,ct,[0,3],f'control_fault_{fault}',30,64,supplied=sigma,crib=crib,given_classmap=hm)
    assert z['status']=='EMPTY';faults.append(dict(fault=fault,premise=pin(premise),call=z))
 write(R/'FULL_CONTROLS1099.json',dict(status='PASS',positives=rows,faults=faults,new1679=True,negative_premises_proved_before_calls=True));clock('stage1_full_complete')

if __name__=='__main__':
 try:globals()[sys.argv[1]]()
 except Exception as e:
  write(R/'CONTROL_FAILURE1099.json',dict(status='FAILED_CONTROL',stage=sys.argv[1],error=repr(e),utc=dt.datetime.now(dt.timezone.utc).isoformat()));raise
