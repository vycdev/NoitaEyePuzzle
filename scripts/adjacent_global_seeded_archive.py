"""Safe stdlib replay of ONE captured global seeded synthetic calibration.

Read only this optional archive and its exact optional34 dependency. Hash and
AST checks never execute/import archived code. Recheck binding/configuration/
record/audit summaries and one fixed N5 union/alias/cache-value control. Do not
repeat saved traversals, operator requests, N83 inference or timing/work counts.
"""
from collections import deque
from itertools import product
from pathlib import Path
import ast
import hashlib
import json

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT/'results/adjacent_global_seeded_attempts.json'
ARCHIVE_SHA = '35317c3c1a1942f7f576c60d4157a066ec7d4e4d3e344522c2c7fbb103b0856e'
PRIOR = ROOT/'results/adjacent_seeded_frontier_attempts.json'
PRIOR_SHA = '13a69c116700fce9d5508c3f1311d1218fd5c3ffe3f7e8d14e2f8a9e4503b749'
LOCAL_NAMES = [
    'scratch/global_seeded_design.md', 'scratch/global_seeded_design.py',
    'scratch/global_seeded_design_recipe.json', 'scratch/global_seeded_design_result.json',
    'scratch/global_seeded_independent.json', 'scratch/global_seeded_independent.py',
    'scratch/global_seeded_trial.md', 'scratch/global_seeded_trial.py',
    'scratch/global_seeded_trial_controls.json', 'scratch/global_seeded_trial_independent_precheck.json',
    'scratch/global_seeded_trial_independent_precheck.py', 'scratch/global_seeded_trial_postcheck.json',
    'scratch/global_seeded_trial_postcheck.py', 'scratch/global_seeded_trial_postcheck_frozen.json',
    'scratch/global_seeded_trial_preflight_recipe.json', 'scratch/global_seeded_trial_recipe.json',
    'scratch/global_seeded_trial_result.json', 'scratch/global_seeded_trial_root_admission.json',
    'scratch/global_seeded_trial_root_terminal.json', 'scratch/global_seeded_trial_started.json',
    'scratch/seeded_support_cache_design.md', 'scratch/seeded_support_cache_design.py',
    'scratch/seeded_support_cache_design_recipe.json', 'scratch/seeded_support_cache_design_result.json',
    'scratch/seeded_support_cache_independent.json', 'scratch/seeded_support_cache_independent.py',
]
OWNER = 'scratch/global_seeded_trial.py'
RECIPE = 'scratch/global_seeded_trial_recipe.json'
PRE = 'scratch/global_seeded_trial_preflight_recipe.json'
CONTROL = 'scratch/global_seeded_trial_controls.json'
PRECHECK = 'scratch/global_seeded_trial_independent_precheck.json'
POST = 'scratch/global_seeded_trial_postcheck.json'
POST_SOURCE = 'scratch/global_seeded_trial_postcheck.py'
POST_FREEZE = 'scratch/global_seeded_trial_postcheck_frozen.json'
RESULT = 'scratch/global_seeded_trial_result.json'
STARTED = 'scratch/global_seeded_trial_started.json'
ADMISSION = 'scratch/global_seeded_trial_root_admission.json'
TERMINAL = 'scratch/global_seeded_trial_root_terminal.json'
RECIPE_SHA = 'fe39a7b9c699986c677e62c98af71f07812903b2ab6b72ba1654c2595e6abaf8'
RESULT_SHA = '937ea491830ded577c9d3f9a512f20e51f40df26e6af031e64fe999ae70ea196'
POST_SHA = 'b5bea0de33828122669c04b63b74d3420e652029671f3b82fd203346dce7660e'
TRAIN = ['east1', 'west1', 'east2', 'west2', 'east3', 'west3', 'east4', 'west4']
Q = [0]+list(range(33, 59))


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def digest(value):
    return sha(json.dumps(value, sort_keys=True, separators=(',', ':')).encode())


def decode_members(members):
    decoded = {}
    for name, item in members.items():
        assert not Path(name).is_absolute() and '..' not in Path(name).parts
        assert name.startswith(('scripts/', 'scratch/', 'notes/', 'data/', 'results/'))
        assert set(item) == {'sha256', 'byte_length', 'utf8_exact_contents'}
        raw = item['utf8_exact_contents'].encode()
        assert sha(raw) == item['sha256'] and len(raw) == item['byte_length'], name
        suffix = Path(name).suffix
        assert suffix in ['.py', '.json', '.md']
        if suffix == '.py':
            ast.parse(raw, filename=name)  # syntax only; no compile/exec/import
        elif suffix == '.json':
            decoded[name] = json.loads(raw)
    return decoded


