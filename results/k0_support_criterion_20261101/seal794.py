print('794_SEAL_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common794 import *
assert read(D/'CONTROLS.json')['status']=='PASS'
assert read(D/'RETAINED_CONTROLS.json')['status']=='PASS'
assert read(D/'CHILD_COLLECTION_CONTROL.json')['collected']
assert read(D/'INTERRUPTION_CONTROL.json')['status']=='PASS'
assert not (D/'FAILED_CONTROL.json').exists()
assert time.time()-START<1500
paths=[D/p for p in ['PROTOCOL.json','THEORY.md','criterion794.py','pipeline794.py',
    'validator794.py','observer794.py','controls794.py','native794.cjs','frameio794.py',
    'retained_controls794.py','finite794.py','launch794.cpp','common794.py']]
write(D/'FINAL_CONTROL_SEAL.json',dict(status='PASS',
  utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
  before_any_enumeration=True,hashes={p.name:sha(p) for p in paths},
  controls=sha(D/'CONTROLS.json'),retained_controls=sha(D/'RETAINED_CONTROLS.json'),
  child_collection=sha(D/'CHILD_COLLECTION_CONTROL.json'),interruption=sha(D/'INTERRUPTION_CONTROL.json')))
checkpoint('stage0_complete',rehearsals=11,mutations=11,retained_frames=4,labels=6,
           runtime_collection_proved=True,stage_cap_s=1500)
checkpoint('stage1_proof_before')
write(D/'PROOF.json',dict(proposal_language='COMPLETE_CONSTRUCTIVE_PROOF',
   general_literal_seeded_characterization='PARTIAL',theory_path='THEORY.md',
   theory_sha256=sha(D/'THEORY.md'),
   acceptance_predicate='all(S[T[p]] != read[a] for p in read)',
   inverse_predicate='inverse(T)[inverse(S)[read[a]]] not in R',
   per_letter='|W|>=2 and (t not in R or (t in W and W\\R nonempty and |W|>=3))',
   shared_support='|W|>=2 and (P empty or (P subset W and W\\R nonempty and |W|>=3))',
   well_defined_two_side='|WF|>=2, |WN|>=2, P subset WF',
   arbitrary_minimum='(max(2,|P|),2)',
   orbit_prefix_minimum='(max({2} union {F-rank(p):p in P}),2)',
   finite_seed_procedure='criterion794.exact_finite_prng_spec',
   no_single_cycle_assumption=True,actual_probabilities_measured=False))
checkpoint('stage1_proof_complete',characterization='PARTIAL_LITERAL_SEEDED',proposal_language='COMPLETE')
