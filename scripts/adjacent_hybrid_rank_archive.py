"""Archive-only stdlib replay for ONE completed capped hybrid83 calibration.

Read exactly this optional archive and its optional35 dependency. Archived
Python is parsed as AST only; it is never imported, compiled or executed.
Check frozen hashes, bindings, preparation/record/audit metadata and replay
only saved tiny complete keys with materialized decks. Do not enumerate keys,
re-run traversals, selectors, supports, cache controls, constructors or trials.
"""
from collections import deque
from pathlib import Path
import ast
import hashlib
import json

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT/'results/adjacent_hybrid_rank_attempt.json'
ARCHIVE_SHA = 'e9b3f4f66613b4970f3f4a7472d994c6689db0a64c883cc57bd82d24f155f287'
PRIOR = ROOT/'results/adjacent_global_seeded_attempts.json'
PRIOR_SHA = '35317c3c1a1942f7f576c60d4157a066ec7d4e4d3e344522c2c7fbb103b0856e'
BRIDGE_SHA = '13a69c116700fce9d5508c3f1311d1218fd5c3ffe3f7e8d14e2f8a9e4503b749'
OWNER = 'scratch/hybrid_future_rank_trial.py'
PRE = 'scratch/hybrid_future_rank_trial_preflight_recipe.json'
RECIPE = 'scratch/hybrid_future_rank_trial_recipe.json'
CONSTRUCTOR = 'scratch/hybrid_future_rank_trial_constructor.json'
PRECHECK = 'scratch/hybrid_future_rank_trial_independent_precheck.json'
POST = 'scratch/hybrid_future_rank_trial_postcheck.json'
POST_SOURCE = 'scratch/hybrid_future_rank_trial_postcheck.py'
POST_FREEZE = 'scratch/hybrid_future_rank_trial_postcheck_frozen.json'
STARTED = 'scratch/hybrid_future_rank_trial_started.json'
RESULT = 'scratch/hybrid_future_rank_trial_result.json'
ADMISSION = 'scratch/hybrid_future_rank_trial_root_admission.json'
TERMINAL = 'scratch/hybrid_future_rank_trial_root_terminal.json'
TINY = 'scratch/hybrid_future_rank.py'
TINY_RECIPE = 'scratch/hybrid_future_rank_recipe.json'
TINY_CONTROL = 'scratch/hybrid_future_rank_controls.json'
TINY_MANIFEST = 'scratch/hybrid_future_rank_manifest.json'
TINY_AUDIT = 'scratch/hybrid_future_rank_independent.json'
OLD_RECIPE = 'scratch/global_seeded_trial_recipe.json'
RECIPE_SHA = '8907c138dccf8089f453dd4f14e1edf272950fec1427ad0db0c259a0b8cf6c4f'
RESULT_SHA = '8bf0e8037123662d2c992e30c5a4008e58ab01c5fa9f510f3f9a52c7fd50cc28'
POST_SHA = 'e90d4fc2ba616375c770dd74e2e6cf831594ba12f3486e85ca9938639a5a5cba'
VARIANT = 'cached_global_joint_hybrid_future_rank'
TRAIN = ['east1','west1','east2','west2','east3','west3','east4','west4']
Q = [0]+list(range(33,59))
LOCAL_NAMES = ['scratch/future_rank_branch_design.md']+['scratch/'+name for name in [
    'hybrid_future_rank.md','hybrid_future_rank.py','hybrid_future_rank_controls.json',
    'hybrid_future_rank_independent.json','hybrid_future_rank_independent.py','hybrid_future_rank_manifest.json',
    'hybrid_future_rank_recipe.json','hybrid_future_rank_trial.md','hybrid_future_rank_trial.py',
    'hybrid_future_rank_trial_constructor.json','hybrid_future_rank_trial_independent_precheck.json',
    'hybrid_future_rank_trial_independent_precheck.py','hybrid_future_rank_trial_postcheck.json',
    'hybrid_future_rank_trial_postcheck.py','hybrid_future_rank_trial_postcheck_frozen.json',
    'hybrid_future_rank_trial_preflight_recipe.json','hybrid_future_rank_trial_recipe.json',
    'hybrid_future_rank_trial_result.json','hybrid_future_rank_trial_root_admission.json',
    'hybrid_future_rank_trial_root_terminal.json','hybrid_future_rank_trial_started.json']]
