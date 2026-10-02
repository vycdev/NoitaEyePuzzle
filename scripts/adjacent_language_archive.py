"""One-archive stdlib replay for a completed fixed Finnish-language capacity trial.

Embedded Python is parsed as AST data, never imported, compiled or executed.
Check exact byte evidence, bindings, configurations and captured UNKNOWN
metadata, plus only a fixed seven-context AB/A rational toy. Do not read raw
corpus or private truth, regenerate training/dev scores/selection/key/fixture,
enumerate tiny keys, build a trie, run a beam or reconstruct runtime telemetry.
"""
from fractions import Fraction
from pathlib import Path
import ast
import hashlib
import json
import math

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT/'results/adjacent_language_attempt.json'
# Filled by the separately admitted archival serializer, not by a producer.
ARCHIVE_SHA = '558171d16240d8791c79ea5fe78e8b844f3bc49125d8d856f1c1c49193441079'
RECIPE_SHA = 'af75c5e4551e73cb84166f54bd5fe424e8bb4776d60c728d543441cee35ce5ca'
RESULT_SHA = '67ef975efe261bf8b3e76457f7a6ce21a78f2aae80e30f88268ab45281c36a8d'
POST_SHA = '52bd7671adda95e44bea7d57259c10192268bef68d275583983787706d43b414'
POST_SOURCE_SHA = '563f500279a49c419521d3bff5ebf23c59ddb9e0d1bcd137bdef562e9fec08a0'
POST_FREEZE_SHA = '89ed25d5a74ca354a684ccc1e57364c0a66db8ee139e5d36939d095554e5a167'
RAW = 'data/raw/gutenberg_45046_finnish.txt'
RAW_SHA = 'b386d3d4aefce523a7e35f6401dce9441b0c4825234516b0d1bbeb3b2ab6bab2'
PRIVATE = 'scratch/finnish_language_fixture_private.json'
PRIVATE_SHA = '4e9abbf7d49d8d34fe1cce31b557fdcf0c72a3409a6359780af61a8117ad2d19'
MODEL = 'scratch/finnish_char_model_counts.json'
PUBLIC = 'scratch/finnish_language_fixture_public.json'
RECIPE = 'scratch/finnish_language_trial_recipe.json'
POST_SOURCE = 'scratch/finnish_language_trial_postcheck.py'
POST_FREEZE = 'scratch/finnish_language_trial_postcheck_frozen.json'
POST = 'scratch/finnish_language_trial_postcheck.json'
STARTED = 'scratch/finnish_language_trial_started.json'
RESULT = 'scratch/finnish_language_trial_result.json'
ADMISSION = 'scratch/finnish_language_trial_root_admission.json'
TERMINAL = 'scratch/finnish_language_trial_root_terminal.json'
TRAIN = ['east1','west1','east2','west2','east3','west3','east4','west4']
LENGTHS = [98,102,117,101,136,123,118,119]
RANK_MAP = {' ':0,**{chr(65+i):33+i for i in range(26)}}
WORK_NAMES = ['generated_children','unseen_card_attempts','assigned_card_attempts',
    'invalid_assigned_rank_or_exposed_membership','empty_unseen_token_images',
    'terminal_permutation_children','deduplicated','beam_discarded','completed_layers',
    'maximum_layer_survivors_before_truncation','occurrence_log_terms_generated']
