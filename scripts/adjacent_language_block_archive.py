"""Archive-only replay for the completed separate block-schedule comparison.

Eventual default uses exactly own archive + optional37, never a captured code
import. It regenerates only the declared schedule from saved public paths;
does not construct a trie, infer, score text, train, enumerate or parse truth.
Runtime/work remain captured telemetry; both consumed trials returned UNKNOWN.
"""
from pathlib import Path
import ast
import hashlib
import json
import math

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT/'results/adjacent_language_block_attempt.json'
ARCHIVE_SHA = 'ae04e698aca9662f933bb27a972e147386751b9b55f2472db1307df5e21ee7fa'
PRIOR = ROOT/'results/adjacent_language_attempt.json'
PRIOR_SHA = '558171d16240d8791c79ea5fe78e8b844f3bc49125d8d856f1c1c49193441079'
PUBLIC = 'scratch/finnish_language_fixture_public.json'
MODEL = 'scratch/finnish_char_model_counts.json'
CORE = 'scratch/finnish_language_beam.py'
BLOCK = 'scratch/finnish_language_block.py'
RECIPE = 'scratch/finnish_language_block_trial_recipe.json'
RESULT = 'scratch/finnish_language_block_trial_result.json'
POST = 'scratch/finnish_language_block_trial_postcheck.json'
OLD_TOPOLOGY = 'scratch/finnish_language_trial_postcheck_frozen.json'
PRIVATE = 'scratch/finnish_language_fixture_private.json'
RAW = 'data/raw/gutenberg_45046_finnish.txt'
PRIVATE_SHA = '4e9abbf7d49d8d34fe1cce31b557fdcf0c72a3409a6359780af61a8117ad2d19'
RAW_SHA = 'b386d3d4aefce523a7e35f6401dce9441b0c4825234516b0d1bbeb3b2ab6bab2'
SOURCE_SHA = '5d9b8fdaa1c872d375dac46f55cd4a6f0e67c91780f29e8c8b96464d3de6695f'
PROTO_RECIPE_SHA = 'a9097d3c9b5cde064f07327c59cdb04526683b6c424d3c1166f903637185069f'
PROTO_CONTROL_SHA = '105e606dd45cd9053070d5df55fda41c500067072e649f34bad5e0f309203dc6'
TRIAL_RECIPE_SHA = 'be3828ad5ca187f0582765a03fb548abff725f6b61b7f0d656cd2761a54ed040'
INDEPENDENT_SOURCE_SHA = '6a49ea3d994c81a45f6f31a2e188aa901e3040f561cfa1ecade7096f214984bb'
INDEPENDENT_SHA = '599206979adbbd8ca7b5d850950610d85943dc123ef882b060fcf3a49617eb94'
RESULT_SHA = 'cf980870aebc51d216bf5e44eddadae3df6790f9db2b3bab5c904966a40ef233'
POST_SOURCE_SHA = 'b5d4bb9e43a99baa5ec1cff9d363c3030ec731d76921062c4a7283f054b7c3b4'
POST_FREEZE_SHA = 'afac0591c8bb166595037664ddcb8834dfb01cc19414c0344e9ec04ed5259c1b'
POST_SHA = 'a4e2e115632d594d09853fe97922fe2d8777f9317cab1ffe1bfb001040384c0f'
SCHEDULE_SHA = '65040cc917e603f0967bbe4a80570fc4e567b87223c32d645a0667e686534a1b'
TOPOLOGY_SHA = '5f49bc87f22e9bb2920b43665d231a6c4a28ccc959e1ee8d5fbbba987fbfb52c'
NEW_NAMES = sorted(['scratch/'+name for name in [
    'finnish_language_block.md','finnish_language_block.py','finnish_language_block_controls.json',
    'finnish_language_block_independent.json','finnish_language_block_independent.py',
    'finnish_language_block_recipe.json','finnish_language_block_trial.py',
    'finnish_language_block_trial_postcheck.json','finnish_language_block_trial_postcheck.py',
    'finnish_language_block_trial_postcheck_frozen.json','finnish_language_block_trial_recipe.json',
    'finnish_language_block_trial_result.json','finnish_language_block_trial_root_admission.json',
    'finnish_language_block_trial_root_terminal.json','finnish_language_block_trial_started.json',
    'language_block_schedule_design.md']])