BRIDGE_NAMES = [
    'scratch/coupled_frontier_search.py','scripts/adjacent_lazy_lookahead.py','scripts/adjacent_lazy_decoder.py',
    'scripts/adjacent_rotation_bv.py','scripts/adjacent_rotation_search.py','scripts/affine_action_probe.py',
    'data/derived/messages.json','results/nonlinear_feedback.json',
    'scratch/coupled_frontier_search_independent_separation.py',
    'scratch/coupled_frontier_search_independent_separation.json']


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def digest(value):
    return sha(json.dumps(value,sort_keys=True,separators=(',',':')).encode())


def decode_members(members):
    decoded = {}
    for name,item in members.items():
        assert not Path(name).is_absolute() and '..' not in Path(name).parts
        assert name.startswith(('scratch/','scripts/','data/','results/','notes/'))
        assert set(item) == {'sha256','byte_length','utf8_exact_contents'}
        raw = item['utf8_exact_contents'].encode()
        assert sha(raw) == item['sha256'] and len(raw) == item['byte_length'],name
        suffix = Path(name).suffix
        assert suffix in ['.md','.json','.py']
        if suffix == '.py':
            ast.parse(raw,filename=name)  # syntax only
        if suffix == '.json':
            decoded[name] = json.loads(raw)
    return decoded


def check_bindings(bindings,members,hash_only):
    for name,value in bindings.items():
        expected = members[name]['sha256'] if name in members else hash_only[name]
        assert expected == value,name


def closure(members,owner,expected):
    lookup = {Path(name).stem:name for name in members if name.endswith('.py')}
    todo,seen = [owner],{}
    while todo:
        name = todo.pop()
        if name in seen:
            continue
        seen[name] = members[name]['sha256']
        for node in ast.walk(ast.parse(members[name]['utf8_exact_contents'])):
            modules = ([a.name.split('.')[0] for a in node.names] if isinstance(node,ast.Import)
                else [node.module.split('.')[0]] if isinstance(node,ast.ImportFrom) and node.module else [])
            todo.extend(lookup[m] for m in modules if m in lookup)
    assert len(seen) == expected
    return seen