PROSPECTIVE_NAMES = sorted(['scratch/language_recovery_design.md']+[
    'scratch/'+name for name in [
    'finnish_char_model.py','finnish_char_model_recipe.json',
    'finnish_char_model_counts.json','finnish_char_model_preparation.json',
    'finnish_char_model_independent.py','finnish_char_model_independent.json',
    'finnish_char_model.md','finnish_language_calibration_protocol.json',
    'finnish_language_beam.py','finnish_language_beam_recipe.json',
    'finnish_language_beam_controls.json','finnish_language_beam_independent.py',
    'finnish_language_beam_independent.json','finnish_language_beam.md',
    'finnish_language_fixture.py','finnish_language_fixture_preflight.json',
    'finnish_language_fixture_independent_precheck.py',
    'finnish_language_fixture_independent_precheck.json',
    'finnish_language_fixture_root_preparation_admission.json',
    'finnish_language_fixture_consumed.json','finnish_language_fixture_preparation.json',
    'finnish_language_fixture_public.json','finnish_language_trial.py',
    'finnish_language_trial_recipe.json','finnish_language_trial_postcheck.py',
    'finnish_language_trial_postcheck_frozen.json','finnish_language_trial_postcheck.json',
    'finnish_language_trial_started.json','finnish_language_trial_result.json',
    'finnish_language_trial_root_admission.json','finnish_language_trial_root_terminal.json']])


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def digest(value):
    return sha(json.dumps(value,sort_keys=True,separators=(',',':')).encode())


def decode_members(members):
    """Exact bytes, syntax and JSON only; no Python evaluation or imports."""
    decoded = {}
    assert RAW not in members and PRIVATE not in members
    for name,item in members.items():
        assert name.startswith('scratch/') and '..' not in Path(name).parts
        assert not Path(name).is_absolute()
        assert set(item) == {'sha256','byte_length','utf8_exact_contents'}
        raw = item['utf8_exact_contents'].encode('utf-8')
        assert sha(raw) == item['sha256'] and len(raw) == item['byte_length'],name
        suffix = Path(name).suffix
        assert suffix in ['.py','.md','.json']
        if suffix == '.py':
            ast.parse(raw,filename=name)
        if suffix == '.json':
            decoded[name] = json.loads(raw)
    return decoded


def check_bindings(bindings,members,hash_only):
    for name,expected in bindings.items():
        if name in members:
            assert members[name]['sha256'] == expected,name
        else:
            # Historical commitments only: no live workspace/source reads.
            assert hash_only[name] == expected,name


def source_shape(members,recipe):
    worker = ast.parse(members['scratch/finnish_language_trial.py']['utf8_exact_contents'])
    imports = []
    for node in ast.walk(worker):
        if isinstance(node,ast.Import):
            imports.extend(a.name for a in node.names)
        elif isinstance(node,ast.ImportFrom):
            imports.append(node.module)
    assert set(imports) == {'pathlib','argparse','hashlib','json','time','finnish_language_beam'}
    calls = [node for node in ast.walk(worker) if isinstance(node,ast.Call)
        and isinstance(node.func,ast.Attribute) and isinstance(node.func.value,ast.Name)
        and node.func.value.id == 'beam' and node.func.attr == 'infer']
    assert len(calls) == 1 and len(calls[0].args) == 2 and not calls[0].keywords
    assert [a.id for a in calls[0].args] == ['inference_input','model']
    beam = ast.parse(members['scratch/finnish_language_beam.py']['utf8_exact_contents'])
    api = [node for node in beam.body if isinstance(node,ast.FunctionDef) and node.name == 'infer']
    assert len(api) == 1 and [a.arg for a in api[0].args.args] == ['public_input','model_artifact']
    expected = {name:members[name]['sha256'] for name in
        ['scratch/finnish_language_beam.py','scratch/finnish_language_trial.py']}
    assert recipe['source_bindings'] == expected
    return {'worker_imports_and_pure_API_AST_checked':True,'inference_import_closure_files':2,
        'archived_AST_executed':False}


