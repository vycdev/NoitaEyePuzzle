#!/usr/bin/env python3
"""Literal table verification; consume 496 data only, not its code."""
import json, math, pathlib, importlib.util
P=pathlib.Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('audit553',P/'audit553.py'); a=importlib.util.module_from_spec(spec); spec.loader.exec_module(a)
d=json.loads((P/'generated/final/census.json').read_text()); w=d['accepted'][0]
act=a.representatives(w['n'])[w['action']]; O,T=a.machine(act,w['readers'],w['updates'])
def trace(O,T,s,inputs):
 out=[]; states=[s]
 for x in inputs:
  out.append(O[s][x]); s=T[s][x]; states.append(s)
 return {'outputs':out,'states':states}
# Expected: distinct first emissions, same next state and identical suffixes.
t0=trace(O,T,a.e,[1,0,2,1,0]); t1=trace(O,T,a.e,[2,0,2,1,0])
assert t0['outputs'][0]!=t1['outputs'][0] and t0['states'][1:]==t1['states'][1:] and t0['outputs'][1:]==t1['outputs'][1:]
# Expected: identity update at one input creates a no-double violation and is rejected.
states553=[tuple(a.M[g][s] for s in range(6)) for g in range(6)]
bad=[row[:] for row in T]
for s in range(6): bad[s][0]=s
assert any(O[s][0] in O[bad[s][0]] for s in range(6))
assert not a.classify(O,bad,act,states553)
# Expected: 496's published tables admit its own faithful global action,
# the same minimal dimensions and a literal collision.
f=json.loads((P.parent/'single_register_commutation_20261030/CROSS_INPUT_FORK.json').read_text())
bank=f['bank']; tr=f['transition']; acts=[tuple(p) for p in f['output_group']]; states=[]
for p in acts:
 perm=[]
 for row in bank:
  target=[p[y] for y in row]
  assert bank.count(target)==1
  perm.append(bank.index(target))
 states.append(tuple(perm))
assert a.classify(bank,tr,acts,states)
assert (f['states'],f['outputs'],f['inputs'])==(6,5,3)
q0=trace(bank,tr,0,[0,0,2,1]); q1=trace(bank,tr,0,[1,0,2,1])
assert q0['outputs'][0]!=q1['outputs'][0] and q0['states'][1:]==q1['states'][1:] and q0['outputs'][1:]==q1['outputs'][1:]
assert math.isclose(f['initial_key_bits'],math.log2(6),abs_tol=1e-12)
receipt={'verdict':'AGREES','minimum_states_outputs_inputs':[6,5,3],'scope':'faithful global action, injective banks, no doubles, reachability, full future coverage; input/output minimum conditional on six states','certified_tuples':len(d['accepted']),'witness':w,'banks':O,'transitions':T,'paths':[t0,t1],'initial_state_count':6,'initial_state_bits':math.log2(6),'step496_paths':[q0,q1],'step496_generic_classifier':True,'no_double_mutation_rejected':True}
(P/'witness_comparison.json').write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n')