def check_preparation(archive,prior,members,decoded,hash_only):
    recipe,pre,capture,peer = [decoded[n] for n in [RECIPE,PRE,CONSTRUCTOR,PRECHECK]]
    tiny,tiny_control,tiny_manifest,tiny_audit = [decoded[n] for n in [TINY_RECIPE,TINY_CONTROL,TINY_MANIFEST,TINY_AUDIT]]
    assert members[RECIPE]['sha256'] == RECIPE_SHA == archive['recipe_sha256']
    assert archive['owner_source_sha256'] == members[OWNER]['sha256']
    assert recipe['source_bindings'] == pre['source_bindings'] == peer['source_bindings'] == closure(members,OWNER,11)
    assert tiny['source_bindings'] == tiny_control['source_bindings'] == tiny_manifest['source_bindings'] == tiny_audit['source_bindings'] == closure(members,TINY,10)
    assert decoded[OLD_RECIPE]['source_bindings'] == closure(members,'scratch/global_seeded_trial.py',9)
    for section in ['source_bindings','evidence_bindings','public_source_input_hashes','protected_core_hashes']:
        assert recipe[section] == pre[section]
        check_bindings(recipe[section],members,hash_only)
    for item in [tiny,tiny_control,tiny_manifest]:
        check_bindings(item['source_bindings'],members,hash_only)
        check_bindings(item['evidence_bindings'],members,hash_only)
    assert recipe['preflight_sha256'] == members[PRE]['sha256']
    assert recipe['constructor_capture_sha256'] == members[CONSTRUCTOR]['sha256']
    assert tiny_control['recipe_sha256'] == tiny_manifest['recipe_sha256'] == tiny_audit['recipe_sha256'] == members[TINY_RECIPE]['sha256']
    assert tiny_manifest['controls_sha256'] == members[TINY_CONTROL]['sha256']
    assert tiny_manifest['source_sha256'] == members[TINY]['sha256']
    assert peer['status'].startswith('PASS') and peer['recipe_sha256'] == RECIPE_SHA
    assert peer['audit_source_sha256'] == members['scratch/hybrid_future_rank_trial_independent_precheck.py']['sha256']
    assert tiny_audit['status'].startswith('PASS') and tiny_audit['audit_source_sha256'] == members['scratch/hybrid_future_rank_independent.py']['sha256']
    check_bindings(peer['bindings'],members,hash_only)
    check_bindings(tiny_audit['bindings'],members,hash_only)
    assert peer['import_closure_files'] == 11 and peer['counts'] == [914,122,825,727,733,31,108,69]
    assert peer['static_descriptors_integrity_checked'] == 108
    assert peer['all_constructor_work_saved_zero'] is peer['strict_selector_copy_recurse_and_ready_filter_inherited_unchanged'] is True
    assert peer['owner_imports_or_suite_reruns'] is peer['N83_constructor_or_traversal_by_auditor'] is False
    setup = recipe['adapter_setup_proof']
    assert setup == pre['adapter_setup_proof'] == capture['adapter_setup_proof'] == peer['adapter_setup_proof_independently_AST_derived']
    assert setup['post_base_setup_AST_exact'] is True and setup['setup_statements'] == 7
    assert setup['adapter_overrides'] == ['__init__','run']
    assert setup['inherited_generic_methods'] == ['baseline_card','future_selector','future_child','recurse','ready_filter']
    old_input = decoded[OLD_RECIPE]['inference_input']
    expected = {**old_input,'variant':VARIANT}
    assert recipe['inference_input'] == expected and digest(expected) == recipe['inference_input_sha256']
    assert expected['size'] == 83 and expected['allowed_ranks'] == Q and expected['support_bound'] is None
    assert expected['node_limit'] == pre['node_limit'] == peer['same_total_node_cap'] == 100000
    assert expected['time_limit'] is pre['time_limit'] is peer['time_cap'] is None
    assert expected['solution_limit'] == pre['solution_limit'] == peer['solution_cap'] == 1
    assert expected['cache_limit'] == recipe['cache_limit'] == capture['cache_limit'] == peer['cache_limit'] == 4096
    assert expected['normalize_common_first'] is True
    assert expected['known_key'] is expected['numeric_plaintext'] is expected['ninth_ciphertext'] is None
    assert list(expected['training_ciphertext']) == recipe['training_message_names'] == TRAIN
    assert 'east5' not in expected['training_ciphertext']
    assert sum(map(len,expected['training_ciphertext'].values())) == recipe['training_events'] == 914
    assert sum(s['length'] for s in expected['training_specs']) == recipe['training_suffix_columns'] == 122
    assert all(s['reference'][0] in TRAIN and s['other'][0] in TRAIN for s in expected['training_specs'])
    assert recipe['seed'] == 8305102 and recipe['size'] == 83
    assert recipe['original_private_plant_sha256'] == decoded[OLD_RECIPE]['original_private_plant_sha256'] == 'bda936d30fdee27eda3d508c5e8942f49cf6792e4c37a6c7714d17661c0a7eab'
    assert recipe['withheld_names'] == ['east5'] and recipe['withheld_events'] == 113
    assert recipe['withheld_ciphertext_sha256'] == decoded[OLD_RECIPE]['withheld_ciphertext_sha256']
    assert recipe['structural_windows'] == capture['structural_windows'] == decoded[OLD_RECIPE]['structural_windows']
    assert len(recipe['structural_windows']) == 31 and digest(recipe['structural_windows']) == recipe['structural_windows_sha256']
    assert recipe['indexed_suffix_descriptors'] == capture['indexed_suffix_descriptors'] == 108
    assert sum(map(len,capture['indexed_descriptors'].values())) == 108
    assert sum(capture['static_suffix_length_histogram'].values()) == 108
    assert recipe['normalized_anchor'] == capture['normalized_anchor'] == 69
    assert recipe['training_trie_edges'] == capture['training_trie_edges'] == 825
    assert recipe['rank_classes'] == capture['rank_classes'] == 727
    assert recipe['two_gap_relations'] == capture['two_gap_relations'] == 733
    assert len(capture['classes']) == len(capture['node_depths']) == 826
    assert len(capture['class_nodes']) == len(capture['existing_incidents']) == 727
    assert recipe['constructor_all_work_zero'] is True and capture['logical_support_requests'] == 0
    assert all(type(v) is int and v == 0 for row in capture['all_constructor_work'].values() for v in row.values())
    assert capture['search_started'] is False and capture['no_constructor_called_run_settle_propagation_or_support'] is True
    assert capture['initial_state']['actual_used'] == 0
    assert recipe['selector_policy'] == tiny['selector'] and recipe['hybrid_schedule'] == tiny['schedule']
    assert tiny['selector']['ordering'] == ['mask_cardinality','-unique_class_nodes','-unique_existing_incident_factors','classID']
    assert tiny['selector']['decision'] == 'Only strict smaller-than retained tokens of unchanged baseline-selected card; tie returns card'
    assert tiny['selector']['eligible'] == 'Mask size>1; exclude exact normalized virtual first class and ALL current ready frontier classes; shared/unshared allowed'
    assert recipe['historical_tiny_production_future_rank_decisions'] == archive['historical_tiny_production_future_rank_decisions'] == tiny_control['future_rank_decision_nodes'] == 0
    assert recipe['historical_complete_recursive_rank_subtree_exercised'] is archive['historical_complete_recursive_rank_subtree_exercised'] is False
    assert recipe['N83_search_executed'] is recipe['actual_Eye_inference_executed'] is False
    assert recipe['no_tiny_or_old_calibration_rerun'] is True
    assert recipe['known_key_or_numeric_plaintext_supplied_to_inference'] is recipe['ninth_supplied_to_inference'] is False
    assert recipe['future_single_run_command'] == 'python -X utf8 scratch/hybrid_future_rank_trial.py --run-plant'
    assert recipe['required_independent_precheck'] == PRECHECK and recipe['required_postcheck_prefreeze'] == POST_FREEZE
    assert prior['calibration_recovery_gate_passed'] is False
    return recipe


