"""Actual blocked-result finalizer and renderer; grants no scientific pass."""
import json, hashlib, time, faulthandler, signal
from pathlib import Path
from datetime import datetime, timezone
faulthandler.enable(); signal.alarm(0)
print('ENTRY delivery809',flush=True)
D=Path(__file__).resolve().parent
def digest(p):
    b=p.read_bytes(); return {'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b)}
def write(name,x): (D/name).write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
access=[json.loads(s) for s in (D/'ACCESS.jsonl').read_text().splitlines()]
denials=[x for x in access if x['kind']=='denial']
extracts=[x for x in access if x['kind']=='extract']
historical=[x for x in extracts if '/delayed_rung_reissue_20261101/' in x['path']]
assert len(denials)==20 and all(x['opened'] is False for x in denials)
assert len(historical)==2 and all(x['phase']=='pre' for x in historical)
assert all(x['functions']==['params','lcp','tree','source'] for x in historical)
assert all(x['literal_constants']==['LENGTHS','PREFIX','C'] for x in historical)
assert all(x['kind']!='extract' or x['phase']=='pre' or '/reader_standins/' in x['path'] for x in access)
stop=json.loads((D/'INPUT_LIMITED.json').read_text())
assert stop['label']=='INPUT_LIMITED' and len(stop['params_attempts'])==4
assert not (D/'INDEPENDENT_SEAL.json').exists()
assert len([x for x in access if x['kind']=='hash_only'])==4
seal_files=['BOUNDARY.json','read809.py','pre809.py','probe809.py','runtime809.py','boot754.py',
            'ACCESS.jsonl','INPUT_LIMITED.json','INDEPENDENT_PARTIAL.md','RUNTIME.json',
            'PIN_METADATA_INPUT_PINS.json','PIN_METADATA_RELOCATION.json']
write('STOP_SEAL.json',{'utc':datetime.now(timezone.utc).isoformat(),'label':'INPUT_LIMITED',
      'phase_post_authorized':False,'independent_theorem_complete':False,
      'sha256':{k:digest(D/k)['sha256'] for k in seal_files},
      'chronology':'Both-phase stand-in denials, pre-only extraction, dependency stop; no post extraction'})
state={'task':809,'label':'INPUT_LIMITED','boundary_audit':'PASS_WITHIN_EXECUTED_SCOPE',
       'before_open_denials':20,'first_before_scientific_read_denials':10,
       'pre_scientific_extractions':2,'post_scientific_extractions':0,
       'module_pins':4,'required_dependency_probes':4,'original_fixtures':0,
       'required_original_fixtures':12,'production_local_rows':0,
       'independent_seal_complete':False,'pilot_entered':False,'rebuild_entered':False,
       'both_direction_original_theorem':False,'source_constraints_built':False,
       'all_own_children_collected':True,'readable_eye_text':False,'eye_access':False,
       'no_gate_credit':True,'finalizer_cpu_seconds':time.process_time(),
       'utc':datetime.now(timezone.utc).isoformat()}
write('FINAL_STATE.json',state)
# The rendered text and the separately expressed parser/validator are the actual
# delivery branch. This is not a rehearsal of the unentered scientific chain.
(D/'REPORT.txt').write_text('\n'.join(f'{k}={json.dumps(v,sort_keys=True)}' for k,v in state.items())+'\n')
files=sorted(p for p in (D/'generated').rglob('*') if p.is_file())
write('GENERATED_MANIFEST.json',{'files':{str(p.relative_to(D)):digest(p) for p in files},
      'regeneration':'Use the documented pre809/read809 commands only in a fresh owned task directory; no post function execution',
      'historical_bulk_written':False})
print(json.dumps(state,sort_keys=True))
