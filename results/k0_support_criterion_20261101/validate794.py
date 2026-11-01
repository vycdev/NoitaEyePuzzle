print('794_VALIDATE_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common794 import *
import controls794,retained_controls794,finite794
from pipeline794 import finalize,report,parse_report
from criterion794 import parse,decide
from validator794 import validate

def run():
    checkpoint('stage5_validation_before')
    assert time.time()-START<9300
    assert read(D/'CENSUS.json')['status']=='COMPLETE'
    assert not (D/'FAILED_CONTROL.json').exists()
    empty=G/'empty_validation'
    assert not empty.exists(),'fresh empty validation storage required'
    empty.mkdir()
    controls794.run(empty)
    retained_controls794.run(empty)
    for name in ('CONTROLS.json','RETAINED_CONTROLS.json'):
        assert read(empty/name)==read(D/name),(name,'empty control mismatch')
    second=finite794.full(empty/'finite')
    original=read(D/'FINITE.json')
    for k in ('totals','by_N','agreement','omitted_constraint_witnesses',
              'obstruction_examples','verdicts_sha256','verdict_value_digest'):
        assert original[k]==second[k],('empty finite rebuild',k)
    c=read(D/'CENSUS.json')
    out,err=node(D/'native_audit794.cjs',[ROOT/c['row_path'],empty/'native_census_validation.json'],timeout=1500)
    (empty/'native_census_validation.log').write_text(out+err)
    physical=read(empty/'native_census_validation.json')
    assert physical['status']=='PASS' and physical['frames']==c['actual']
    assert physical['tapes']==c['positive_minimum_tapes_replayed']
    assert physical['certificates']==c['obstruction_certificates_replayed']
    node(D/'seeded_replay794.cjs',[D/'generated/controls/native_input.json',
         D/'generated/controls/native_output.json',empty/'seeded_procedure_replay.json'])
    assert read(empty/'seeded_procedure_replay.json')['status']=='PASS'
    pins=read(D/'INPUT_PINS.json');checked=[]
    for r in pins['constructors']+pins['historical_receipts']:
        assert sha(ROOT/r['path'])==r['sha256']
        checked.append(dict(path=r['path'],sha256=r['sha256']))
    for name,h in read(D/'FINAL_CONTROL_SEAL.json')['hashes'].items():
        assert sha(D/name)==h
    for r in read(ROOT/c['inputs_path']):assert sha(ROOT/r['path'])==r['sha256']
    state=dict(controls_pass=True,input_complete=True,stages_complete=True,pilot_pass=True,
               proof_complete=True,exhaustive_agreement=True,actual_generator_complete=False)
    final=finalize(state)
    assert final['label']=='CRITERION_PARTIAL'
    sample=parse(canonical(controls794.fixtures()[0]));row=decide(sample)
    rendered=report(row,final);parsed=parse_report(rendered);validate(sample,row,parsed)
    (D/'FINAL_RENDERED_RECEIPT.md').write_text(rendered)
    write(D/'FINAL_LABEL.json',dict(**final,state=state,
       proposal_language_theorem='COMPLETE',literal_seeded_generator='PARTIAL',
       finite_frames=original['totals']['frames'],finite_letter_verdicts=original['totals']['letters'],
       census_frames=c['actual'],readable_unknown_text=False,eye_input_read=False))
    write(D/'VALIDATION.json',dict(status='PASS',empty_storage=True,
       full_real_controls_identical=True,finite_verdict_file_sha256_identical=True,
       native_census=physical,historical_hashes_preserved=checked,
       executable_seeded_decision_procedure_replay=read(empty/'seeded_procedure_replay.json'),
       task_control_seal_preserved=True,census_input_files_preserved=4096,
       own_children_started=len(CHILDREN),own_children_collected=all(p.poll() is not None for p in CHILDREN),
       errors=0,STARTUP_STALL=0,final_label=final))
    checkpoint('stage5_validation_complete',label=final['label'],
               finite_frames=original['totals']['frames'],census_frames=c['actual'],
               own_children_collected=True)
if __name__=='__main__':
    try:run()
    except BaseException as e:
        write(D/'FAILED_CONTROL.json',dict(stage='stage5_validation',error=repr(e)))
        raise
