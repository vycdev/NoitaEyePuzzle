"""Ordered support, UNARY1100, COUNT1141, SOURCE1151, COPYCORE1169."""
from m101_1175_decoder import *
from m101_1175_measure import measures,contract,copy_pass,score,build
from m101_1175_source import construct

def free_source(name,seed,seconds=60):
 tick=time.monotonic();rng=random.Random(seed);k=key_draw(name,seed);cc,neq=union_geometry();nb=collections.defaultdict(list)
 for x,y in neq:nb[x].append((y,None));nb[y].append((x,None))
 emit={(b,t):table(name,k,b,t) for b,row in enumerate(cc) for t in range(len(row))}
 for b,row in enumerate(cc):
  for t,(x,y) in enumerate(zip(row,row[1:])):nb[x].append((y,(b,t,t+1)));nb[y].append((x,(b,t+1,t)))
 for trial in range(256):
  if time.monotonic()-tick>seconds:break
  vals={}
  for x in sorted(set(sum(cc,[])),key=lambda x:(-len(nb[x]),rng.random())):
   allowed=list(range(27))
   for y,edge in nb[x]:
    if y not in vals:continue
    if edge is None:allowed=[a for a in allowed if a!=vals[y]]
    else:
     b,t,s=edge;allowed=[a for a in allowed if emit[b,t][a]!=emit[b,s][vals[y]]]
   if not allowed:break
   vals[x]=rng.choice(allowed)
  else:
   pt=[[vals[x] for x in row] for row in cc];ct=encode(name,k,pt);assert ct==independent_encode(name,k,pt)
   m,_=measures(ct);checks={key:v for key,v in contract(m).items() if key not in ('labelling_invariant','copies','core_copy')}
   if all(checks.values()):
    p=G/f'admission/{name}_FREE.json';write(p,dict(name=name,key=k,plaintext=pt,ciphertext=ct,seed=seed,metrics=m,checks=checks))
    return dict(verdict='WITNESS',artifact=pin(p),metrics=m,trials=trial+1,seconds=time.monotonic()-tick,proof='A literal all83,no-double,full-opening-tree/mask witness. All maps are83point permutations, so83is also the exact output-alphabet bound. Shared arbitrary naming preserves every test.')
 return dict(verdict='CAP',seconds=time.monotonic()-tick,scope='Positive builder only; failure never rejects.')

def unary(name):
 ns=dict(globals());defs(ROOT/'scripts/ud1100_screen.py',{'unary_screen'},ns);rows=[]
 for k in range(16):
  T=[[list(table(name,k,b,t)) for t in range(49)] for b in range(9)];x=ns['unary_screen'](T);rows.append(dict(key=k,**x))
 return dict(admitted=any(x['admits_F'] for x in rows),rows=rows,scope='Exact enumeration of all16mechanical schedules; all83!namings preserve the occupied-site intersection. This is an existential family screen, not a population rate.')

def conditional(N,opening):
 cc,neq=union_geometry(copies=[]);nb=collections.defaultdict(set)
 for x,y in neq:nb[x].add(y);nb[y].add(x)
 for row in cc:
  for x,y in zip(row,row[1:]):nb[x].add(y);nb[y].add(x)
 known={cc[b][t] for b in range(9) for t in range(min(opening,OPEN[b]))};seen=set();lg=math.log10(N);hist=collections.Counter()
 for row in cc:
  for root in row:
   if root in seen:continue
   d=len(nb[root]&seen);seen.add(root);hist[d]+=1;lg+=math.log10((1 if root in known else 27)/(83-d))
 return dict(opening=opening,known_distinct=len(known),tree_mask_cells=len(seen),log10_expected_classes_upper=lg,prior_neighbours=dict(hist),proof='Sequential opening-conditioned colour law: a fresh colour has >=83-dchoices and at most27or1admissible images. Sum over paid key tuples is an upper bound on all-text classes; no gauge or alias discount. Exact physical-copy constraints are not charged to make the bound look smaller.')

def count(name):
 ns=dict(globals());defs(ROOT/'scripts/m96_1141_countgate.py',{'summary','expectation','admission_report'},ns)
 def death(raw):
  ct=[];off=0
  for n in L:ct.append(raw[off:off+n]);off+=n
  return decode(name,ct,first_death=True).get('first_death_cell')
 N=16*math.factorial(83)
 r=ns['admission_report'](label=name,mechanical_count=16,naming_count=math.factorial(83),alias_classes=N,reach=[27],first_death=death,samples=64,seed_base=1175210000+1000*list(DESIGNS).index(name),proof=dict(reach='Each fixed schedule/phase/bodymap is a permutation of83points, andBhas27distinct sites, so exactly27reachable glyphs at every position.',classes='Paid16*83!tuples upper-bound true all-text classes. No original-key identifiability or exact alias count claimed. An upper bound below1e-6is sufficient for this gate.',opening='Identical pre49phase maps preserve the source tree/mask exactly. Source witness proves no adjacent doubles is achievable.'))
 cond=[conditional(N,h) for h in (0,12,24)]
 return dict(COUNTGATE1141=r,opening_conditioned=cond,admitted=r['admitted'] and cond[0]['log10_expected_classes_upper']<=-6,empirical_horizons='64paired iid diagnostics through the same exact free-naming decoder; conditional bound is analytic and independent of those finite calls.')

def admission(name):
 clock('admission_before',design=name);idx=list(DESIGNS).index(name);row=dict(id=name,ordered_chain=['PRINTED_SUPPORT83_AND_NO_DOUBLES_UNDER_OPENING_TREE','UNARY_SCREEN1100','COUNTGATE1141_OPENING_CONDITIONED','SOURCESAT1151','COPYCORE1169'])
 free=free_source(name,1175220000+idx);row['support']=free
 if free['verdict']!='WITNESS':return row|dict(status='CAP',first_death=None,unresolved_stage='PRINTED_SUPPORT')
 u=unary(name);row['UNARY_SCREEN1100']=u
 if not u['admitted']:return row|dict(status='EXACT_UNARY_DEATH',first_death='UNARY_SCREEN1100')
 c=count(name);row['count']=c
 if not c['admitted']:return row|dict(status='EXACT_COUNT_DEATH',first_death='COUNTGATE1141')
 book=read(R/'SOURCES1175.json')['books'][idx]['book'];key=key_draw(name,1175230000+idx);p=G/f'admission/{name}_NAT.json'
 src=construct(name,book,phase_key(name,key),1175230000+idx,90,str(p));row['SOURCESAT1151']=src
 if src['verdict']!='WITNESS':return row|dict(status='CAP',first_death=None,unresolved_stage='SOURCESAT1151')
 x=read(p);m,detail=measures(x['ciphertext']);write(G/f'admission/{name}_core.json',detail);passed=copy_pass(m)
 row['COPYCORE1169']=dict(score=score(m),metrics=m,passed=passed,binding=True,protocol=pin(ROOT/'results/marathon100_1169_20261107/COPYCORE_PROTOCOL1169.json'),frozen_qualification=pin(ROOT/'results/marathon100_1169_20261107/COPYCORE_PILOT1169.json'),source_selected_without_core_score=True,scope='Adopts the frozen1169rule and its8/8qualification without reselecting or tuning it. S_core>0on this first held-key source witness is required. Failure rejects this finite source-admission contract only.')
 return row|dict(status='ADMITTED' if passed else 'COPYCORE_SOURCE_CONTRACT_DEATH',first_death=None if passed else 'COPYCORE1169')
if __name__=='__main__':
 if sys.argv[1]=='build':build()
 else:write(sys.argv[2],admission(sys.argv[1]))
