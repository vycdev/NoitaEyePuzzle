"""Match the independent post-selection audit to the frozen root evaluation."""
import hashlib
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
OUT=Path(__file__).resolve().parent
AUDIT=ROOT/'results/recency_recovery_audit_v1'
sha=lambda raw:hashlib.sha256(raw).hexdigest()
peer=json.loads((AUDIT/'TRUTH_AUDIT_RESULT.json').read_bytes())
pins=json.loads((AUDIT/'TRUTH_AUDIT_V2_INPUT_PINS.json').read_bytes())
assert peer['pins_sha256']==sha((AUDIT/'TRUTH_AUDIT_V2_INPUT_PINS.json').read_bytes())
assert peer['source_sha256']==sha((AUDIT/'audit_truth_v2.py').read_bytes())
for group in ('inputs','sources'):
    for entry in pins[group].values():assert sha((ROOT/entry['path']).read_bytes())==entry['sha256']
first=json.loads((AUDIT/'TRUTH_AUDIT_ATTEMPT_01_STARTED.json').read_bytes())
assert first['source_sha256']==sha((AUDIT/'audit_truth.py').read_bytes())
assert peer['selection_checks_all_pass'] and peer['selection_unchanged']
root=json.loads((ROOT/'results/recency_language_trial_v1/EVALUATION_RESULT.json').read_bytes())
compared=0
for a,b in zip(peer['cases'],root['cases']):
    assert a['case_id']==b['case_id']
    assert abs(a['baseline_objective_gap_to_true_key']+b['baseline_selected']['score_gap_to_known_key'])<1e-8
    roots=b['constrained_runs']+[b['baseline_selected']]
    for x,y in zip(a['runs'],roots):
        accuracy=x['truth_accuracy']
        assert accuracy['position_matches']==y['character_matches']
        assert accuracy['key_matches']==y['exact_key_entries']
        assert accuracy['exact_body_count']==y['exact_bodies']
        assert [v['matches'] for v in accuracy['per_body']]==y['per_body_character_matches']
        assert x['physically_legal']==y['physically_legal']
        compared+=1
result={'status':'PASS','independent_accuracy_rows':compared,
        'result_sha256':sha((AUDIT/'TRUTH_AUDIT_RESULT.json').read_bytes()),
        'all_source_and_input_pins_match':True,'unchanged_selection':True,
        'baseline_wrong_key_score_advantages':[c['baseline_objective_gap_to_true_key'] for c in peer['cases']],
        'provenance':['The first truth-audit attempt failed on a case_id schema assumption. Its exact pinned source is preserved; the separate v2 audit completed.',
                      'Peer audit pins were saved before truth JSON parsing; they hash the public truth file beforehand. This is a post-selection audit, not a blind experiment. Root solver selection and baseline runs were already frozen before known-answer evaluation.'],
        'new_eye_input_access':False}
with (OUT/'TRUTH_REVIEW_CONFIRMATION.json').open('x',encoding='utf-8',newline='\n') as f:
    json.dump(result,f,indent=2);f.write('\n')
print(json.dumps(result))
