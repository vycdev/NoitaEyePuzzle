"""Freeze inherited recipes, then qualify common-word tuples on synthetic controls."""
from mc1109_checker import *
import math,copy

def literal_relation(m,offsets):
 out=set();last=max(offsets);n=m['n']
 for word in itertools.product(range(2),repeat=last):
  deck=list(range(n));choices=[]
  for t in range(last+1):
   if t in offsets:choices.append([deck[m['bank'][a]]for a in range(m['A'])if t==last or a%2==word[t]])
   if t<last:deck=[deck[m['actions'][word[t]][s]]for s in range(n)]
  out.update(itertools.product(*choices))
 return out

def naming_census(m,packet):
 count=0;parities=set()
 for naming in itertools.permutations(range(m['n'])):
  words=[]
  for row in packet:
   deck=list(naming);word=[]
   for glyph in row:
    site=deck.index(glyph)
    if site not in m['bank']:break
    a=m['bank'].index(site);word.append(a%2);deck=[deck[s]for s in m['actions'][a%2]]
   else:words.append(tuple(word));continue
   break
  else:count+=1;parities.add(tuple(words))
 return dict(legal_namings=count,compatible_parity_tuples=len(parities),namings_enumerated=math.factorial(m['n']))

class Legacy:
 def __init__(self):
  self.fn=ctypes.CDLL(str(G/'multicard.dylib')).m90_check;self.fn.argtypes=[ctypes.c_void_p,ctypes.c_void_p,*([ctypes.c_int]*3),ctypes.c_void_p,ctypes.c_void_p,ctypes.c_int,ctypes.c_void_p]
 def check(self,m,packet):
  xs=[np.array(sum(packet,[]),dtype=np.int32),np.array(list(map(len,packet)),dtype=np.int32),np.array(m['bank'],dtype=np.int32),np.array(sum(m['actions'],[]),dtype=np.int32),np.zeros(6,dtype=np.int32)]
  self.fn(xs[0].ctypes.data,xs[1].ctypes.data,len(packet),m['n'],m['A'],xs[2].ctypes.data,xs[3].ctypes.data,2,xs[4].ctypes.data)
  return 'EMPTY'if xs[4][0]else'OPEN'

def prepare():
 clock('stage1_definitions_freeze_before');screen=read(ROOT/'generated/m90_1108/screens.json')['rows'];members=[model(r['family'],r['key'])for r in screen if r['status']=='RETAINED'];assert len(members)==122
 old=read(ROOT/'generated/m90_1108/frozen_members.json');assert[m for m in members if m['family']in read(ROOT/'results/marathon90_1108_20261106/FREEZE1108.json')['families']]==old
 write(R/'MEMBERS1109.json',members)
 write(R/'MODEL_FREEZE1109.json',dict(status='ALL_122_INHERITED_MEMBERS_FROZEN_BEFORE_NEW_RESULT',families={f:sum(m['family']==f for m in members)for f in FAMILIES},members=pin(R/'MEMBERS1109.json'),unchanged_1108_actions=True,framing='933 reset;9 independent bodies, same unknown bijective 83-glyph naming; read0..26; public rank parity selects one of two fixed permutations',coupling=dict(k2='Every pair in each body, no distance cutoff',k3='Every triple in each body, full136-clock window',join='Exact common-parity-word tuple relations; generalized arc consistency on shared injective naming; tierB origin/action/source propagation and exact matching alternate to fixed point',interpretation='EMPTY is necessary-legality contradiction; OPEN is not physical SAT. Separate tuple histories need not have a common whole-message history.'),control_seeds=1109100000,pilot_seeds='1109200000 onward; two parent plants/family, four strict nulls/family',power_rule='Family union: both own-family plants OPEN under their true retained member; a null is killed only if every retained member is EMPTY; POWERED iff >=3/4 killed at frozen k3. k2 reported separately.',failure='Any control disagreement CONTROL_FAIL; one correction allowed; second disagreement stops. No actual Eye input before Stage3.'))
 checkpoint('stage1 freeze all122 inherited recipes before new results')