sha = lambda raw:hashlib.sha256(raw).hexdigest()
digest = lambda value:sha(json.dumps(value,sort_keys=True,separators=(',',':')).encode())


def decode_members(members):
    decoded = {}
    assert PRIVATE not in members and RAW not in members
    for name,item in members.items():
        assert name.startswith('scratch/') and not Path(name).is_absolute()
        assert '..' not in Path(name).parts
        assert set(item) == {'sha256','byte_length','utf8_exact_contents'}
        raw = item['utf8_exact_contents'].encode('utf-8')
        assert sha(raw) == item['sha256'] and len(raw) == item['byte_length']
        if name.endswith('.py'):
            ast.parse(raw,filename=name)
        elif name.endswith('.json'):
            decoded[name] = json.loads(raw)
        else:
            assert name.endswith('.md')
    return decoded


def check_bindings(bindings,members,hash_only):
    for name,value in bindings.items():
        assert value == (members[name]['sha256'] if name in members else hash_only[name]),name


def import_closure(members,owner):
    lookup = {Path(name).stem:name for name in members if name.endswith('.py')}
    queue,seen = [owner],{}
    while queue:
        name = queue.pop()
        if name in seen:
            continue
        seen[name] = members[name]['sha256']
        for node in ast.walk(ast.parse(members[name]['utf8_exact_contents'])):
            modules = ([a.name.split('.')[0] for a in node.names] if isinstance(node,ast.Import)
                else [node.module.split('.')[0]] if isinstance(node,ast.ImportFrom) and node.module else [])
            queue.extend(lookup[module] for module in modules if module in lookup)
    return seen


def check_inheritance(members,d):
    assert members[BLOCK]['sha256'] == SOURCE_SHA
    assert members['scratch/finnish_language_block_recipe.json']['sha256'] == PROTO_RECIPE_SHA
    assert members['scratch/finnish_language_block_controls.json']['sha256'] == PROTO_CONTROL_SHA
    tree = ast.parse(members[BLOCK]['utf8_exact_contents'])
    cls = next(n for n in tree.body if isinstance(n,ast.ClassDef) and n.name == 'BlockBeam')
    assert len(cls.bases) == 1 and ast.dump(cls.bases[0],include_attributes=False) == "Attribute(value=Name(id='prior', ctx=Load()), attr='Beam', ctx=Load())"
    assert len(cls.body) == 1 and cls.body[0].name == '__init__'
    assert len(cls.body[0].body) == 2
    proof = d['scratch/finnish_language_block_recipe.json']['inherited_physical_semantics']
    assert proof == d['scratch/finnish_language_block_controls.json']['inherited_physical_semantics']
    assert proof['subclass_overrides'] == ['__init__'] and proof['post_base_statements'] == 1
    base = next(n for n in ast.parse(members[CORE]['utf8_exact_contents']).body
        if isinstance(n,ast.ClassDef) and n.name == 'Beam')
    methods = {n.name:sha(ast.dump(n,include_attributes=False).encode()) for n in base.body
        if isinstance(n,ast.FunctionDef) and n.name in proof['unchanged_inherited_methods']}
    assert methods == proof['base_method_AST_sha256']
    assert import_closure(members,'scratch/finnish_language_block_trial.py') == {
        name:members[name]['sha256'] for name in [CORE,BLOCK,'scratch/finnish_language_block_trial.py']}
    return {'source_import_closure_files':3,'base_method_AST_bindings_exact':True,
        'archived_methods_imported_or_executed':False}


def fixed_schedule(topology):
    """Independent public-path replay, without trie construction or inference."""
    paths,nodes = topology['paths'],topology['nodes']
    cursors = dict.fromkeys(paths,0)
    seen,order,turns = set(),[],[]
    round_id = 0
    while any(cursors[name] < len(path) for name,path in paths.items()):
        for name,path in paths.items():
            first = cursors[name]
            last = min(first+4,len(path))
            if first == last:
                continue
            added,skipped = [],[]
            for at in path[first:last]:
                if at in seen:
                    skipped.append(at)
                else:
                    assert nodes[at]['parent'] == 0 or nodes[at]['parent'] in seen
                    seen.add(at)
                    added.append(at)
                    order.append(at)
            cursors[name] = last
            turns.append({'round':round_id,'message':name,'start_position':first,
                'stop_position':last,'consumed_path_positions':last-first,
                'appended_nodes':added,'skipped_nodes':skipped})
        round_id += 1
    assert sorted(order) == list(range(1,len(nodes)))
    assert sum(t['consumed_path_positions'] for t in turns) == 914
    assert len(order) == 909 and sum(len(t['skipped_nodes']) for t in turns) == 5
    return order,turns