def check_bindings(binding, members, protected):
    for name, expected in binding.items():
        if name in members:
            assert members[name]['sha256'] == expected, name
        else:
            # Exact dependency preserves these historical bindings without
            # embedding older archives. Current external files are not read.
            assert name in protected and protected[name] == expected, name


def closure(members, owner=OWNER, expected=9):
    pending, found = [owner], {}
    while pending:
        name = pending.pop()
        if name in found:
            continue
        found[name] = members[name]['sha256']
        for node in ast.walk(ast.parse(members[name]['utf8_exact_contents'])):
            modules = ([alias.name for alias in node.names] if isinstance(node, ast.Import)
                       else [node.module] if isinstance(node, ast.ImportFrom) and node.module else [])
            for module in modules:
                paths = [base+module.replace('.', '/')+'.py' for base in ['scripts/', 'scratch/']]
                local = [path for path in paths if path in members]
                assert len(local) <= 1
                pending.extend(local)
    assert len(found) == expected
    return found


def check_design_evidence(decoded, members, protected):
    for prefix in ['global_seeded_design', 'seeded_support_cache_design']:
        recipe_name, result_name = 'scratch/'+prefix+'_recipe.json', 'scratch/'+prefix+'_result.json'
        recipe, result = decoded[recipe_name], decoded[result_name]
        assert result['status'].startswith('PASS') and result['recipe_sha256'] == members[recipe_name]['sha256']
        assert result['source_bindings'] == recipe['source_bindings']
        check_bindings(recipe['source_bindings'], members, protected)
    global_result = decoded['scratch/global_seeded_design_result.json']
    assert global_result['N83_or_Eye_trial_executed'] is False
    assert global_result['all_complete_literal_key_sets_retained_and_exact'] is True
    assert len(global_result['traversals']) == 4
    global_recipe = decoded['scratch/global_seeded_design_recipe.json']
    assert global_recipe['tiny_traversals'] == 20 and global_recipe['actual_Eye_or_N83_trial'] is False
    assert global_recipe['node_cap'] == 100000 and global_recipe['time_limit'] is None
    cache_recipe = decoded['scratch/seeded_support_cache_design_recipe.json']
    cache_result = decoded['scratch/seeded_support_cache_design_result.json']
    assert cache_recipe['capacity'] == 8 and cache_recipe['version'] == 'seeded-occurrence-relaxed-grouped-supports-v1'
    assert cache_recipe['no_outer_traversal_or_N83_or_Eye_trial'] is True
    assert cache_result['request_count'] == len(cache_recipe['requests']) == 144
    assert cache_result['distinct_pure_keys'] == 109 and cache_result['cached_output_immutable'] is True
    assert cache_result['no_outer_traversal_or_N83_or_Eye_trial'] is True
    for result_name, source_name, field in [
        ('scratch/global_seeded_independent.json', 'scratch/global_seeded_independent.py', 'source_sha256'),
        ('scratch/seeded_support_cache_independent.json', 'scratch/seeded_support_cache_independent.py', 'source_sha256'),
        (PRECHECK, 'scratch/global_seeded_trial_independent_precheck.py', 'auditor_source_sha256'),
        (POST, POST_SOURCE, 'auditor_source_sha256'),
    ]:
        audit = decoded[result_name]
        assert audit['status'].startswith('PASS') and audit[field] == members[source_name]['sha256']
        check_bindings(audit['bindings'], members, protected)
    independent_global = decoded['scratch/global_seeded_independent.json']
    assert independent_global['ordinary_set_captured_support_calls_exact'] == 140
    assert independent_global['literal_complete_keys_enumerated'] == 384
    assert independent_global['N83_or_Eye_input_or_trial_executed'] is False
    independent_cache = decoded['scratch/seeded_support_cache_independent.json']
    assert independent_cache['ordinary_set_occurrence_and_grouped_outputs_exact'] == 144
    assert independent_cache['actual_pure_cache_get_calls_only'] == 445
    assert independent_cache['N83_calibration_or_Eye_input_or_core_edit'] is False
    # All saved suites and audits above are captured evidence. None is rerun.