def literal_decode(cipher,key):
    deck,ranks = deque(key),[]
    for card in cipher:
        rank = deck.index(card)
        ranks.append(rank)
        deck.rotate(-rank)
        first,second = deck.popleft(),deck.popleft()
        deck.appendleft(first)
        deck.appendleft(second)
    return ranks


def check_saved_literal_keys(decoded):
    """Validate saved completions only; no permutations/search/enumeration."""
    controls,audit = decoded[TINY_CONTROL],decoded[TINY_AUDIT]
    assert controls['status'].startswith('PASS')
    assert controls['all_complete_key_sets_equal_saved_baseline_and_literal_oracle'] is True
    assert controls['old_baseline_rerun'] is controls['N83_constructor_or_search_executed'] is controls['actual_Eye_inference_executed'] is False
    assert audit['literal_full_keys_independently_enumerated'] == 384
    assert audit['selector_contexts_independently_reconstructed'] == 52
    assert audit['global_support_captures_ordinary_set_reconstructed'] == 69
    assert len(audit['tiny_fixtures']) == 4
    assert [row['valid_keys'] for row in audit['tiny_fixtures']] == [3,4,1,3]
    assert all(row['reported_future_rank_decisions'] == 0 for row in audit['tiny_fixtures'])
    count = 0
    assert len(controls['tiny_traversals']) == 4
    for row in controls['tiny_traversals']:
        fixture,keys,inference = row['fixture'],row['literal_keys'],row['inference']
        assert sorted(keys) == sorted(row['saved_cached_baseline_keys'])
        assert sorted(keys) == sorted(s['initial_token_order'] for s in inference['solutions'])
        assert inference['status'] == 'sat' and inference['search_exhausted'] is True
        assert inference['hybrid_work']['future_rank_decision_nodes'] == 0
        n = fixture['N']
        assert len({tuple(k) for k in keys}) == len(keys)
        for key in keys:
            assert sorted(key) == list(range(n))
            plain = {name:literal_decode(seq,key) for name,seq in fixture['cipher'].items()}
            for name,ranks in plain.items():
                if fixture['allowed'] is not None:
                    assert all(q in fixture['allowed'] for q in ranks)
                if fixture['normalize']:
                    assert ranks[0] == 0
                if name in fixture['later_domains']:
                    assert all(q in ds for q,ds in zip(ranks[1:],fixture['later_domains'][name]))
            for spec in fixture['specs']:
                (a,ai),(b,bi) = spec['reference'],spec['other']
                assert plain[a][ai:ai+spec['length']] == plain[b][bi:bi+spec['length']]
            if fixture['support'] is not None:
                assert len({q for seq in plain.values() for q in seq}) <= fixture['support']
            count += 1
    assert count == 11
    direct = controls['direct_semantic_control']
    assert direct['production_selector_chooses_card_on_tie'] is direct['direct_semantic_split_is_not_production_selector_activation'] is True
    assert direct['virtual_class_branched'] is False
    assert direct['exact_disjoint_partition_sizes'] == [2,2]
    fixture,rows = direct['fixture'],direct['all_valid_prefix_keys']
    assert len(rows) == 4
    for row in rows:
        key,ranks = row['key'],row['later_ranks']
        assert sorted(key) == list(range(5)) and key[0] == 0 and key[1] == 1
        actual = literal_decode(fixture['cipher']['one'],key)
        assert actual[0] == 0 and actual[1:] == ranks
        assert all(q in ds for q,ds in zip(ranks,fixture['later_domains']['one']))
    children = direct['children']
    assert [c['assumed_future_A_rank'] for c in children] == [2,3]
    all_keys = {tuple(r['key']) for r in rows}
    parts = []
    for child in children:
        good,bad = child['accepted_keys'],child['other_partition_keys_rejected_by_actual_settle']
        assert len(good) == len(bad) == 2
        rank = child['assumed_future_A_rank']
        assert all(r['later_ranks'][2] == rank for r in good)
        assert all(r['later_ranks'][2] != rank for r in bad)
        assert {tuple(r['key']) for r in good+bad} == all_keys
        assert child['copied_assignment_inverse_frontier_used_unchanged'] is child['parent_state_unchanged'] is True
        parts.append({tuple(r['key']) for r in good})
    assert not parts[0] & parts[1] and parts[0] | parts[1] == all_keys
    return {'saved_tiny_keys_literally_replayed':count,'saved_direct_keys_literally_replayed':4,
        'saved_direct_partition_sizes':[2,2],'key_enumeration_or_traversal':False,
        'selector_or_support_or_cache_controls_repeated':False,
        'completeness_proof':'Captured independent384-key audit; default does not regenerate enumeration.'}