def check_preparation(prior,members,d,hash_only):
    assert members[RECIPE]['sha256'] == TRIAL_RECIPE_SHA
    recipe = d[RECIPE]
    assert recipe['status'].startswith('FROZEN') and recipe['new_blind_calibration_fixture'] is False
    assert recipe['source_bindings'] == import_closure(members,'scratch/finnish_language_block_trial.py')
    check_bindings(recipe['source_bindings'],members,hash_only)
    check_bindings(recipe['evidence_bindings'],members,hash_only)
    assert recipe['public_input_path'] == PUBLIC and recipe['model_path'] == MODEL
    assert recipe['public_input_sha256'] == members[PUBLIC]['sha256'] == '72c1274b5bf92c4399cdad4aa6526bbe91692f46359aed143ade698e52ebaf72'
    assert recipe['model_sha256'] == members[MODEL]['sha256'] == '678ff475443f4bd9bdca91150524a4a14e5ea1af3a8802a55424561311548d3f'
    assert recipe['beam_source_sha256'] == SOURCE_SHA and recipe['core_source_sha256'] == members[CORE]['sha256']
    assert recipe['worker_source_sha256'] == members['scratch/finnish_language_block_trial.py']['sha256']
    assert recipe['parameters'] == {'beam_width':64,'generated_child_limit':100000,
        'time_limit':None,'normalize_common_first':False}
    assert recipe['schedule_policy'] == {'block_size':4,'quota':'path_positions','shared_skip_refills_quota':False}
    old = d['scratch/finnish_language_trial_recipe.json']
    for name in ['public_input_sha256','model_sha256','size','training_message_names','training_body_lengths',
                 'training_events','public_observed_labels','public_missing_labels','rank_map','reset_each_message',
                 'private_plant_commitment_sha256','fixture_preflight_sha256','fixture_independent_precheck_sha256',
                 'wholly_withheld_ninth_events']:
        assert recipe[name] == old[name],name
    assert recipe['private_plant_commitment_sha256'] == PRIVATE_SHA
    assert recipe['original_BFS_result_sha256'] == members['scratch/finnish_language_trial_result.json']['sha256'] == prior['result_sha256']
    assert recipe['original_BFS_postcheck_sha256'] == members['scratch/finnish_language_trial_postcheck.json']['sha256'] == prior['independent_post_sha256']
    assert prior['summary']['inference_status'] == 'unknown' and prior['summary']['candidate_count'] == 0
    assert prior['summary']['language_conditioned_recovery_gate'] == 'UNPASSED'
    assert recipe['N83_inference_executed'] is recipe['actual_Eye_inference_admitted'] is False
    assert recipe['historical_random_Q_recovery_gate_passed'] is recipe['language_conditioned_recovery_gate_passed'] is False
    assert members['scratch/finnish_language_block_independent.py']['sha256'] == recipe['block_independent_audit_source_sha256'] == INDEPENDENT_SOURCE_SHA
    assert members['scratch/finnish_language_block_independent.json']['sha256'] == recipe['block_independent_audit_sha256'] == INDEPENDENT_SHA
    audit = d['scratch/finnish_language_block_independent.json']
    assert audit['status'].startswith('PASS') and audit['audit_source_sha256'] == INDEPENDENT_SOURCE_SHA
    assert audit['recipe_sha256'] == PROTO_RECIPE_SHA
    check_bindings(audit['bindings'],members,hash_only)
    assert audit['literal_full_keys_checked'] == 216
    assert audit['valid_complete_candidates_factor_arrays_and_multisets_checked'] == 120
    assert audit['all_saved_successful_advances_independently_reconstructed'] == 79
    assert audit['four_path_positions_shared_skips_no_refill_copied_prefix_control'] is True
    assert audit['later_same_consumed_fixture_is_not_new_blind_calibration'] is True
    assert audit['public_N83_constructor_or_inference_by_auditor'] is False
    assert audit['producer_imports_or_suites_or_original_BFS_reruns'] is False
    control = d['scratch/finnish_language_block_controls.json']
    assert control['status'].startswith('PASS') and control['recipe_sha256'] == PROTO_RECIPE_SHA
    assert control['literal_full_keys_checked'] == 216 and control['complete_candidate_score_multisets_checked'] == 120
    assert control['old_BFS_rerun'] is control['current_public_N83_constructor_or_inference'] is False
    assert control['private_or_raw_calibration_or_ninth_read'] is False
    check_bindings(control['bindings'],members,hash_only)
    check_bindings(d['scratch/finnish_language_block_recipe.json']['bindings'],members,hash_only)
    return recipe