def check_configuration(archive, prior, members, decoded, protected):
    recipe, preflight, controls, precheck = [decoded[name] for name in [RECIPE, PRE, CONTROL, PRECHECK]]
    assert members[RECIPE]['sha256'] == RECIPE_SHA
    assert recipe['source_bindings'] == closure(members)
    assert recipe['source_bindings'] == preflight['source_bindings'] == controls['source_bindings'] == precheck['source_bindings']
    assert recipe['evidence_bindings'] == preflight['evidence_bindings'] == controls['evidence_bindings']
    for section in ['source_bindings', 'evidence_bindings', 'public_source_input_hashes', 'protected_core_hashes']:
        check_bindings(recipe[section], members, protected)
    assert recipe['preflight_sha256'] == members[PRE]['sha256'] == controls['preflight_sha256']
    assert recipe['controls_sha256'] == members[CONTROL]['sha256']
    assert precheck['recipe_sha256'] == RECIPE_SHA and precheck['owner_imports_or_suites_or_N83_constructor_or_traversal_or_Eye_search_executed'] is False
    assert recipe['protected_core_hashes'] == protected == archive['captured_protected_core_hashes']
    assert recipe['seed'] == 8305102 and recipe['size'] == 83
    assert recipe['one_future_trial_only'] is True and recipe['N83_search_executed'] is False and recipe['eye_inference_executed'] is False
    assert recipe['future_exact_command'] == 'python -X utf8 scratch/global_seeded_trial.py --run-plant'
    assert recipe['global_rank_domains_mutated'] is True and recipe['future_supports_marked_used'] is False
    old_recipe = decoded['scratch/coupled_frontier_search_recipe.json']
    expected_input = {'size': 83, 'training_ciphertext': old_recipe['training_ciphertext'],
        'training_specs': old_recipe['training_specs'], 'allowed_ranks': Q,
        'support_bound': None, 'normalize_common_first': True, 'node_limit': 100000,
        'time_limit': None, 'solution_limit': 1, 'cache_limit': 4096,
        'known_key': None, 'numeric_plaintext': None, 'ninth_ciphertext': None, 'variant': 'cached_global_joint'}
    assert recipe['inference_input'] == expected_input and digest(expected_input) == recipe['inference_input_sha256']
    cipher, specs = expected_input['training_ciphertext'], expected_input['training_specs']
    assert list(cipher) == TRAIN == recipe['training_message_names']
    assert sum(map(len, cipher.values())) == 914 == recipe['training_events']
    assert sum(s['length'] for s in specs) == 122 == recipe['training_suffix_columns']
    assert all(s['reference'][0] in cipher and s['other'][0] in cipher for s in specs)
    assert recipe['withheld_names'] == ['east5'] and 'east5' not in cipher
    assert recipe['withheld_ciphertext_sha256'] == old_recipe['withheld_ciphertext_sha256']
    assert recipe['structural_windows'] == old_recipe['structural_windows'] and len(recipe['structural_windows']) == 31
    assert digest(recipe['structural_windows']) == recipe['structural_windows_sha256']
    assert recipe['static_indexed_frontier_window_occurrences'] == 108
    assert sum(recipe['static_suffix_length_histogram'].values()) == 108
    assert recipe['constructor_logical_support_requests'] == 0 and all(v == 0 for v in recipe['constructor_search_stats'].values())
    assert recipe['known_key_or_numeric_plaintext_supplied_to_inference'] is recipe['ninth_supplied_to_inference'] is False
    assert controls['status'].startswith('PASS') and controls['N83_or_Eye_search_executed'] is False
    assert len(controls['tiny_traversals']) == len(preflight['fixtures']) == 4
    assert preflight['tiny_traversals'] == 8 and preflight['tiny_modes'] == ['uncached_global_joint', 'cached_global_joint']
    assert preflight['trial_cache_limit'] == 4096 and preflight['tiny_cache_limit'] == 8
    assert controls['no_time_or_fixture_or_search_cap_tuning'] is True
    assert prior['same_session_child_trial_executed'] is False
    return recipe