def check_record(archive,members,decoded,hash_only,recipe):
    started,result,admission,terminal,post,frozen = [decoded[n] for n in [STARTED,RESULT,ADMISSION,TERMINAL,POST,POST_FREEZE]]
    assert members[RESULT]['sha256'] == RESULT_SHA and members[POST]['sha256'] == POST_SHA
    check_bindings(frozen['bindings'],members,hash_only)
    check_bindings(post['bindings'],members,hash_only)
    assert frozen['bindings'] == post['bindings'] and len(frozen['bindings']) == 58
    assert frozen['auditor_source_sha256'] == post['auditor_source_sha256'] == members[POST_SOURCE]['sha256']
    assert post['auditor_frozen_manifest_sha256'] == members[POST_FREEZE]['sha256']
    assert frozen['status'].startswith('FROZEN') and frozen['trial_records_absent_at_freeze'] is True
    assert frozen['recipe_sha256'] == RECIPE_SHA and frozen['independent_precheck_sha256'] == members[PRECHECK]['sha256']
    assert post['status'].startswith('PASS') and post['one_admitted_trial_record_pair_read_once'] is True
    assert post['started_sha256'] == members[STARTED]['sha256'] and post['result_sha256'] == RESULT_SHA
    assert started == {'recipe_sha256':RECIPE_SHA,'independent_precheck_sha256':members[PRECHECK]['sha256'],
        'prospective_postcheck_frozen_sha256':members[POST_FREEZE]['sha256'],'variant':VARIANT,'run_consumed':True}
    assert admission['recipe_sha256'] == RECIPE_SHA and admission['independent_precheck_sha256'] == members[PRECHECK]['sha256']
    assert admission['preexecution_post_freeze_sha256'] == members[POST_FREEZE]['sha256']
    assert admission['exact_file_bindings_verified'] == 58 and admission['variant'] == VARIANT
    assert admission['node_limit'] == 100000 and admission['cache_limit'] == 4096
    assert admission['real_Eye_inference_admitted'] is admission['fullsize_recovery_gate_passed'] is False
    assert terminal['terminal_exit_code'] == 0 and terminal['result_sha256'] == RESULT_SHA
    assert terminal['started_sha256'] == members[STARTED]['sha256']
    assert terminal['N83_rerun'] is terminal['fullsize_recovery_gate_passed'] is False
    assert result['recipe_sha256'] == RECIPE_SHA and result['variant'] == VARIANT and result['seed'] == 8305102
    assert result['known_key_or_numeric_plaintext_supplied_to_inference'] is result['actual_Eye_inference_executed'] is False
    inference = result['inference']
    assert inference['status'] == terminal['status'] == 'unknown'
    assert inference['stop_reason'] == terminal['stop_reason'] == 'node_limit'
    assert inference['search_exhausted'] is False and not inference['solutions'] and not result['validation']
    assert inference['statistics'] == terminal['statistics'] == post['trial']['captured_statistics']
    stats = inference['statistics']
    assert stats['search_nodes'] == 100000 and stats['terminal_permutations_checked'] == 0
    assert stats['maximum_assigned_cards'] == 29 and stats['processed_trie_edges'] == 132106
    assert inference['future_rank_hypotheses_mark_used'] is inference['future_rank_hypotheses_emit_or_assign_tokens'] is False
    assert inference['both_child_types_share_total_node_cap'] == 100000
    assert inference['historical_tiny_production_future_rank_decisions'] == 0
    assert inference['historical_tiny_complete_recursive_rank_subtree_exercised'] is False
    assert inference['virtual_first_class_excluded'] == decoded[CONSTRUCTOR]['virtual_first_class']
    assert inference['hybrid_selector_capture_limit'] == 20 and len(inference['captured_hybrid_decisions']) == 20
    assert inference['declared_allowed_ranks'] == Q and inference['training_message_names'] == TRAIN
    assert inference['training_window_specs'] == recipe['inference_input']['training_specs']
    for field in ['hybrid_work','global_seeded_work','support_cache_work','actual_support_kernel_work']:
        assert inference[field] == terminal[field]
    hw = inference['hybrid_work']
    assert hw['selector_calls'] == hw['card_decision_nodes']+hw['future_rank_decision_nodes'] == 45224
    assert hw['future_rank_decision_nodes'] == 6600 and hw['future_rank_child_nodes'] == 22855
    assert hw['maximum_future_decisions_along_path'] == 2
    assert hw['future_rank_propagation_rejections'] == 0
    cache = inference['support_cache_work']
    assert cache['logical_requests'] == cache['hits']+cache['misses'] == 87663
    assert cache['maximum_entries'] == 4096 and cache['evictions'] == cache['misses']-4096 == 371
    assert cache['misses'] == inference['actual_support_kernel_work']['joint_calls'] == 4467
    assert inference['global_seeded_work']['tokens_removed'] == 54722
    assert inference['global_seeded_work']['rank_values_removed'] == 1129261
    assert result['elapsed_seconds'] == terminal['elapsed_seconds'] == post['trial']['captured_elapsed_seconds']
    assert post['trial']['inference_status'] == 'unknown' and post['trial']['candidate_count'] == 0
    assert post['trial']['calibration_recovery_gate'] == 'UNPASSED'
    assert post['trial']['synthetic_key_and_heldout_tail_recovered'] is False
    assert post['trial']['conditional_literal_validation'] == []
    shape = post['trial']['metadata_checks']
    assert shape['saved_selector_snapshots_checked'] == shape['saved_capture_metadata_rows'] == 20
    assert shape['captured_prefix_future_decisions'] == 0
    assert shape['selector_recomputed_conditionally_on_saved_domains_decks_inverse'] is True
    assert shape['arbitrary_historical_states_or_all_selector_calls_independently_rebuilt'] is False
    held = [{'name':'east5','entire_ciphertext_absent_from_inference':True,'events':113,
        'longest_prefix_shared_with_training':20,'events_beyond_shared_prefix':93,
        'tail_events_beyond_shared_prefix':93,'all_comparisons_involving_this_message_omitted_from_inference':True}]
    assert result['heldout_scope'] == frozen['expected_heldout_scope'] == post['heldout_scope_independently_exact'] == held
    summary = {'variant':VARIANT,'status':'unknown','stop_reason':'node_limit','search_exhausted':False,'candidate_count':0,
        'captured_statistics':stats,'captured_hybrid_work':hw,'captured_global_work':inference['global_seeded_work'],
        'captured_cache_work':cache,'captured_kernel_work':inference['actual_support_kernel_work'],
        'captured_elapsed_seconds':result['elapsed_seconds']}
    assert archive['summary'] == summary
    return summary


