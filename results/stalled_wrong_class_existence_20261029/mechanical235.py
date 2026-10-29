#!/usr/bin/env python3
import json,itertools,datetime,hashlib
from model235 import *
from sat235 import Encoder
from finalize235 import validate
from pysat.solvers import Solver

c=json.loads((SRC/'generated/case_223000000.json').read_text());k=key_with_pairs(c['key'],c['key']['pairs']);ct=c['ciphertext'];truth=c['truth']
# Independently compose the 55^2 swap permutations as functions.
pairs=list(itertools.combinations(range(11),2));products=set()
for p in pairs:
 for q in pairs:
  def move(i,p):return p[1] if i==p[0] else p[0] if i==p[1] else i
  products.add(tuple(move(move(i,q),p) for i in range(11)))
assert len(pairs)==55 and len(products)==1321
# Complete domain and factor witnesses match independent products.
menus=[]
for a in range(4):
 d=actions(11,k['S'],k['read'],a)
 assert all(tuple(k['S'][v] for v in t) in {u for u,_ in d} for t in products if k['read'][a] not in [k['S'][t[r]] for r in k['read']])
 menus.append(len(d))
w=c['raw']['classes'][0];wk=key_with_pairs(k,w['representative_pairs']);r={'status':'SAT','pairs':wk['pairs'],'plaintext':w['plaintext']}
assert validate(c,r)['status']=='WITNESS'
assert validate(None,r)['status']=='INVALID'
assert validate(c,{'status':'TIMEOUT'})['status']=='UNKNOWN'
assert validate(c,{'status':'UNSAT'})['status']=='UNSAT_UNVERIFIED'
bad=dict(r);bad['plaintext']=[x[:] for x in r['plaintext']];bad['plaintext'][0][0]=(bad['plaintext'][0][0]+1)%4
assert validate(c,bad)['status']=='INVALID'
bad={'status':'SAT','pairs':k['pairs'],'plaintext':truth};assert validate(c,bad)['status']=='INVALID'
# Mutation detection: order and update alter some ciphertext under an actual witness.
found=False
for a,ps in enumerate(wk['pairs']):
 pp=[[list(p) for p in row] for row in wk['pairs']];pp[a].reverse();changed=key_with_pairs(k,pp)
 try: different=replay(changed,w['plaintext'])!=ct
 except AssertionError:different=True
 if different:found=True;break
assert found
# Emission corruption and action corruption are rejected by independent replay.
corrupt=[row[:] for row in ct];corrupt[0][0]=(corrupt[0][0]+1)%11;assert replay(wk,w['plaintext'])!=corrupt
badkey={**wk,'actions':[v[:] for v in wk['actions']]};badkey['actions'][0][0]=(badkey['actions'][0][0]+1)%11
try:replay(badkey,w['plaintext']);raise RuntimeError('invalid action accepted')
except AssertionError:pass
# A global naming permutation never creates a new class.
renamed=[[3-x for x in row] for row in truth];assert canonical(renamed)==canonical(truth)
# Full-size production encoder supports this known wrong witness, including class blocker.
e=Encoder(k,ct,[truth],pin=wk)
with Solver(name='cd195',bootstrap_with=e.cnf.clauses) as s:
 assert s.solve(); kk,rr=e.decode(s.get_model());assert canonical(rr)==canonical(w['plaintext']) and replay(kk,rr)==ct
out={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'ordered_factor_pairs':len(pairs)**2,'distinct_products':len(products),'productive_action_domain_sizes':menus,'production_wrong_witness_sat':True,'naming_equivalence':True,'corrupt_order_update_emission_detected':True,'finalizer_missing_invalid_timeout_false_zero_detected':True}
(HERE/'MECHANICAL.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
# Deliberately false zero with a self-consistent digest and a proof of an unrelated contradiction.
fake=HERE/'generated'/'false_zero.cnf';fake.write_text('p cnf 1 2\n1 0\n-1 0\n');proof=HERE/'generated'/'false_zero.proof';proof.write_text('0\n')
receipt={'status':'UNSAT','cnf_sha256':hashlib.sha256(fake.read_bytes()).hexdigest()}
assert validate(c,receipt,fake,proof)['status']=='INVALID'
out['finalizer_false_zero_with_valid_unrelated_proof_detected']=True
(HERE/'MECHANICAL.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
# Rehearse the exact production exporter and finalizer on a complete tiny zero.
tiny={'key':{'n':3,'a':2,'m':2,'deck':[0,1,2],'S':[1,2,0],'read':[0,1]},'ciphertext':[[0,1],[0,1]],'truth':[[0,0],[0,0]]}
enc=Encoder(tiny['key'],tiny['ciphertext'],[tiny['truth']]);cnf=HERE/'generated'/'tiny_finalizer.cnf';pins=enc.export(cnf)
with Solver(name='cd195',bootstrap_with=enc.cnf.clauses,with_proof=True) as solver:
 assert not solver.solve();lines=solver.get_proof()+['0']
proof=HERE/'generated'/'tiny_finalizer.proof';proof.write_text('\n'.join(lines)+'\n')
assert validate(tiny,{'status':'UNSAT','cnf_sha256':pins['sha256']},cnf,proof)['status']=='CERTIFIED_ZERO'
proof.write_text('0\nBAD\n');assert validate(tiny,{'status':'UNSAT','cnf_sha256':pins['sha256']},cnf,proof)['status']=='UNSAT_UNVERIFIED'
out['production_export_checker_finalizer_rehearsal']=True
(HERE/'MECHANICAL.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