def controls():
 clock('stage1_controls_before');build();members=read(R/'MEMBERS1109.json');rows=[];allrel=0;legacy=Legacy()
 for fi,fam in enumerate(FAMILIES):
  reduced=[];full=[];faults=[];relchecks=0
  for case in range(3):
   n=6+case%2;m=model(fam,case,n,2);seed=1109100000+fi*100+case;x=synthetic(m,seed,[5,6],False);q=Multi(m,T=6,W=6)
   # A separate physical enumeration covers every parity word and origin tuple.
   for k in [2,3]:
    for times in itertools.combinations(range(6),k):
     offsets=[t-times[0]for t in times];d1=offsets[1];d2=offsets[2]if k==3 else 0
     truth=literal_relation(m,times)
     actual={v for v in itertools.product(range(n),repeat=k)if q.has(k,d1,d2,times[0],*v)}
     assert actual==truth,('CONTROL_FAIL_TUPLE',fam,case,times,len(actual),len(truth))
     relchecks+=1
   packet=x['ciphertext'];c=naming_census(m,packet);assert c['legal_namings']>0
   z=[q.check(packet,k)for k in [2,3]];assert all(v['status']=='OPEN'for v in z),('CONTROL_FAIL_PLANT',fam,case,z)
   reduced.append(dict(seed=seed,n=n,case='legal',enumeration=c,k2=z[0],k3=z[1]))
   bad=copy.deepcopy(packet);bad[0][1]=bad[0][0];cc=naming_census(m,bad);zz=[q.check(bad,k)for k in [2,3]]
   assert cc['legal_namings']==0 and all(v['status']=='EMPTY'for v in zz),('CONTROL_FAIL_FAULT',fam,case,cc,zz)
   reduced.append(dict(seed=seed,n=n,case='impossible_adjacent_disjoint_bank',enumeration=cc,k2=zz[0],k3=zz[1]));q.close()
  mm=[m for m in members if m['family']==fam]
  for case,m in enumerate([mm[0],mm[-1]]):
   seed=1109110000+fi*100+case;x=synthetic(m,seed);write(G/f'control_{fam}_{case}.json',x);q=Multi(m);z=[q.check(x['ciphertext'],k)for k in [2,3]]
   assert all(v['status']=='OPEN'for v in z),('CONTROL_FAIL_FULL',fam,case,z)
   full.append(dict(seed=seed,key=m['key'],input=pin(G/f'control_{fam}_{case}.json'),k2=z[0],k3=z[1],build_seconds=q.build_seconds))
   bad=copy.deepcopy(x['ciphertext']);bad[case][1]=bad[case][0]
   premise=dict(disjoint_bank_images=all(not set(m['bank'])&{U[s]for s in m['bank']}for U in m['actions']),body=case,clocks=[0,1],glyph=bad[case][0]);assert premise['disjoint_bank_images']
   zz=[q.check(bad,k)for k in [2,3]];assert all(v['status']=='EMPTY'for v in zz),('CONTROL_FAIL_FULLFAULT',fam,case,zz)
   write(G/f'fault_{fam}_{case}.json',dict(model=m,ciphertext=bad,premise=premise));faults.append(dict(input=pin(G/f'fault_{fam}_{case}.json'),premise=premise,k2=zz[0],k3=zz[1]));q.close()
  allrel+=relchecks;rows.append(dict(family=fam,reduced=reduced,full=full,faults=faults,exact_tuple_relation_checks=relchecks));clock('stage1_family_controls_complete',family=fam)
 # Mutant is the literal inherited native tier B with tuple calls disabled.
 # Reproduce all 122 historical synthetic PRICE1108 OPEN calls, not Eye packets.
 mutant=[];oldprice=read(ROOT/'results/marathon90_1108_20261106/PRICE1108.json')
 for row in oldprice['rows']:
  x=read(ROOT/f'generated/m90_1108/price_{row["family"]}.json')
  for c in row['calls']:
   m=model(row['family'],c['key']);p=x['plant']['ciphertext']if c['packet']=='plant'else x['null'];a=legacy.check(m,p)
   assert a==c['verdict']['status']=='OPEN';mutant.append(dict(family=row['family'],key=c['key'],packet=c['packet'],status=a))
 write(R/'CONTROLS1109.json',dict(status='PASS',rows=rows,reduced_packets=48,full_hidden_key_plants=16,full_proven_faults=16,exact_origin_relation_checks=allrel,mutant_calls=len(mutant),mutant_status='122/122 inherited synthetic OPEN verdicts reproduced; no Eye packet opened',mutant_rows=mutant))
 write(R/'MULTICARD1109.json',dict(status='QUALIFIED_NECESSARY_REFINEMENT',model_freeze=pin(R/'MODEL_FREEZE1109.json'),members=pin(R/'MEMBERS1109.json'),controls=pin(R/'CONTROLS1109.json'),implementation=[pin(ROOT/'scripts'/s)for s in ['mc1109_native.cpp','mc1109_tuple.inc','mc1109_checker.py','mc1109_models.py','mc1109_stage1.py']],native=pin(G/'multicard.dylib'),window=136,orders=[2,3],soundness='Every exact common-word tuple relation retained; only unsupported naming edges deleted; tierB and exact matching alternate. OPEN remains a necessary relaxation.'))
 clock('stage1_complete',reduced=48,full_plants=16,faults=16,exact_relations=allrel,mutant=len(mutant));checkpoint('stage1 qualify exact wholebody pair and triple relations')
if __name__=='__main__':
 if '--freeze' in sys.argv:prepare()
 else:controls()