def result_dependent_checks(archive,prior,members,d,hash_only):
    names = ['scratch/finnish_language_block_trial_'+suffix+'.json' for suffix in
        ['started','root_admission','root_terminal','postcheck_frozen']]
    started,admission,terminal,frozen = [d[name] for name in names]
    recipe,record,post = [d[name] for name in [RECIPE,RESULT,POST]]
    assert members[RESULT]['sha256'] == archive['result_sha256'] == RESULT_SHA
    assert members[POST]['sha256'] == archive['independent_post_sha256'] == POST_SHA
    assert members['scratch/finnish_language_block_trial_postcheck.py']['sha256'] == POST_SOURCE_SHA
    assert members[names[3]]['sha256'] == POST_FREEZE_SHA
    assert frozen['status'].startswith('FROZEN') and post['status'].startswith('PASS')
    assert frozen['auditor_source_sha256'] == post['auditor_source_sha256'] == POST_SOURCE_SHA
    assert post['auditor_frozen_manifest_sha256'] == POST_FREEZE_SHA
    assert frozen['bindings'] == post['bindings'] and len(frozen['bindings']) == 39
    check_bindings(frozen['bindings'],members,hash_only)
    assert frozen['recipe_sha256'] == post['recipe_sha256'] == TRIAL_RECIPE_SHA
    assert frozen['records_and_admission_absent_at_freeze'] is True
    assert frozen['private_or_ninth_or_raw_read_at_freeze'] is False
    assert frozen['private_plant_commitment_inherited_not_read'] == PRIVATE_SHA
    assert frozen['raw_corpus_commitment_inherited_not_read'] == RAW_SHA
    assert frozen['new_blind_calibration_fixture'] is post['new_blind_calibration_fixture'] is False
    assert frozen['original_BFS_language_gate'] == 'UNPASSED'
    assert frozen['same_consumed_fixture_followup_not_equivalent_coverage'] is True
    assert admission['status'].startswith('ADMITTED') and admission['preexecution_exact_file_bindings'] == 39
    assert admission['recipe_sha256'] == TRIAL_RECIPE_SHA
    assert admission['prospective_postcheck_frozen_sha256'] == POST_FREEZE_SHA
    assert admission['public_input_sha256'] == recipe['public_input_sha256']
    assert admission['model_sha256'] == recipe['model_sha256']
    assert admission['parameters'] == recipe['parameters']
    assert admission['schedule_policy'] == recipe['schedule_policy'] == post['schedule_policy'] == frozen['schedule_policy']
    assert admission['new_blind_calibration_fixture'] is False
    assert admission['private_key_plaintext_or_ninth_read'] is admission['real_Eye_inference_admitted'] is False
    assert started == {'recipe_sha256':TRIAL_RECIPE_SHA,'public_input_sha256':members[PUBLIC]['sha256'],
        'model_sha256':members[MODEL]['sha256'],'prospective_postcheck_frozen_sha256':POST_FREEZE_SHA,
        'root_admission_sha256':members[names[1]]['sha256'],'single_public_trial_consumed':True}
    assert post['started_sha256'] == terminal['started_sha256'] == members[names[0]]['sha256']
    assert post['result_sha256'] == terminal['result_sha256'] == RESULT_SHA
    assert post['one_admitted_trial_record_pair_read_once'] is True and terminal['terminal_exit_code'] == 0
    assert record['recipe_sha256'] == TRIAL_RECIPE_SHA
    assert record['public_input_sha256'] == members[PUBLIC]['sha256'] and record['model_sha256'] == members[MODEL]['sha256']
    assert record['new_blind_calibration_fixture'] is False
    assert record['private_key_plaintext_or_ninth_read'] is record['actual_Eye_inference_executed'] is False
    assert record['historical_random_Q_recovery_gate_passed'] is False
    inference = record['inference']
    assert inference['status'] == terminal['status'] == post['trial']['inference_status'] == 'unknown'
    assert inference['stop_reason'] == terminal['stop_reason'] == post['trial']['stop_reason'] == 'empty_after_beam_truncation'
    assert inference['complete_candidates'] == post['trial']['public_complete_candidates_independent_literal_scores'] == []
    assert inference['candidate_initial_order'] is terminal['candidate_initial_order'] is None
    assert terminal['candidate_count'] == post['trial']['candidate_count'] == 0
    assert post['trial']['chosen_initial_order_sha256'] is post['trial']['conditional_private_validation'] is None
    assert post['trial']['language_conditioned_recovery_gate'] == 'UNPASSED'
    assert post['scope']['private_or_wholly_withheld_ninth_read'] is False
    assert post['scope']['raw_corpus_read'] is post['scope']['producer_or_peer_imported'] is post['scope']['AST_executed'] is False
    assert post['scope']['actual_Eye_inference_executed'] is post['scope']['all_nine_Eye_messages_solved'] is False
    assert post['scope']['new_blind_calibration_fixture'] is False
    assert terminal['private_key_plaintext_or_ninth_read'] is terminal['full_size_language_recovery_gate_passed'] is False
    assert terminal['original_BFS_rerun'] is terminal['N83_rerun'] is False
    assert terminal['new_blind_calibration_fixture'] is False
    assert inference['ever_truncated'] is terminal['ever_truncated'] is True
    assert inference['partial_layer_children_discarded_on_cap'] == 0
    assert inference['beam_width'] == 64 and inference['generated_child_limit'] == 100000 and inference['time_limit'] is None
    assert inference['initial_common_first_normalized'] is False
    assert inference['all_physical_heads_preserved_by_hard_filters'] is True
    assert inference['model_ordering_or_truncation_is_not_sound_language_exclusion'] is True
    assert inference['no_private_or_path_or_corpus_input_to_infer'] is inference['candidate_selected_without_truth_or_ninth'] is True
    assert inference['public_observed_card_labels'] == list(range(83)) and inference['public_unseen_card_labels'] == []
    assert inference['algorithm_variant'] == terminal['algorithm_variant'] == frozen['algorithm_variant'] == 'four_path_positions_round_robin_no_refill'
    assert inference['fixed_block_positions'] == 4 and inference['shared_skip_counts_position_no_refill'] is True
    assert inference['capture_limit'] == 20 and len(inference['captured_advances']) == 20
    work = inference['work']
    assert work == terminal['work'] == post['trial']['captured_work'] == {
        'generated_children':34857,'unseen_card_attempts':34665,'assigned_card_attempts':192,
        'invalid_assigned_rank_or_exposed_membership':103,'empty_unseen_token_images':0,
        'terminal_permutation_children':0,'deduplicated':0,'beam_discarded':32974,'completed_layers':30,
        'maximum_layer_survivors_before_truncation':1679,'occurrence_log_terms_generated':38252}
    assert all(type(v) is int and v >= 0 for v in work.values())
    assert work['generated_children'] == work['unseen_card_attempts']+work['assigned_card_attempts']+work['terminal_permutation_children']
    assert work['generated_children'] < 100000 and inference['ever_truncated'] == (work['beam_discarded'] > 0)
    assert math.isfinite(record['elapsed_seconds']) and record['elapsed_seconds'] == terminal['elapsed_seconds'] == post['trial']['captured_elapsed_seconds'] == 0.6081156999571249
    original = d[OLD_TOPOLOGY]['independent_public_topology']
    topology = frozen['independent_public_topology']
    assert topology['nodes'] == original['nodes'] and topology['paths'] == original['paths']
    order,turns = fixed_schedule(original)
    assert order == topology['schedule'] == inference['fixed_schedule']
    assert turns == topology['turns'] == inference['schedule_turns']
    assert digest(order) == frozen['fixed_schedule_sha256'] == post['fixed_schedule_sha256'] == inference['fixed_schedule_sha256'] == terminal['fixed_schedule_sha256'] == SCHEDULE_SHA
    assert digest(topology) == frozen['public_topology_sha256'] == post['public_topology_sha256'] == TOPOLOGY_SHA
    assert frozen['schedule_turn_count'] == len(turns) == 232 and frozen['shared_skip_count'] == 5
    assert inference['trie_nodes'] == topology['nodes'] and inference['message_paths'] == topology['paths']
    assert order[:8] == [1,2,3,4,99,100,101,102]
    for obj in [recipe,admission,frozen,post]:
        assert obj['original_BFS_result_sha256'] == prior['result_sha256']
        assert obj['original_BFS_postcheck_sha256'] == prior['independent_post_sha256']
    assert post['trial']['metadata_checks'] == {'fixed_public_topology_schedule_exact':True,
        'resource_accounting_shape_and_sum_consistent':True,'saved_advance_capture_rows':20,
        'four_path_positions_shared_skips_no_refill_exact':True,'schedule_turns_exact':True,
        'all_advance_or_beam_or_dedup_work_independently_rebuilt':False}
    summary = {'inference_status':'unknown','stop_reason':'empty_after_beam_truncation','candidate_count':0,
        'language_conditioned_recovery_gate':'UNPASSED','captured_work':work,
        'captured_elapsed_seconds':record['elapsed_seconds'],'private_or_ninth_read_by_postcheck':False,
        'fixed_schedule_sha256':SCHEDULE_SHA,'public_topology_sha256':TOPOLOGY_SHA,
        'schedule_turn_count':232,'shared_skip_count':5,'new_blind_calibration_fixture':False}
    assert archive['summary'] == summary and archive['captured_prior_BFS_summary'] == prior['summary']
    return summary