def replay():
    # Exactly two public archive reads; no source, raw game/cipher or workspace read.
    raw,prior_raw = ARCHIVE.read_bytes(),PRIOR.read_bytes()
    assert sha(raw) == ARCHIVE_SHA and sha(prior_raw) == PRIOR_SHA
    archive,prior = json.loads(raw),json.loads(prior_raw)
    assert archive['schema'] == 'adjacent_hybrid_rank_optional_archive_v1'
    assert archive['dependency'] == {'path':'results/adjacent_global_seeded_attempts.json','sha256':PRIOR_SHA,'frozen_member_count':26}
    assert list(archive['frozen_members']) == sorted(LOCAL_NAMES+BRIDGE_NAMES)
    assert archive['frozen_member_count'] == len(archive['frozen_members']) == 32
    assert prior['frozen_member_count'] == len(prior['frozen_members']) == 26
    bridge = archive['inherited_exact_byte_bridge']
    assert bridge['source_archive_sha256'] == BRIDGE_SHA and bridge['members'] == sorted(BRIDGE_NAMES)
    assert bridge['byte_member_count'] == 10 and bridge['default_reads_source_archive'] is False
    members = dict(prior['frozen_members'])
    assert not set(members) & set(archive['frozen_members'])
    members.update(archive['frozen_members'])
    decoded = decode_members(members)
    hash_only = dict(archive['binding_only_snapshot_hashes'])
    hash_only['results/adjacent_global_seeded_attempts.json'] = PRIOR_SHA
    assert archive['consumed_variants'] == [VARIANT]
    for field in ['actual_Eye_inference_executed','ninth_supplied_to_inference','Eye_key_or_plaintext_recovered',
                  'calibration_recovery_gate_passed','synthetic_candidate_returned','independent_candidate_and_heldout_validation_complete',
                  'captured_runtime_and_work_measurements_independently_regenerated']:
        assert archive[field] is False
    assert archive['all_nine_Eye_messages_unsolved'] is archive['independent_post_check_complete'] is True
    recipe = check_preparation(archive,prior,members,decoded,hash_only)
    literal = check_saved_literal_keys(decoded)
    summary = check_record(archive,members,decoded,hash_only,recipe)
    old = archive['captured_prior_global_comparison']
    assert old['archive_sha256'] == PRIOR_SHA and old['maximum_assigned_cards'] == prior['summary']['maximum_assigned_cards'] == 30
    assert old['processed_edges'] == prior['summary']['processed_edges'] == 140773
    assert old['equivalent_traversal_or_coverage'] is old['same_session_throughput_comparison'] is False
    return {'status':'PASS; archive-only frozen hybrid83 evidence/metadata and saved-key literal replay',
        'archive_sha256':ARCHIVE_SHA,'dependency_sha256':PRIOR_SHA,'local_member_hashes_and_AST_checked':32,
        'prior_member_hashes_and_AST_checked':26,'source_import_closure_files':11,
        'captured_calibration':summary,'default_saved_literal_evidence':literal,
        'calibration_recovery_gate':'UNPASSED','all_nine_Eye_messages_unsolved':True,
        'archived_python_executed':False,'producer_imported':False,
        'large_search_regenerated':False,'saved_traversal_regenerated':False,
        'kernel_supports_regenerated':False,'selector_controls_regenerated':False,
        'cache_controls_regenerated':False,'public_plant_or_constructor_regenerated':False,
        'timing_or_work_telemetry_regenerated':False,'kernel_census_regenerated':False,
        'time_telemetry_regenerated':False,'N83_search_executed':False,
        'search_or_kernel_or_suite_executed':False,'captured_audits_not_reexecuted':True,
        'captured_runtime_and_work_measurements_independently_regenerated':False,
        'selector_executed':False}


if __name__ == '__main__':
    print(json.dumps(replay(),indent=2))
