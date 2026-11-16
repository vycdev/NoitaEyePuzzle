"""Additive JSON-boundary correction to the sealed LAWPLACE2 replay auditor."""
from lp1331_common import *

def run():
    clock('audit_serialization_correction_before')
    p = verify()
    witness_path = G/'packets/cal_en_L1249_0.json'
    stored = read(witness_path)
    regenerated = plant('en','L1249',stored['seed'],0,read(R/'SOURCES.json')['spent_books'])
    assert stored!=regenerated
    assert isinstance(stored['U'][0],list) and isinstance(regenerated['U'][0],tuple)
    assert json.loads(json.dumps(regenerated))==stored
    path = ROOT/'scripts/lp1331_run.py'
    tree = ast.parse(path.read_text())
    fn = next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='audit')
    changes = 0
    for node in ast.walk(fn):
        if isinstance(node,ast.Assert) and ast.unparse(node.test)=='regenerated == packet':
            node.test = ast.parse('json.loads(json.dumps(regenerated)) == packet',mode='eval').body
            changes += 1
    assert changes==1
    dump('AUDIT_CORRECTION',dict(utc=utc(),initial_failure='audit() assert regenerated==packet at lp1331_run.py:264; Python tuple rows differ from JSON list rows.',
        witness=pin(witness_path),differing_top_level_fields=[k for k in stored if stored[k]!=regenerated[k]],
        stored_row_type=type(stored['U'][0]).__name__,generated_row_type=type(regenerated['U'][0]).__name__,
        full_packet_JSON_normalized_equal=True,patch='Only audit seed-replay comparison normalizes generated packet through JSON, as1329 auditor already did.',
        AST_comparisons_changed=changes,original_frozen_code_untouched=pin(path),
        audit_wrapper=pin(Path(__file__)),no_rule_packet_interval_grade_or_gate_change=True,
        no_new_pilot_or_calibration_packets=True,raw_eye_reads=0))
    ns = globals().copy()
    exec(compile(ast.fix_missing_locations(ast.Module(body=[fn],type_ignores=[])),str(path),'exec'),ns)
    ns['audit']()
    result = read(R/'AUDIT.json')
    result['serialization_correction'] = pin(R/'AUDIT_CORRECTION.json')
    dump('AUDIT',result)
    clock('audit_serialization_correction_checkpoint',status='PASS')

if __name__=='__main__':
    run()
