"""Compare saved artifacts only; never load original Eye or source-book data."""
import hashlib
import itertools
import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
EXPECTED = 'f53291ab7cb87338f99a9e7c7e53cb1f5b05b6c41fa726fe187287cc8c90d8aa'
ARTIFACTS = [
    'results/terminal_padding_root_v1/screen.py',
    'results/terminal_padding_root_v1/ACTUAL_STARTED.json',
    'results/terminal_padding_root_v1/ACTUAL_EXECUTION.json',
    'results/terminal_padding_root_v1/ACTUAL_RESULT.json',
    'results/terminal_padding_root_v1/CONTROLS_RESULT.json',
    'results/terminal_padding_independent_v1/checker.py',
    'results/terminal_padding_independent_v1/STARTED_actual.json',
    'results/terminal_padding_independent_v1/EXECUTION_actual.json',
    'results/terminal_padding_independent_v1/ACTUAL_RESULT.json',
    'results/terminal_padding_independent_v1/COMPLETION_actual.json',
    'results/terminal_padding_independent_v1/AUDIT_NOTE.json',
    'results/variable_unit_joint_motif_v1/joint_motif_gate.py',
    'results/variable_unit_joint_motif_audit_v1/COMPLETION.json',
    'results/variable_unit_joint_motif_v2/joint_motif_gate.py',
    'results/variable_unit_joint_motif_v2/EXECUTION_3.py',
    'results/variable_unit_joint_motif_v2/STARTED_RETRY_2.json',
    'results/variable_unit_joint_motif_v2/COMPLETION.json',
    'results/variable_unit_joint_motif_audit_v2/STARTED.json',
    'results/variable_unit_joint_motif_audit_v2/audit_driver.py',
    'results/variable_unit_joint_motif_audit_v2/EXECUTION.json',
    'results/variable_unit_joint_motif_audit_v2/COMPLETION.json',
    'results/breadth_followup_checkpoint_v1/STATIC_RESULT.json',
]

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def read(path):
    return json.loads((ROOT / path).read_text(encoding='utf-8-sig'))

def save(name, value):
    with (OUT / name).open('x', encoding='utf-8', newline='\n') as stream:
        json.dump(value, stream, indent=2)
        stream.write('\n')

def now():
    return datetime.now(timezone.utc).isoformat()

