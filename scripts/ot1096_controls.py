"""Exhaustive reduced physical oracles and sensitive opening-tree faults."""
from ot1096_tree import *

def physical_encode(m,pt,sigma,h=None):
 h=classes(m)if h is None else h;out=[]
 for row in pt:
  deck=list(sigma);cy=[]
  for a in row:
   cy.append(deck[m['bank'][a]])
   old=deck[:];deck=[old[m['actions'][h[a]][x]]for x in range(m['n'])]
  out.append(cy)
 return out

def physical_decode(m,ct,sigma):
 out=[];h=classes(m)
 for row in ct:
  deck=list(sigma);pt=[]
  for g in row:
   bank=[deck[x]for x in m['bank']]
   if g not in bank:return None
   a=bank.index(g);pt.append(a)
   deck=[deck[m['actions'][h[a]][x]]for x in range(m['n'])]
  out.append(tuple(pt))
 return tuple(out)

def brute_classes(m,ct):
 found=set();keys=0
 for sigma in itertools.permutations(range(m['n'])):
  pt=physical_decode(m,ct,sigma)
  if pt is not None:found.add(pt);keys+=1
 return found,keys

def signature(v):return(tuple(pattern(v)),tuple(a%2 for a in v))

def reduced():
 clock('stage1_reduced_before');rows=[];counterexamples=[]
 for n in [7,8]:
  m=recipe('PORT10',n,3);rng=random.Random(1096100000+n);sigma=list(range(n));rng.shuffle(sigma)
  # A common3letter prefix, then independent reset suffixes. Every H is tested.
  head=[0,0,1];pt=[head+[rng.randrange(3)for _ in range(12+b)]for b in range(3)]
  ct=physical_encode(m,pt,sigma);expected,keys=brute_classes(m,ct)
  tree=opentree(m,ct,f'reduced{n}',shape=[3]*3,node_cap=10,leaf_cap=30,first_leaf=False,seconds=600,resume=False)
  actual=read_leaf_classes(tree)
  assert tree['exact_coverage_complete']and actual==expected,(n,tree['status'],len(actual),len(expected))
  legal={tuple(z[0][:3])for z in expected};groups={}
  for v in itertools.product(range(3),repeat=3):groups.setdefault(signature(v),[]).append(v)
  ce=next((dict(legal=list(a),empty=list(b),same_equality_and_parity=True)for vs in groups.values()for a in vs for b in vs if a in legal and b not in legal),None)
  assert ce,'Need a physical exact-bank counterexample before rejecting equality/parity quotient'
  counterexamples.append(dict(n=n,**ce))
  p=G/f'controls/reduced{n}.json';write(p,dict(recipe=m,ciphertext=ct,plaintext=pt,naming=sigma,expected=[list(map(list,z))for z in sorted(expected)],tree=tree))
  rows.append(dict(n=n,permutations=math.factorial(n),H=27,keys=keys,classes=len(expected),legal_openings=len(legal),tree_nodes=len(tree['calls']),exact_leaf_set=True,artifact=pin(p),counterexample=ce))
 write(R/'REDUCED_CONTROLS1096.json',dict(status='PASS',rows=rows,parity_equality_counterexamples=counterexamples))
 clock('stage1_reduced_complete')

def full():
 clock('stage1_full_before');rows=[];faults=[]
 for i in range(2):
  m=recipe('PORT10');rng=random.Random(1096110000+i);sigma=list(range(83));rng.shuffle(sigma)
  head=[0,0,1,2,4,6,8,10,12]
  pt=[]
  for b,length in enumerate(L):pt.append(head[:SHAPE[b]]+[rng.randrange(27)for _ in range(length-SHAPE[b])])
  ct=physical_encode(m,pt,sigma);crib=prefix_crib(head)
  o,c=solve(m,ct,f'full{i}',supplied=sigma,crib=crib,cap=30)
  assert o['status']=='SAT'and o['witnesses'][0]['text']==pt
  alternative=head[:];alternative[0]=26;alternative[1]=26
  assert signature(alternative)==signature(head)
  q,d=solve(m,ct,f'full_bankdependence{i}',supplied=sigma,crib=prefix_crib(alternative),cap=30)
  assert q['status']=='COMPLETE'and not q['witnesses']
  rows.append(dict(case=i,positive=c,same_equality_parity_wrong_bank=d,exact_bank_dependence=True))
  if i==0:
   for fault in ['wrong_parity','wrong_bank_site','dropped_body','mismatched_shared_position']:
    mm=copy.deepcopy(m);bb=copy.deepcopy(crib);cc=copy.deepcopy(ct);given=None
    if fault=='wrong_parity':given=classes(m);given[0]=1
    elif fault=='wrong_bank_site':mm['bank'][0]=1
    elif fault=='dropped_body':
     # A wrapper must reject incomplete9body packets before a permissive solve.
     cc=cc[:-1]
     try:validate_shape(mm,cc,bb)
     except AssertionError:faults.append(dict(fault=fault,caught=True,mechanism='input body-count invariant'));continue
     raise AssertionError('Dropped body not detected')
    else:bb[1][0]=2
    q,d=solve(mm,cc,'fault_'+fault,supplied=sigma,given_classmap=given,crib=bb,cap=30)
    assert q['status']=='COMPLETE'and not q['witnesses'],fault
    faults.append(dict(fault=fault,caught=True,call=d))
 write(R/'FULL_CONTROLS1096.json',dict(status='PASS',rows=rows,faults=faults))
 clock('stage1_full_complete')

def validate_shape(m,ct,crib):
 assert len(ct)==9 and list(map(len,ct))==L and len(crib)==9

def freeze():
 clock('stage1_freeze_before')
 assert read(R/'REDUCED_CONTROLS1096.json')['status']=='PASS'and read(R/'FULL_CONTROLS1096.json')['status']=='PASS'
 write(R/'OPENTREE1096.json',dict(status='FROZEN',before_pilot=True,H=27**9,quotient=27**9,quotient_rule='Identity only. Exact bank-letter dependence refutes equality+parity quotient. No unproved symmetry used.',shape=SHAPE,order='All-body positions0,1, then six-body2,3,4, then four-body5,6,7,8; children alphabet0..26, order only.',node_cap_seconds=3,leaf_cap_seconds=300,leaf_first_witness=True,solver_seed=1086000000,prune='Only exact COMPLETE+zero witnesses prunes. UNKNOWN expands, never prunes. Leaf is unchanged gated1089first witness call.',pilot='two exposed1089development plants and their two strictnulls; at most480worker seconds per tree or12000nodes; true-prefix path separately logged report-only; no new source tuning.',selector=pin(ROOT/'results/free_select_1076_20261105/SELECTOR1076.json'),A27_v3_report_only=True,files=[pin(ROOT/'scripts'/x)for x in ['ot1096_tree.py','ot1096_solver.py','ot1096_models.py','ot1096_controls.py']]))
 clock('stage1_complete');checkpoint('stage1 exhaustive controls and frozen exact opening tree')

if __name__=='__main__':
 try:
  if sys.argv[1]=='reduced':reduced()
  elif sys.argv[1]=='full':full()
  elif sys.argv[1]=='freeze':freeze()
 except Exception as e:
  write(R/'CONTROL_FAILURE1096.json',dict(status='FAILED_CONTROL',stage=sys.argv[1],error=repr(e),utc=dt.datetime.now(dt.timezone.utc).isoformat()));raise