def replay():
    assert ARCHIVE_SHA is not None,'PREPARATION: no completed archive pin.'
    raw,old_raw = ARCHIVE.read_bytes(),PRIOR.read_bytes()
    assert sha(raw) == ARCHIVE_SHA and sha(old_raw) == PRIOR_SHA
    archive,prior = json.loads(raw),json.loads(old_raw)
    assert archive['schema'] == 'adjacent_language_block_optional_archive_v1'
    assert archive['dependency'] == {'path':'results/adjacent_language_attempt.json',
        'sha256':PRIOR_SHA,'frozen_member_count':32,'payload_reembedded':False}
    assert list(archive['frozen_members']) == NEW_NAMES and archive['frozen_member_count'] == len(NEW_NAMES) == 16
    assert prior['schema'] == 'adjacent_language_optional_archive_v1' and prior['frozen_member_count'] == 32
    assert not set(archive['frozen_members']) & set(prior['frozen_members'])
    members = {**prior['frozen_members'],**archive['frozen_members']}
    d = decode_members(members)
    hash_only = {**prior['binding_only_snapshot_hashes'],**archive['binding_only_snapshot_hashes']}
    hash_only['results/adjacent_language_attempt.json'] = PRIOR_SHA
    assert hash_only[PRIVATE] == PRIVATE_SHA and hash_only[RAW] == RAW_SHA
    assert archive['completed_variant_trials'] == 1 and archive['recipe_sha256'] == TRIAL_RECIPE_SHA
    assert archive['independent_post_check_complete'] is True
    assert archive['private_evidence_policy'] == prior['private_evidence_policy'] == 'commitment_only; no private bytes embedded'
    for field in ['actual_Eye_inference_executed','Eye_key_or_plaintext_recovered',
                  'language_conditioned_recovery_gate_passed','historical_random_Q_recovery_gate_passed',
                  'private_or_ninth_read_by_worker_or_postcheck','new_blind_calibration_fixture',
                  'captured_runtime_work_or_all_applications_independently_regenerated',
                  'equivalent_coverage_or_speed_or_recovery_benefit_established']:
        assert archive[field] is False
    assert archive['all_nine_Eye_messages_unsolved'] is True
    proof = check_inheritance(members,d)
    check_preparation(prior,members,d,hash_only)
    result = result_dependent_checks(archive,prior,members,d,hash_only)
    return {'status':'PASS; captured separate block variant and deterministic public schedule',
        'archive_sha256':ARCHIVE_SHA,'dependency_sha256':PRIOR_SHA,
        'local_exact_byte_members':16,'prior_exact_byte_members':32,'default_data_reads':2,
        'source_AST_proof':proof,'captured_trial':result,
        'new_blind_calibration_fixture':False,'archived_source_imported_or_executed':False,
        'trie_constructor_or_model_or_fixture_or_inference_or_traversal_regenerated':False,
        'private_or_raw_or_ninth_live_read':False,'counter_or_runtime_telemetry_regenerated':False,
        'all_nine_Eye_messages_unsolved':True}


if __name__ == '__main__':
    print(json.dumps(replay(),indent=2))