def check_preparation(members,d,hash_only):
    recipe,public,model = [d[name] for name in [RECIPE,PUBLIC,MODEL]]
    assert members[RECIPE]['sha256'] == RECIPE_SHA
    assert recipe['status'].startswith('FROZEN')
    check_bindings(recipe['source_bindings'],members,hash_only)
    check_bindings(recipe['evidence_bindings'],members,hash_only)
    assert recipe['worker_source_sha256'] == members['scratch/finnish_language_trial.py']['sha256']
    assert recipe['beam_source_sha256'] == members['scratch/finnish_language_beam.py']['sha256']
    assert recipe['public_input_sha256'] == members[PUBLIC]['sha256']
    assert recipe['model_sha256'] == public['model_sha256'] == members[MODEL]['sha256']
    assert recipe['parameters'] == {'beam_width':64,'generated_child_limit':100000,
        'time_limit':None,'normalize_common_first':False}
    assert recipe['N83_inference_executed'] is recipe['actual_Eye_inference_admitted'] is False
    assert recipe['language_conditioned_recovery_gate_passed'] is False
    assert recipe['historical_random_Q_recovery_gate_passed'] is False
    assert recipe['candidate_selected_from_frozen_training_evidence_before_any_truth_or_ninth_read'] is True
    assert recipe['sampling_no_resample_or_score_tuning'] is True
    assert recipe['private_plant_commitment_sha256'] == PRIVATE_SHA
    assert recipe['private_commitment_inherited_from_frozen_preparation_not_opened_by_worker'] is True
    assert recipe['training_events'] == 914 and recipe['wholly_withheld_ninth_events'] == 113
    assert set(public) == {'size','ciphertext','rank_map','reset_each_message',
        'model_path','model_sha256','beam_width','generated_child_limit','time_limit'}
    assert public['size'] == recipe['size'] == 83 and public['reset_each_message'] is True
    assert public['rank_map'] == recipe['rank_map'] == RANK_MAP
    assert public['model_path'] == MODEL and public['time_limit'] is None
    assert public['beam_width'] == 64 and public['generated_child_limit'] == 100000
    assert list(public['ciphertext']) == recipe['training_message_names'] == TRAIN
    assert list(map(len,public['ciphertext'].values())) == recipe['training_body_lengths'] == LENGTHS
    assert sum(map(len,public['ciphertext'].values())) == 914
    assert 'east5' not in public['ciphertext']
    observed = sorted({q for seq in public['ciphertext'].values() for q in seq})
    assert observed == recipe['public_observed_labels']
    assert sorted(set(range(83))-set(observed)) == recipe['public_missing_labels']
    contract = model['model_contract']
    model_recipe = d['scratch/finnish_char_model_recipe.json']
    assert contract == model_recipe['contract'] and digest(contract) == model['model_contract_sha256']
    assert contract['alphabet'] == ' ABCDEFGHIJKLMNOPQRSTUVWXYZ'
    assert contract['maximum_history'] == 3 and contract['initial_history'] == '^^^'
    assert contract['BOS_context_only'] == '^'
    assert contract['unigram_alpha'] == {'numerator':1,'denominator':2}
    assert contract['suffix_interpolation_lambda'] == 5
    assert model['recipe_sha256'] == members['scratch/finnish_char_model_recipe.json']['sha256']
    assert model['raw_source_sha256'] == model_recipe['raw_source_sha256'] == RAW_SHA
    assert model['raw_source_bytes'] == model_recipe['raw_source_bytes'] == 539923
    assert model['calibration_text_used'] is False
    assert model['training_nonempty_paragraphs'] == 467 and model['training_emitted_units'] == 398974
    assert model['training_count_updates'] == 1595896 and len(model['context_rows']) == 3138
    model_prep = d['scratch/finnish_char_model_preparation.json']
    assert model_prep['model_sha256'] == members[MODEL]['sha256']
    assert model_prep['recipe_sha256'] == model['recipe_sha256']
    assert model['source_sha256'] == model_prep['source_sha256'] == members['scratch/finnish_char_model.py']['sha256']
    assert model_prep['calibration_normalization_scoring_export_or_selection_performed'] is False
    assert model_prep['target_or_key_or_cipher_or_fixture_selected'] is False
    assert model_prep['solver_or_beam_or_N83_or_Eye_inference_performed'] is False
    for audit,source in [('finnish_char_model_independent.json','finnish_char_model_independent.py'),
                         ('finnish_language_beam_independent.json','finnish_language_beam_independent.py'),
                         ('finnish_language_fixture_independent_precheck.json','finnish_language_fixture_independent_precheck.py')]:
        audit,source = 'scratch/'+audit,'scratch/'+source
        assert d[audit]['status'].startswith('PASS')
        assert d[audit]['audit_source_sha256'] == members[source]['sha256']
        check_bindings(d[audit]['bindings'],members,hash_only)
    beam_audit = d['scratch/finnish_language_beam_independent.json']
    assert beam_audit['literal_full_keys_checked'] == 216
    assert beam_audit['transition_basis_maps_algebraically_and_literally_checked'] == 696
    assert beam_audit['all_saved_successful_advances_independently_reconstructed'] == 79
    assert beam_audit['hard_filters_sound_and_complete_on_five_untruncated_tiny_cases'] is True
    assert beam_audit['no_UNSAT_after_truncation_or_cap_partial_layer_candidate'] is True
    assert beam_audit['N83_constructor_or_beam_or_Eye_inference_by_auditor'] is False
    beam_recipe,beam_controls = [d['scratch/'+name] for name in
        ['finnish_language_beam_recipe.json','finnish_language_beam_controls.json']]
    check_bindings(beam_recipe['bindings'],members,hash_only)
    assert beam_controls['recipe_sha256'] == members['scratch/finnish_language_beam_recipe.json']['sha256']
    check_bindings(beam_controls['bindings'],members,hash_only)
    model_audit = d['scratch/finnish_char_model_independent.json']
    check_bindings(model_audit['prior_trial_source_evidence_core_bindings_unchanged'],members,hash_only)
    assert model_audit['calibration_normalization_calls'] == 0
    assert model_audit['training_emitted_units'] == 398974 and model_audit['training_count_updates'] == 1595896
    protocol = d['scratch/finnish_language_calibration_protocol.json']
    assert protocol['sampling_marker'] == '8305113' and protocol['key_seed'] == 8305114
    assert protocol['raw_source_sha256'] == RAW_SHA and protocol['rank_map'] == RANK_MAP
    prep = d['scratch/finnish_language_fixture_preparation.json']
    pre = d['scratch/finnish_language_fixture_preflight.json']
    peer = d['scratch/finnish_language_fixture_independent_precheck.json']
    consumed = d['scratch/finnish_language_fixture_consumed.json']
    assert prep['status'].startswith('READY') and prep['inference_executed'] is False
    assert prep['public_input_sha256'] == members[PUBLIC]['sha256']
    assert prep['private_plant_sha256'] == PRIVATE_SHA and prep['training_events'] == 914
    assert prep['training_missing_cards'] == recipe['public_missing_labels']
    assert prep['wholly_withheld_ninth_events'] == 113
    assert prep['resampling_or_model_or_solver_tuning_performed'] is False
    assert prep['preflight_sha256'] == recipe['fixture_preflight_sha256'] == members['scratch/finnish_language_fixture_preflight.json']['sha256']
    assert consumed == {'preflight_sha256':prep['preflight_sha256'],
        'independent_precheck_sha256':members['scratch/finnish_language_fixture_independent_precheck.json']['sha256'],
        'single_fixture_preparation_consumed':True}
    check_bindings(pre['bindings'],members,hash_only)
    assert peer['fixture_or_trial_records_absent_before_and_after_audit'] is True
    assert peer['calibration_text_read_or_normalized'] is False
    assert peer['preflight_sha256'] == prep['preflight_sha256']
    return recipe,source_shape(members,recipe)