def check_record(archive, members, decoded, recipe):
    started, result, admission, terminal, post, frozen = [decoded[name] for name in [STARTED, RESULT, ADMISSION, TERMINAL, POST, POST_FREEZE]]
    assert members[RESULT]['sha256'] == RESULT_SHA and members[POST]['sha256'] == POST_SHA
    assert started == {'recipe_sha256': RECIPE_SHA, 'independent_precheck_sha256': members[PRECHECK]['sha256'],
        'variant': 'cached_global_joint', 'run_consumed': True}
    assert admission['recipe_sha256'] == RECIPE_SHA
    assert admission['independent_precheck_sha256'] == members[PRECHECK]['sha256']
    assert admission['preexecution_post_freeze_sha256'] == members[POST_FREEZE]['sha256']
    assert admission['node_limit'] == 100000 and admission['cache_limit'] == 4096 and admission['exact_file_bindings_verified'] == 35
    assert admission['real_Eye_inference_admitted'] is False
    assert terminal['terminal_exit_code'] == 0 and terminal['N83_rerun'] is False
    assert terminal['result_sha256'] == members[RESULT]['sha256'] and terminal['started_sha256'] == members[STARTED]['sha256']
    assert result['recipe_sha256'] == RECIPE_SHA and result['variant'] == 'cached_global_joint' and result['seed'] == 8305102
    assert result['known_key_or_numeric_plaintext_supplied_to_inference'] is result['eye_inference_executed'] is False
    inference = result['inference']
    assert inference['status'] == terminal['status'] == 'unknown' and inference['stop_reason'] == terminal['stop_reason'] == 'node_limit'
    assert inference['search_exhausted'] is False and inference['solutions'] == result['validation'] == []
    assert terminal['candidate_count'] == 0 and terminal['fullsize_recovery_gate_passed'] is False
    assert inference['statistics'] == terminal['statistics'] == post['trial']['captured_statistics']
    assert inference['global_seeded_work'] == terminal['global_seeded_work'] == post['trial']['captured_global_work']
    assert inference['support_cache_work'] == terminal['support_cache_work'] == post['trial']['captured_cache_work']
    assert inference['actual_support_kernel_work'] == terminal['actual_support_kernel_work'] == post['trial']['captured_kernel_work']
    assert result['elapsed_seconds'] == post['trial']['captured_elapsed_seconds']
    stats, work, cache = inference['statistics'], inference['global_seeded_work'], inference['support_cache_work']
    assert stats['search_nodes'] == 100000 and stats['processed_trie_edges'] == 140773
    assert stats['maximum_assigned_cards'] == 30 and stats['terminal_permutations_checked'] == 0
    assert work['tokens_removed'] == 3175 and work['rank_values_removed'] == 465251
    assert cache == {'logical_requests': 93934, 'misses': 2028, 'maximum_entries': 2028, 'hits': 91906}
    assert inference['logical_support_requests'] == cache['logical_requests'] == cache['misses']+cache['hits']
    assert inference['global_seeded_mode'] == 'joint' and inference['support_cache_enabled'] is True
    assert inference['global_domains_mutated_by_seeded_filter'] is True and inference['cached_token_images_or_ready_states'] is False
    assert inference['training_message_names'] == TRAIN and inference['training_window_specs'] == recipe['inference_input']['training_specs']
    assert inference['training_events'] == 914 and inference['paired_window_columns'] == 122
    assert inference['size'] == 83 and inference['declared_allowed_ranks'] == Q
    assert inference['support_bound'] is None and inference['terminal_permutation_limit'] == 100000
    assert inference['normalized_common_first_card'] == 69
    assert inference['structural_crossed_windows'] == 31 and inference['indexed_frontier_window_occurrences'] == 108
    assert 'descendant choices may differ' in inference['mrv_policy']
    assert post['auditor_frozen_manifest_sha256'] == members[POST_FREEZE]['sha256']
    assert post['bindings'] == frozen['bindings']
    assert post['started_sha256'] == members[STARTED]['sha256'] and post['result_sha256'] == RESULT_SHA
    assert frozen['auditor_source_sha256'] == members[POST_SOURCE]['sha256']
    assert frozen['trial_records_absent_at_freeze'] is True and post['one_admitted_trial_record_pair_read_once'] is True
    assert post['trial']['inference_status'] == 'unknown' and post['trial']['candidate_count'] == 0
    assert post['trial']['conditional_literal_validation'] == [] and post['trial']['calibration_recovery_gate'] == 'UNPASSED'
    assert post['trial']['synthetic_key_and_heldout_tail_recovered'] is False
    assert post['trial']['metadata_checks']['kernel_supports_or_application_counters_independently_rebuilt'] is False
    assert len(inference['captured_global_calls']) == post['trial']['metadata_checks']['saved_capture_metadata_rows'] == 20
    assert post['scope']['actual_Eye_inference_executed'] is post['scope']['all_nine_Eye_messages_solved'] is False
    assert post['scope']['owner_or_peer_imports'] is post['scope']['N83_search_or_constructor_or_kernel_executed'] is False
    assert post['independently_reconstructed_public_plant']['complete_digest'] == recipe['original_private_plant_sha256']
    assert frozen['original_complete_plant_digest_independently_reconstructed'] == recipe['original_private_plant_sha256']
    scope = [{'name': 'east5', 'entire_ciphertext_absent_from_inference': True,
        'events': 113, 'longest_prefix_shared_with_training': 20, 'events_beyond_shared_prefix': 93,
        'tail_events_beyond_shared_prefix': 93, 'all_comparisons_involving_this_message_omitted_from_inference': True}]
    assert result['heldout_scope'] == post['heldout_scope_independently_exact'] == frozen['expected_heldout_scope'] == scope
    summary = {'variant': 'cached_global_joint', 'status': 'unknown', 'stop_reason': 'node_limit',
        'search_exhausted': False, 'search_nodes': 100000, 'processed_edges': 140773,
        'maximum_assigned_cards': 30, 'terminal_permutations_checked': 0, 'candidate_count': 0,
        'captured_elapsed_seconds': result['elapsed_seconds'], 'captured_global_work': work,
        'captured_cache_work': cache, 'captured_kernel_work': inference['actual_support_kernel_work']}
    assert archive['summary'] == summary
    return summary


