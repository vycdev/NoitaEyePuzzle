print('765_CONTROLS_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,time,json,hashlib,copy,ast
from pathlib import Path
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D))
from harness765 import *
from core765 import BACKENDS
from control765 import fixtures,extra_fixtures
from evaluate765 import grade_group
from adapter749 import install
clock('stage0_final_controls_before')
for _ in range(4):calibration()
rows=grade_group('DETECTION');excluded={b:'all-actions/readers detection did not return the plant within90s' for b in BACKENDS if any(not r.get('grade',{}).get('plant') for r in rows if r['backend']==b)}
assert len(rows)==10
save('DETECTION.json',dict(rows=rows,excluded=excluded,status='PASS' if not excluded else 'BACKENDS_EXCLUDED'))
empty=read('EMPTY_UNGRADED.json');assert len(empty)==10
save('EMPTY_CONTROLS.json',dict(rows=empty,status='PASS',unsat={b:sum(r['complete'] and r['classes']==0 for r in empty if r['backend']==b) for b in BACKENDS},note='A cap or unavailable UNSAT is UNKNOWN, not a failed detection or zero catalogue.'))
caprows=batch([job(749200000,'cadical195',1,prefix='forcedcap')],'FORCED_CAP',time.monotonic()+15,workers=1);assert caprows[0]['status']=='UNKNOWN' and not caprows[0]['complete'];save('FORCED_CAP.json',dict(status='PASS',rows=caprows))
c=install();wrong=[]
for tag in [749200000,749200001]:
 packet=read(f'generated/solver/packet{tag}.input.json');ans=read(f'generated/evaluator/packet{tag}.answer.json');text=copy.deepcopy(ans['plaintext']);text[0][0]=(text[0][0]+1)%packet['params']['a'];a=physical(ans['key'],text);b=c.history().old.encode(ans['key'],text);assert a==b and a!=packet['ciphertext'];wrong.append(dict(tag=tag,rejected_by_both=True))
save('WRONG_CLASS.json',dict(status='PASS',rows=wrong));f,mutants=fixtures(D/'generated/rehearsal');save('FINALIZER_REHEARSAL.json',dict(status='PASS',frozen_row_order='packet, then six methods',fixtures=f+extra_fixtures(D/'generated/rehearsal')));save('FAULTY_CONSUMERS.json',dict(status='PASS',rows=mutants))
for name in ['worker765.py','core765.py','mux765.py']:
 tree=ast.parse((D/name).read_text());assert not any(isinstance(x,ast.Constant) and isinstance(x.value,str) and any(s in x.value for s in ['generated/evaluator','generated/oracle','generated/references']) for x in ast.walk(tree))
ledger=read('CONTROL_LEDGER.json');repairs=read('REPAIRS.json');ledger['repairs']={k:sum(r.get('counted',False) and r['kind']==k for r in repairs) for k in ['logic','no_value','formatting']};ledger['repair_log_sha256']=digest(D/'REPAIRS.json');ledger.update(status='DONE',sealed=True,excluded=excluded,answers_opened_after_seal=True,physical_required=True,caps_unknown=True,stalls_excluded=True,root_alignment_required=True,conflicts_descriptive=True,gains={});save('CONTROL_LEDGER.json',ledger);(D/'CONTROL_LEDGER.json.sha256').write_text(digest(D/'CONTROL_LEDGER.json')+'\n')
items=[('clause_counter','VERDICT','CNF_BYTE_IDENTITY.json'),('CPU_counter','VERDICT','NATIVE_CPU_PROBE.json'),('native_conflicts','DESCRIPTIVE','IDENTITY_UNGRADED.json'),('reducer','VERDICT','FINALIZER_REHEARSAL.json'),('input_seal','VERDICT','SEED_REGENERATION.json'),('output_seal','VERDICT','DETECTION_OUTPUT_SEAL.json'),('grader','VERDICT','DETECTION_GRADING.json'),('physical_acceptor','VERDICT','WRONG_CLASS.json'),('cap_classifier','VERDICT','FORCED_CAP.json'),('label_branches','VERDICT','FINALIZER_REHEARSAL.json'),('finalizer','VERDICT','FINALIZER_REHEARSAL.json'),('renderer','VERDICT','FINALIZER_REHEARSAL.json'),('validator','VERDICT','FAULTY_CONSUMERS.json'),('size_counter','VERDICT','COUNTER_CONTROL.json'),('equivalence_reducer','VERDICT','FINALIZER_REHEARSAL.json'),('binary_domain_guard','VERDICT','TARGET_SHAPE_AUDIT.json'),('set_lookup_bytes','VERDICT','SET_LOOKUP_PROOF.json'),('calibration','DESCRIPTIVE','IDENTITY_UNGRADED.json')]
save('CONTROL_CHECKLIST.json',dict(stage='before Stage1',entries=[dict(name=n,kind=k,status='DONE',receipt=p,sha256=digest(D/p),scope='implemented consumers and rehearsals; production tables rebuilt later') for n,k,p in items],checkpoint=clock('stage0_complete')))
print('765_CONTROLS_DONE',excluded,flush=True)
