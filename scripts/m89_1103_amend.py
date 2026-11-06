"""Correct the C1 chart scope; preserve the original failed price pilot."""
from m89_1103_science import *
from m89_1103_inversion_v2 import solve

def main():
 clock('stage1_C1_scope_amendment_before');original=read(R/'INVERSION1103.json');oldprice=read(R/'INVERSION_PRICE1103.json');rows=[];rng=random.Random(1103060000)
 for case in range(12):
  designs=[]
  for z in [2,3]:
   B=[0,z]
   for p in range(5):
    if set(B)&{(a+p+1)%5 for a in B}:continue
    first={(a+2+p)%5 for a in B};before={(a+1)%5 for a in B}
    for E in itertools.permutations(range(5)):
     if {E[a] for a in first}&before:continue
     designs.append(dict(n=5,bank=B,starts=[2],late=3,phases=[p],tail=[0],early=[list(E)]))
  if case<6:
   p=rng.choice(designs);pt=[[rng.randrange(2) for _ in range(8)]];sig=rng.sample(range(5),5);T=literal(p,[8]);ct=[[sig[T[0][t][a]] for t,a in enumerate(pt[0])]]
  else:ct=[[rng.randrange(5) for _ in range(8)]]
  brute=False;checks=0
  for p in designs:
   T=literal(p,[8]);d={g:set(range(5)) for g in ct[0]}
   for t,g in enumerate(ct[0]):d[g]&=set(T[0][t])
   for sig in itertools.permutations(range(5)):
    checks+=1
    if all(sig[g] in v for g,v in d.items()):brute=True;break
   if brute:break
  out=solve(ct,'C1',cap=10,n=5,A=2,starts=[2],late=3);assert out['verdict']==('SAT' if brute else 'UNSAT')
  rows.append(dict(case=case,verdict=out['verdict'],designs=len(designs),literal_namings=checks))
 assert {r['verdict'] for r in rows}=={'SAT','UNSAT'}
 full=[]
 for i in range(4,8):
  d=read(G/f'controls/fresh{i}.json');p=d['parameters'];rng=random.Random(1103061000+i)
  for b in range(9):
   first=sorted({(a+p['starts'][b]+p['phases'][b])%83 for a in p['bank']});previous={(a+p['starts'][b]-1)%83 for a in p['bank']};allowed=sorted(set(range(83))-previous);target=rng.sample(allowed,27);rest=sorted(set(range(83))-set(first));dest=sorted(set(range(83))-set(target));rng.shuffle(dest);E=list(range(83))
   for a,z in zip(first+rest,target+dest):E[a]=z
   assert sorted(E)==list(range(83));p['early'][b]=E
  T=literal(p,L);d['ciphertext']=[[d['naming'][T[b][t][a]] for t,a in enumerate(row)] for b,row in enumerate(d['plaintext'])];d['parameters']=p
  out=G/f'controls/C1_fullchart{i}.json';write(out,d);r=solve(d['ciphertext'],'C1',cap=30,fixed=p);assert r['verdict']=='SAT'
  full.append(dict(case=i,artifact=pin(out),fixed_result=r))
 write(R/'C1_FULLCHART_CONTROLS1103.json',dict(status='PASS',reduced=rows,full=full,qualification='Twelve exhaustive C1 cases with arbitrary boundary-compatible charts, plus four full-size prose controls whose switch banks are moved. Original fixed-bank subset controls remain valid.'))
 definition=copy.deepcopy(original);definition['status']='FROZEN_C1_SCOPE_CORRECTION_BEFORE_EYE';definition['previous_definition']=pin(R/'INVERSION1103.json');definition['classes']['C1']['early_chart']='At s_b compose ANY static site permutation E_b for which E_b(B+s_b+p_b) is disjoint from B+s_b-1. Pointwise fixation is NOT required. All other C0 parameter and late rules retained.';definition['classes']['C1']['coupling']='The shared X_g, common bank and prefix still couple all bodies; arbitrary charts do not remove those constraints. The first occupied bank may move while the insertion boundary forbids a double.';definition['files']=[pin(ROOT/'scripts/m89_1103_inversion_v2.py')];definition['controls'].append(pin(R/'C1_FULLCHART_CONTROLS1103.json'))
 write(R/'INVERSION_FINAL1103.json',definition);checkpoint('stage1 correct C1 free-chart scope with new exact controls before price')
 prices=[]
 for label,ct in [(f'plant{i}',read(G/f'controls/C1_fullchart{i}.json')['ciphertext']) for i in [6,7]]:
  clock('stage1_C1_final_price_before',packet=label);r=solve(ct,'C1',cap=90,count=2);out=G/f'outputs/price_C1_final_{label}.json';write(out,r);prices.append(dict(packet=label,verdict=r['verdict'],seconds=r['seconds'],parameter_solutions=r['count_lower_bound'],count_complete=r['count_complete'],output=pin(out)));write(R/'C1_FINAL_PRICE1103.json',dict(status='IN_PROGRESS',rows=prices))
 parent=read(G/'controls/C1_fullchart6.json')['ciphertext'];child,cert=make_null(None,parent,1103062000);write(G/'controls/price_C1_final_null.json',dict(ciphertext=child));write(R/'C1_FINAL_PRICE_NULLCERT1103.json',cert)
 clock('stage1_C1_final_price_before',packet='null');r=solve(child,'C1',cap=90,count=2);out=G/'outputs/price_C1_final_null.json';write(out,r);prices.append(dict(packet='null',verdict=r['verdict'],seconds=r['seconds'],parameter_solutions=r['count_lower_bound'],count_complete=r['count_complete'],output=pin(out)))
 write(R/'C1_FINAL_PRICE1103.json',dict(status='INVERSION_FAIL',rows=prices,C0_price=pin(R/'INVERSION_PRICE1103.json'),reason='C0firstdecisionsareUNKNOWN; C1scope correction does not reopen or relax that failed prerequisite. New C1 full-chart price results are recorded separately.',Eye_permission=False))
 write(R/'EYE_INVERSION1103.json',dict(status='NOT_RUN_INVERSION_FAIL',classes={k:dict(Eye='NOT_RUN',strict_nulls=['NOT_RUN']*4,solution_count=None,core=None) for k in ['C0','C1']},final_definition=pin(R/'INVERSION_FINAL1103.json'),reason='C0unknown-design price failed. Full C1 controls and price supplement completed without Eye access. UNKNOWN is never UNSAT.',original_price=pin(R/'INVERSION_PRICE1103.json'),C1_final_price=pin(R/'C1_FINAL_PRICE1103.json')))
 clock('stage1_scope_amendment_complete');checkpoint('stage1 finish full C1 price; stage2 no-access branch preserved')

if __name__=='__main__':main()