def aliases(values):
    names, out = {}, []
    for value in values:
        if value not in names:
            names[value] = len(names)
        out.append(names[value])
    return tuple(out)


def pure_key(n, mode, x, y, previous, categories, boundary, guards, classes, masks, first_union):
    return ('seeded-occurrence-relaxed-grouped-supports-v1', n, mode, x, y, previous,
        categories, bool(boundary), tuple(bool(g) for g in guards), aliases(classes), tuple(masks), first_union)


def cheap_fixed_control():
    # Existing N5 ABCAB seed, materialized anew here. Only 18 literal words;
    # neither the archived traversal nor any support kernel is invoked.
    words = []
    for word in product([2, 3, 4], [0, 2, 3], [0, 4]):
        deck, emitted = deque(range(5)), [0, 1]
        for q in word:
            emitted.append(deck[q])
            deck.rotate(-q)
            a, b = deck.popleft(), deck.popleft()
            deck.appendleft(a)
            deck.appendleft(b)
        if emitted[2] not in [0, 1] and emitted[3:] == [0, 1] and all(emitted[i] != emitted[i-2] for i in range(2, 5)):
            words.append(word)
    assert words == [(2, 3, 0), (3, 2, 0)]
    by_candidate = {q: {word[1] for word in words if word[0] == q} for q in [2, 3]}
    assert by_candidate == {2: {3}, 3: {2}}
    assert set.union(*by_candidate.values()) == {2, 3} and not set.intersection(*by_candidate.values())
    topology = aliases([71, 19, 71, 6])
    assert topology == (0, 1, 0, 2) == aliases([8, 4, 8, 2])
    supports = [12, 5, 8, 20]
    grouped = [31]*3
    for cls, mask in zip(topology, supports):
        grouped[cls] &= mask
    assert grouped == [8, 5, 20]
    parameters = [5, 'joint', 0, 1, 0, '.AB', False, (False, False), (71, 19, 71), (28, 13, 17), 12]
    base = pure_key(*parameters)
    renamed = parameters[:]
    renamed[8] = (8, 4, 8)
    assert pure_key(*renamed) == base
    changes = [6, 'single', 2, 3, 2, '..B', True, (True, False), (71, 19, 6), (24, 13, 17), 4]
    for at, value in enumerate(changes):
        altered = parameters[:]
        altered[at] = value
        assert pure_key(*altered) != base
    # Immutable cache value alone, no LRU work-count replay or kernel call.
    value = (tuple(supports), tuple(grouped))
    memo = {base: value}
    obtained = memo[pure_key(*renamed)]
    mutation_rejected = False
    try:
        obtained[0][0] = 0
    except TypeError:
        mutation_rejected = True
    assert mutation_rejected and memo[base] == value
    token_image = lambda deck, ranks: sorted(deck[q] for q in ranks)
    assert token_image([0, 1, 2, 3, 4], [2, 3]) == [2, 3]
    assert token_image([4, 3, 2, 1, 0], [2, 3]) == [1, 2]
    return {'status': 'PASS', 'fixed_literal_words_checked': 18, 'valid_words': [list(w) for w in words],
        'candidate_union_required': True, 'alias_grouping_checked': True,
        'class_renaming_preserves_key': True, 'complete_key_fields_distinguished': 11,
        'immutable_cached_value_checked': True, 'token_images_depend_on_current_deck': True,
        'saved_suites_or_N83_or_timing_regenerated': False}