def fixed_rational_toy(d):
    """Seven hand contexts only, independent of trained corpus/model rows."""
    alphabet = ' ABCDEFGHIJKLMNOPQRSTUVWXYZ'
    rows = {h:[0]*27 for h in ['', '^', '^^', '^^^', 'A', '^A', '^^A']}
    for h in ['', '^', '^^', '^^^']:
        rows[h][alphabet.index('A')] = 2
    rows[''][alphabet.index('B')] = 1
    for h in ['A','^A','^^A']:
        rows[h][alphabet.index('B')] = 1
    def probability(char,history):
        index = alphabet.index(char)
        if not history:
            return Fraction(2*rows[''][index]+1,2*sum(rows[''])+27)
        row = rows.get(history,[0]*27)
        return (row[index]+5*probability(char,history[1:]))/(sum(row)+5)
    predictions = {'P_A_unigram':probability('A',''),'P_B_unigram':probability('B',''),
        'P_A_given_BOS':probability('A','^'),'P_A_given_BOS3':probability('A','^^^'),
        'P_B_given_A':probability('B','A'),'P_B_given_BOS2_A':probability('B','^^A')}
    expected = {'P_A_unigram':[5,33],'P_B_unigram':[1,11],
        'P_A_given_BOS':[13,33],'P_A_given_BOS3':[1117,1617],
        'P_B_given_A':[8,33],'P_B_given_BOS2_A':[563,1188]}
    assert {k:[v.numerator,v.denominator] for k,v in predictions.items()} == expected
    hand = d['scratch/finnish_char_model_preparation.json']['hand_count_control']
    assert hand['counts_exact'] == rows and hand['probabilities_exact'] == expected
    assert all(sum(probability(c,h) for c in alphabet) == 1 for h in rows)
    assert all(probability(c,h) > 0 for c in alphabet for h in rows)
    return {'fixed_AB_A_contexts':7,'exact_predictions':6,'corpus_model_probability_recomputed':False}