def run():
    pins = {p: sha(ROOT / p) for p in ARTIFACTS}
    save('REVIEW_STARTED.json', {'utc': now(), 'review_source_sha256': sha(Path(__file__)),
        'artifact_sha256': pins, 'menu': 'Compare all 90 unique cases and 360 endpoints; verify saved input/source identities, finite controls, corrected motif oracle/cache receipts and narrow scope. No new data or solver execution.'})
    save('REVIEW_EXECUTION.json', {'utc': now()})
    rootbase = 'results/terminal_padding_root_v1/'
    peerbase = 'results/terminal_padding_independent_v1/'
    rs, ps = read(rootbase+'ACTUAL_STARTED.json'), read(peerbase+'STARTED_actual.json')
    rr, pr = read(rootbase+'ACTUAL_RESULT.json'), read(peerbase+'ACTUAL_RESULT.json')
    pc, note = read(peerbase+'COMPLETION_actual.json'), read(peerbase+'AUDIT_NOTE.json')
    assert rs['source_sha256'] == pins[rootbase+'screen.py']
    assert ps['source_sha256'] == pc['source_sha256'] == note['checker_source_sha256'] == pins[peerbase+'checker.py']
    assert rs['expected_input_sha256'] == ps['input_expected_sha256_parsed_from_brief'] == EXPECTED
    assert rr['input_sha256'] == pc['expected_and_observed_input_sha256'] == note['actual_input_sha256'] == EXPECTED
    assert pr['source_sha256'] == EXPECTED  # Preserved misnamed input-digest field.
    controls = read(rootbase+'CONTROLS_RESULT.json')
    assert controls['status'] == 'PASS' and controls['endpoint_cases'] == 750
    assert [(x['settings_compared'], x['survivors']) for x in controls['menu_fixtures']] == [(90,6),(90,0)]
    modes = [('omit','forward'),('omit','reverse'),('include','forward')]
    menu = {(f,p,m,d) for f in range(5) for p in itertools.permutations(range(3)) for m,d in modes}
    left, right = {}, {}
    for row in rr['cases']:
        key = (row['filler'],tuple(row['perm']),row['marker'],row['direction'])
        assert key not in left
        endpoints = tuple((e['body'],e['endpoint']) for e in row['odd_body_endpoints'])
        assert all(e['matches'] == (e['endpoint'] == row['filler']) for e in row['odd_body_endpoints'])
        left[key] = (row['compatible'], endpoints)
    names = {'omit_marker':'omit','include_one_initial_marker':'include'}
    for row in pr['cases']:
        key = (row['filler'],tuple(row['perm']),names[row['marker_policy']],row['direction'])
        assert key not in right and row['verdict'] in ('PASS','FAIL')
        endpoints = tuple((e['body'],e['endpoint_digit']) for e in row['endpoints'])
        assert [e[0] for e in endpoints] == row['odd_count_bodies']
        right[key] = (row['verdict'] == 'PASS', endpoints)
    assert set(left) == set(right) == menu and left == right
    assert sum(len(v[1]) for v in left.values()) == 360
    for key, (verdict, endpoints) in left.items():
        assert len(endpoints) == 4 and verdict == all(e[1] == key[0] for e in endpoints)
        expected_names = ['east2','west2','west3','west4'] if key[2] == 'omit' else ['east1','west1','east3','east4']
        assert [e[0] for e in endpoints] == expected_names
    passes = Counter((k[2],k[3]) for k,v in left.items() if v[0])
    assert [passes[mode] for mode in modes] == [0,6,0]
    assert rr['all_first_body_labels_equal'] is True

    old = read('results/variable_unit_joint_motif_audit_v1/COMPLETION.json')
    base = 'results/variable_unit_joint_motif_v2/'
    start, result = read(base+'STARTED_RETRY_2.json'), read(base+'COMPLETION.json')
    assert old['source_sha256_verified_before_import'] == pins['results/variable_unit_joint_motif_v1/joint_motif_gate.py']
    assert old['status'] == 'PASS_WITH_BUG'
    assert start['source_sha256'] == pins[base+'joint_motif_gate.py']
    assert start['execution']['driver_sha256'] == pins[base+'EXECUTION_3.py']
    assert result['status'] == 'PASS' and result['tiny_literal_comparisons'] == 69704
    trials = result['large_positive_trials']
    assert len(trials) == 6 and all(t['planted_prefix_passed'] for t in trials)
    assert all(t['event_count'] == 868 and t['label_count'] == 28 for t in trials)
    incremental = sum(t['wrong_shared_map_assigned_unary_capacity_all_bodies'] and not t['wrong_shared_map_joint_motif_accepted'] for t in trials)
    assert incremental == 0
    cache = result['invalid_irrelevant_key_cache_controls']
    assert cache['valid_then_invalid'] == [True,False] and cache['invalid_then_valid'] == [False,True]
    assert cache['constructor_validation_cases'] == 5
    audit = read('results/variable_unit_joint_motif_audit_v2/COMPLETION.json')
    assert audit['status'] == 'PASS' and audit['oracle_comparisons'] == 69936 and audit['oracle_mismatches'] == 0
    assert audit['source_sha256_verified_before_import'] == pins[base+'joint_motif_gate.py']
    ab = 'results/variable_unit_joint_motif_audit_v2/'
    ast, ar = read(ab+'STARTED.json'), read(ab+'EXECUTION.json')
    assert ast['audit_source']['sha256'] == pins[ab+'audit_driver.py']
    assert ast['producer_source']['sha256'] == ar['pinned_source_sha256'] == pins[base+'joint_motif_gate.py']
    assert ar['status'] == 'PASS' and ar['python_optimize'] == 0
    assert ar['oracle_comparisons'] == 69936 and ar['oracle_mismatches'] == []
    assert ar['cache_orders']['valid_then_malformed_irrelevant'] == [True,False]
    assert ar['cache_orders']['malformed_irrelevant_then_valid'] == [False,True]
    assert ar['cache_orders']['valid_irrelevant_then_relevant_change_then_restore'] == [True,False,True]
    assert ar['schema_rejections']['cases'] == 8 and ar['schema_rejections']['all_value_error']
    static = read('results/breadth_followup_checkpoint_v1/STATIC_RESULT.json')
    assert static['status'] == 'PASS_SCOPED_STATIC_GATES'
    save('REVIEW_RESULT.json', {'status': 'PASS_SCOPED_REVIEW', 'utc': now(),
        'previous_goal_turn': 'PROGRESS', 'goal': 'ACTIVE_UNSOLVED',
        'endpoint_comparison': {'unique_cases':90,'endpoint_records':360,'differences':0,
            'modes':[{'marker':m,'direction':d,'settings':30,'passes':passes[m,d]} for m,d in modes],
            'unavailable':'reverse with included initial markers; values absent',
            'interpretation':'Sixty forward settings excluded for this exact post-transposition common-filler convention. Six reverse settings match automatically because first body labels are shared. No plaintext/key evidence.'},
        'metadata_limits': [note['note'],note['validation_scope'],note['hash_order']],
        'motif_review': {'producer_oracle_comparisons':69704,'independent_oracle_comparisons':69936,
            'mismatches':0,'positive_plants':6,'events_per_plant':868,'labels_per_plant':28,
            'old_cache_bug_preserved':True,'corrected_call_orders_verified':True,
            'incremental_rejections_over_assigned_unary_in_six_wrong_maps':incremental,
            'interpretation':'A strict necessary local predicate exists; no practical whole-source speedup demonstrated. No solver integration or actual rerun.'},
        'static_gates': {'direct_runic_packing':'24 emissions cannot cover documented83, even after720 common invertible transforms. Only the declared fixed3x8 triple packing is closed.',
            'carry':'First-eight prefix parity cannot exclude a complete all-nine carried stream.',
            'source':'MENOTA HB4 chapter18.3.13 documents row/rank cipher runes; proposed Eye packing is separate.'},
        'new_actual_input_access':False,'eye_solution':False,
        'artifact_pins':'REVIEW_STARTED.json'})
    print(json.dumps({'status':'PASS_SCOPED_REVIEW','cases':90,'endpoints':360,'eye_solution':False}))

if __name__ == '__main__':
    run()