def replay():
    raw, prior_raw = ARCHIVE.read_bytes(), PRIOR.read_bytes()
    assert sha(raw) == ARCHIVE_SHA and sha(prior_raw) == PRIOR_SHA
    archive, prior = json.loads(raw), json.loads(prior_raw)
    assert archive['schema'] == 'adjacent_global_seeded_optional_archive_v1'
    assert archive['dependency'] == {'path': 'results/adjacent_seeded_frontier_attempts.json',
        'sha256': PRIOR_SHA, 'frozen_member_count': 43}
    local, older = archive['frozen_members'], prior['frozen_members']
    assert list(local) == LOCAL_NAMES and len(local) == archive['frozen_member_count'] == 26
    assert len(older) == prior['frozen_member_count'] == 43 and not set(local) & set(older)
    decoded = decode_members(older)
    decoded.update(decode_members(local))
    prior_closure = closure(older, owner='scratch/coupled_frontier_search.py', expected=6)
    assert prior_closure == decoded['scratch/coupled_frontier_search_recipe.json']['source_bindings']
    members = {**older, **local}
    protected = prior['captured_protected_core_hashes']
    assert archive['protected_hash_bindings_without_embedded_bytes'] == prior['protected_hash_bindings_without_embedded_bytes']
    check_design_evidence(decoded, members, protected)
    recipe = check_configuration(archive, prior, members, decoded, protected)
    check_bindings(decoded[POST_FREEZE]['bindings'], members, protected)
    summary = check_record(archive, members, decoded, recipe)
    assert archive['consumed_variants'] == ['cached_global_joint']
    for field in ['actual_Eye_inference_executed', 'ninth_supplied_to_inference', 'Eye_key_or_plaintext_recovered',
        'calibration_recovery_gate_passed', 'synthetic_candidate_returned', 'same_session_child_trial_executed',
        'uncached_or_global_single_N83_trial_executed', 'captured_runtime_and_work_measurements_independently_regenerated']:
        assert archive[field] is False
    assert archive['all_nine_Eye_messages_unsolved'] is archive['independent_post_check_complete'] is True
    assert archive['descendant_MRV_may_change'] is True
    prior_joint = next(row for row in prior['summary'] if row['variant'] == 'joint')
    assert archive['captured_prior_joint_comparison'] == {'status': prior_joint['status'],
        'search_nodes': prior_joint['search_nodes'], 'processed_edges': prior_joint['processed_edges'],
        'maximum_assigned_cards': prior_joint['maximum_assigned_cards'],
        'equivalent_traversal_or_coverage': False, 'same_session_throughput_comparison': False}
    cheap = cheap_fixed_control()
    assert cheap == archive['default_fixed_control']
    return {'status': 'PASS; optional global seeded archive, exact bytes/bindings/captured summaries and fixed cheap control',
        'archive_sha256': sha(raw), 'dependency_sha256': sha(prior_raw),
        'local_frozen_members': 26, 'dependency_frozen_members': 43, 'resolved_member_hashes': 69,
        'owner_repository_import_closure': 9, 'dependency_repository_import_closure': 6, 'consumed_trials': 1,
        'captured_independent_audits': 4, 'summary': summary,
        'calibration_recovery_gate': 'UNPASSED', 'all_nine_Eye_messages_unsolved': True,
        'default_fixed_control': cheap,
        'captured_audits_not_reexecuted': True, 'search_or_kernel_or_suite_executed': False,
        'archived_python_executed': False, 'producer_imported': False,
        'large_search_regenerated': False, 'saved_traversal_regenerated': False,
        'kernel_census_regenerated': False, 'time_telemetry_regenerated': False,
        'N83_search_executed': False, 'archived_source_AST_only': True,
        'captured_runtime_and_work_measurements_independently_regenerated': False,
        'scope': 'UNKNOWN synthetic capacity record only; cumulative producer work is not unique global-domain reduction; changed descendant MRV prevents equivalent traversal/coverage claims.'}


if __name__ == '__main__':
    print(json.dumps(replay(), indent=2))