def check_record(archive,members,d,hash_only):
    """Captured UNKNOWN record/metadata only; no traversal reconstruction."""
    recipe = d[RECIPE]
    started,record,post,frozen,admission,terminal = [d[name] for name in
        [STARTED,RESULT,POST,POST_FREEZE,ADMISSION,TERMINAL]]
    assert frozen['status'].startswith('FROZEN') and post['status'].startswith('PASS')
    assert members[RESULT]['sha256'] == RESULT_SHA and members[POST]['sha256'] == POST_SHA
    assert members[POST_SOURCE]['sha256'] == POST_SOURCE_SHA and members[POST_FREEZE]['sha256'] == POST_FREEZE_SHA
    assert frozen['records_and_admission_absent_at_freeze'] is True
    assert frozen['private_or_ninth_or_raw_read_at_freeze'] is False
    assert frozen['auditor_source_sha256'] == post['auditor_source_sha256'] == members[POST_SOURCE]['sha256']
    assert post['auditor_frozen_manifest_sha256'] == members[POST_FREEZE]['sha256']
    assert frozen['bindings'] == post['bindings']
    assert len(frozen['bindings']) == admission['preexecution_exact_file_bindings'] == 26
    check_bindings(frozen['bindings'],members,hash_only)
    assert post['one_admitted_trial_record_pair_read_once'] is True
    assert post['started_sha256'] == members[STARTED]['sha256']
    assert post['result_sha256'] == members[RESULT]['sha256']
    assert frozen['recipe_sha256'] == post['recipe_sha256'] == RECIPE_SHA
    assert frozen['private_plant_commitment_inherited_not_read'] == PRIVATE_SHA
    assert frozen['raw_corpus_commitment_inherited_not_read'] == RAW_SHA
    assert admission['status'].startswith('ADMITTED') and admission['recipe_sha256'] == RECIPE_SHA
    assert admission['prospective_postcheck_frozen_sha256'] == members[POST_FREEZE]['sha256']
    assert admission['public_input_sha256'] == members[PUBLIC]['sha256']
    assert admission['parameters'] == recipe['parameters']
    assert admission['private_key_plaintext_or_ninth_read'] is admission['real_Eye_inference_admitted'] is False
    assert started == {'recipe_sha256':RECIPE_SHA,'public_input_sha256':members[PUBLIC]['sha256'],
        'model_sha256':members[MODEL]['sha256'],
        'prospective_postcheck_frozen_sha256':members[POST_FREEZE]['sha256'],
        'root_admission_sha256':members[ADMISSION]['sha256'],'single_public_trial_consumed':True}
    assert record['recipe_sha256'] == RECIPE_SHA and record['public_input_sha256'] == members[PUBLIC]['sha256']
    assert record['model_sha256'] == members[MODEL]['sha256']
    assert record['private_key_plaintext_or_ninth_read'] is record['actual_Eye_inference_executed'] is False
    assert record['historical_random_Q_recovery_gate_passed'] is False
    assert math.isfinite(record['elapsed_seconds']) and record['elapsed_seconds'] >= 0
    inference = record['inference']
    assert terminal['terminal_exit_code'] == 0 and terminal['result_sha256'] == members[RESULT]['sha256']
    assert terminal['started_sha256'] == members[STARTED]['sha256']
    assert inference['status'] == terminal['status'] == post['trial']['inference_status']
    assert inference['stop_reason'] == terminal['stop_reason'] == post['trial']['stop_reason']
    assert inference['work'] == terminal['work'] == post['trial']['captured_work']
    assert record['elapsed_seconds'] == post['trial']['captured_elapsed_seconds']
    assert record['elapsed_seconds'] == terminal['elapsed_seconds'] == 0.5506067000096664
    work = inference['work']
    assert list(work) == WORK_NAMES and all(type(x) is int and x >= 0 for x in work.values())
    assert work['generated_children'] == work['unseen_card_attempts']+work['assigned_card_attempts']+work['terminal_permutation_children']
    assert work['generated_children'] <= 100000 and len(inference['captured_advances']) <= 20
    topology = frozen['independent_public_topology']
    assert len(topology['schedule']) == 909 and len(topology['nodes']) == 910
    assert digest(topology) == frozen['public_topology_sha256'] == post['public_topology_sha256'] == '94f4bbbf3748d085525c003df4c6fd7d1fad91432038cc59f9eca811fa520c3c'
    assert inference['trie_nodes'] == topology['nodes'] and inference['message_paths'] == topology['paths']
    assert inference['fixed_schedule'] == topology['schedule']
    assert inference['beam_width'] == 64 and inference['generated_child_limit'] == 100000 and inference['time_limit'] is None
    assert inference['initial_common_first_normalized'] is False
    assert inference['all_physical_heads_preserved_by_hard_filters'] is True
    assert inference['model_ordering_or_truncation_is_not_sound_language_exclusion'] is True
    assert inference['no_private_or_path_or_corpus_input_to_infer'] is inference['candidate_selected_without_truth_or_ninth'] is True
    assert inference['capture_limit'] == 20 and len(inference['captured_advances']) == 20
    assert inference['ever_truncated'] is terminal['ever_truncated'] is True
    assert inference['partial_layer_children_discarded_on_cap'] == 0
    assert inference['public_observed_card_labels'] == list(range(83)) and inference['public_unseen_card_labels'] == []
    assert work == {'generated_children':40491,'unseen_card_attempts':40270,'assigned_card_attempts':221,
        'invalid_assigned_rank_or_exposed_membership':99,'empty_unseen_token_images':0,
        'terminal_permutation_children':0,'deduplicated':0,'beam_discarded':38323,'completed_layers':35,
        'maximum_layer_survivors_before_truncation':1697,'occurrence_log_terms_generated':45598}
    candidates,chosen = inference['complete_candidates'],inference['candidate_initial_order']
    assert len(candidates) <= 64 and post['trial']['candidate_count'] == len(candidates)
    assert inference['status'] == 'unknown' and inference['stop_reason'] == 'empty_after_beam_truncation'
    assert chosen is None and candidates == [] and terminal['candidate_count'] == 0
    assert post['trial']['conditional_private_validation'] is None
    assert post['trial']['chosen_initial_order_sha256'] is None
    assert post['trial']['public_complete_candidates_independent_literal_scores'] == []
    assert post['scope']['private_or_wholly_withheld_ninth_read'] is False
    assert post['trial']['language_conditioned_recovery_gate'] == 'UNPASSED'
    assert terminal['private_key_plaintext_or_ninth_read'] is False
    assert terminal['full_size_language_recovery_gate_passed'] is False
    shape = post['trial']['metadata_checks']
    assert shape == {'fixed_public_topology_schedule_exact':True,
        'resource_accounting_shape_and_sum_consistent':True,'saved_advance_capture_rows':20,
        'all_advance_or_beam_or_dedup_work_independently_rebuilt':False}
    assert post['scope']['actual_Eye_inference_executed'] is post['scope']['all_nine_Eye_messages_solved'] is False
    summary = {'inference_status':inference['status'],'stop_reason':inference['stop_reason'],
        'candidate_count':len(candidates),'language_conditioned_recovery_gate':post['trial']['language_conditioned_recovery_gate'],
        'captured_work':work,'captured_elapsed_seconds':record['elapsed_seconds'],
        'private_or_ninth_read_by_postcheck':post['scope']['private_or_wholly_withheld_ninth_read']}
    assert archive['summary'] == summary
    return summary


