import sys; print('STEP808_METADATA_STARTED', flush=True); import faulthandler; faulthandler.enable()
import datetime, hashlib, json, signal
from pathlib import Path
signal.alarm(0)
signal.setitimer(signal.ITIMER_REAL, 0)
D = Path(__file__).resolve().parent
R = Path('/Users/vycdev/code/NoitaEyePuzzle-lane3/results')
paths = [R/'interval_incidence_validator_20261101'/x for x in ('DOMAIN_FREEZE.json','INPUT_ALLOWLIST.json')]+[R/'indexed_residual_verifier_20261101'/x for x in ('DOMAIN_FREEZE.json','INPUT_ALLOWLIST.json')]
def pin(p):
    raw = p.read_bytes()
    return dict(path=str(p), bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def checkpoint(stage):
    with (D/'CHECKPOINTS.jsonl').open('a') as f:
        f.write(json.dumps(dict(stage=stage,utc=datetime.datetime.now(datetime.timezone.utc).isoformat()), sort_keys=True)+'\n')
checkpoint('before_metadata_gate')
objects = [json.loads(p.read_text()) for p in paths]
d804, a804, d807, a807 = objects
# Inspect every metadata field recursively, never dereference code/output pins.
leaves=[]
def walk(value, prefix=''):
    if isinstance(value, dict):
        for key, child in value.items(): walk(child, prefix+'/'+key)
    elif isinstance(value, list):
        for key, child in enumerate(value): walk(child, prefix+'/'+str(key))
    else: leaves.append((prefix,value))
for p, obj in zip(paths,objects): walk(obj,str(p))
recipe_fields=[(k,v) for k,v in leaves if any(x in k.lower() for x in ('adversarial','recipe'))]
# Native/scaling pin paths are checked by file metadata only; supplied observations
# are NOT opened, hashed, reconstructed or replaced after the domain stop.
native=a807['native_pins']; scaling=a807['scaling_pins']
assert len(native)==16 and len(scaling)==12
availability=[]
for p in native+scaling:
    q=Path(p['path'])
    availability.append(dict(path=str(q), exists=q.is_file(), expected_bytes=p['bytes'], observed_bytes=q.stat().st_size if q.is_file() else None, content_read=False, hash_checked=False))
# There are no adversarial input pins in either allowlist. Code pins alone do
# not encode a recipe in the permitted pre-outcome metadata.
adversarial_pins=[(k,v) for k,v in leaves if 'adversarial' in k.lower() and ('sha256' in k.lower() or k.endswith('/path'))]
assert not adversarial_pins
assert d807['adversarial_cases']==16
assert d807['adversarial_m']==[48,192]
assert d807['adversarial_settings']==[[24,0],[24,3]]
assert d807['settings']==[[1,0],[1,1],[2,0],[2,1],[3,0],[3,1]]
assert d807['body_lengths']==list(range(6)) and d807['alphabet']=='AB'
assert (sum(2**n for n in d807['body_lengths']))**2 * len(d807['settings'])==23814
seal=dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(), type='DESIGN_AND_GATE_ONLY_NOT_IMPLEMENTATION_OR_OUTPUT_SEAL', files=[pin(D/x) for x in ('ACCESS_RECORD.md','INDEPENDENT_CONTRACT.md','runtime808.py','interrupt808.py','metadata808.py','boot754.py')], scientific_outcome_access=False)
(D/'DESIGN_SEAL.json').write_text(json.dumps(seal,sort_keys=True,indent=2)+'\n')
receipt=dict(label='INPUT_LIMITED/INCOMPLETE', secondary='PROOF_PARTIAL', blocker='Permitted metadata specifies adversarial count/sizes/settings but no16 recipes or frozen input pins. The task forbids inventing replacements or reading historical scientific code before independent output sealing and empty rebuild.', metadata_pins=[pin(p) for p in paths], metadata_top_level_keys={str(p):sorted(o) for p,o in zip(paths,objects)}, adversarial_metadata_leaves=recipe_fields, adversarial_input_pins=adversarial_pins, supplied_file_metadata=availability, supplied_native=16, supplied_scaling=12, prescribed_adversarial=16, fully_specified_adversarial=0, prescribed_binary_evaluations=23814, performed_binary_evaluations=0, evaluated_supplied_cases=0, evaluated_adversarial_cases=0, pilot='NOT_RUN_INPUT_LIMITED', main='NOT_RUN_INPUT_LIMITED', independent_empty_rebuild='NOT_RUN_INPUT_LIMITED', historical_scientific_access=False, domain_replacement=False, exact_certification=False)
(D/'INPUT_GATE.json').write_text(json.dumps(receipt,sort_keys=True,indent=2)+'\n')
checkpoint('after_metadata_gate_STOP_NO_PILOT_MAIN')
print(json.dumps({k:receipt[k] for k in ('label','secondary','supplied_native','supplied_scaling','prescribed_adversarial','fully_specified_adversarial','prescribed_binary_evaluations','performed_binary_evaluations')}),flush=True)
