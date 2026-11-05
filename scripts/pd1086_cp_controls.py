from pd1086_cp_solver import *
from pd1086_controls import oracle,literal_encode

def main():
 clock('stage2_cp_controls_before');rows=[]
 for name in ['TOPDECK','MOD3','H27']:
  for n in [7,8]:
   prev=read(G/f'controls/reach_oracle_{name}_{n}.json');m=prev['recipe'];ct=prev['ciphertext'];expected={tuple(map(tuple,z))for z in prev['expected']};o,c=solve(m,ct,f'cp_oracle_{name}_{n}',cap=60);actual={tuple(map(tuple,w['text']))for w in o['witnesses']};assert o['status']=='COMPLETE'and actual==expected;(G/f'controls/cp_oracle_{name}_{n}.json').write_bytes((G/f'controls/reach_oracle_{name}_{n}.json').read_bytes());rows.append(dict(recipe=name,n=n,all_namings=math.factorial(n),classes=len(expected),exact_class_sets=True,call=c))
 for name in ['TOPDECK','H27']:
  for n in [7,8]:
   prev=read(G/f'controls/reach_multi_{name}_{n}.json');m=prev['recipe'];ct=prev['ciphertext'];expected={tuple(map(tuple,z))for z in prev['expected']};o,c=solve(m,ct,f'cp_multi_{name}_{n}',cap=60);actual={tuple(map(tuple,w['text']))for w in o['witnesses']};assert o['status']=='COMPLETE'and actual==expected;(G/f'controls/cp_multi_{name}_{n}.json').write_bytes((G/f'controls/reach_multi_{name}_{n}.json').read_bytes());rows.append(dict(recipe=name,n=n,all_namings=math.factorial(n),classes=len(expected),exact_class_sets=True,call=c))
 full=[]
 for name in ['TOPDECK','PORT7','MOD3','H27']:
  x=read(G/f'controls/full_{name}.json');o,c=solve(x['recipe'],x['ciphertext'],f'cp_supplied_{name}',cap=60,supplied=x['naming'],given_classmap=x['classmap']);assert o['status']=='COMPLETE'and len(o['witnesses'])==1 and o['witnesses'][0]['text']==x['plaintext'];full.append(dict(recipe=name,call=c,correct=1027,literal_reencrypts=literal_encode(x['recipe'],x['plaintext'],x['naming'],x['classmap'])==x['ciphertext']))
 faults=read(R/'CONTROLS1086.json')['sensitive_faults'];assert all(x['miss']for x in faults)
 write(R/'CONTROLS_CP1086.json',dict(status='PASS',reduced=rows,full=full,sensitive_faults=faults,independent_oracle=pin(R/'CONTROLS_REACH1086.json')))
 import ortools
 write(R/'IMPLEMENTATION_CP1086.json',dict(source=pin(ROOT/'scripts/pd1086_cp_solver.py'),controls=pin(R/'CONTROLS_CP1086.json'),ortools_version=ortools.__version__,cap_seconds=120,class_cap=65536,workers=1,threads=1,exactness='E_t=D_t C^-t. For U_c=tau_c C, E_(t+1)=E_t(C^t tau_c C^-t). Only the2or4transpositionendpointsneednewcardvariables. EmitE_t(bank[a]+t). Initial83namesareallDifferent; a selects the observed glyph through an element constraint and drives public action class. H27usesanunknown27bitmapthroughanotherelement. Sharedcipherprefixesmergeinatrie. Solve,blocktheentireplaintextandrepeat. This quotients unused naming and Hbit completions. COMPLETE requires INFEASIBLE after all emitted plaintexts are blocked, never merely a feasible witness or timeout.',language='No language objective/pruning. PinnedEnglishorder5selects COMPLETEsets;Finnishorder4pinned;A27v3reportonly.',before_recovery_plants=True))
 clock('stage2_cp_controls_complete',reduced=len(rows),full=len(full));checkpoint('qualify exact two-card swap circuit with complete naming oracles')
if __name__=='__main__':main()