def replay():
    assert ARCHIVE_SHA is not None, 'PREPARATION DRAFT: no result-dependent archive pin yet.'
    raw = ARCHIVE.read_bytes()  # Future default's sole data read.
    assert sha(raw) == ARCHIVE_SHA
    archive = json.loads(raw)
    assert archive['schema'] == 'adjacent_language_optional_archive_v1'
    members = archive['frozen_members']
    assert list(members) == PROSPECTIVE_NAMES
    assert archive['frozen_member_count'] == len(members)
    assert len(members) == 32 and archive['completed_trials'] == 1
    d = decode_members(members)
    hash_only = archive['binding_only_snapshot_hashes']
    assert hash_only[RAW] == RAW_SHA and hash_only[PRIVATE] == PRIVATE_SHA
    # Root chose omission after UNKNOWN; this does not make regeneration impossible.
    assert archive['private_evidence_policy'] == 'commitment_only; no private bytes embedded'
    assert archive['historical_random_Q_recovery_gate_passed'] is False
    assert archive['actual_Eye_inference_executed'] is archive['Eye_key_or_plaintext_recovered'] is False
    assert archive['all_nine_Eye_messages_unsolved'] is True
    assert archive['independent_post_check_complete'] is True
    assert archive['private_or_ninth_read_by_worker_or_postcheck'] is False
    assert archive['captured_runtime_work_or_all_applications_independently_regenerated'] is False
    recipe,source = check_preparation(members,d,hash_only)
    toy = fixed_rational_toy(d)
    summary = check_record(archive,members,d,hash_only)
    return {'status':'PASS; archive-only frozen language preparation/trial evidence and rational toy',
        'archive_sha256':ARCHIVE_SHA,'exact_byte_members_checked':len(members),
        'source_AST_metadata':source,'fixed_rational_toy':toy,'captured_trial':summary,
        'default_input_file_reads':1,'raw_corpus_or_private_live_read':False,
        'archived_Python_executed':False,'producer_or_peer_imported':False,
        'training_or_devscore_or_calibration_normalization_or_selection_regenerated':False,
        'key_generation_or_fixture_or_tiny_enumeration_or_beam_or_fullsize_replay_regenerated':False,
        'runtime_work_or_all_applications_regenerated':False,
        'all_nine_Eye_messages_unsolved':True}


if __name__ == '__main__':
    print(json.dumps(replay(),indent=2))
