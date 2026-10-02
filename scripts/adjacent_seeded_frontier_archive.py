"""Safe replay of captured seeded-frontier calibration evidence.

Read only the optional archive. Parse archived sources as ASTs, verify exact
bytes and bindings, reconstruct the structural window index, and recompute
one tiny ABCAB literal proof. Never import or execute archived code, repeat
search, enumerate the saved operator census, or access a game.
"""
from collections import Counter, deque
from itertools import permutations, product
from pathlib import Path
import ast
import hashlib
import json

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT/'results/adjacent_seeded_frontier_attempts.json'
ARCHIVE_SHA = '13a69c116700fce9d5508c3f1311d1218fd5c3ffe3f7e8d14e2f8a9e4503b749'
RECIPE = 'scratch/coupled_frontier_search_recipe.json'
RECIPE_SHA = '50de1e33096c00da06954cbf5b636f04cac1b95b5d90a0a23c624e088f4b3f8f'
CONTROLS = 'scratch/coupled_frontier_search_controls.json'
CONTROLS_SHA = '5496151b7fc914e997e11815f0b3f50ef72281c9b8412baa69c42839106c1f21'
PREFLIGHT = 'scratch/coupled_frontier_search_preflight_recipe.json'
MANIFEST = 'scratch/coupled_frontier_search_preflight_manifest.json'
OWNER = 'scratch/coupled_frontier_search.py'
OWNER_SHA = 'ccec2e607a658355be99899cee8a5017ba4a4b420544ddbd19c4ac6b730eaabe'
PRECHECK = 'scratch/coupled_frontier_search_independent_precheck.json'
PRECHECK_SHA = 'c7cf73abff54d6ddfb0b13bf4bba41587985416a4ed7422bc7f097e33825f171'
SEPARATION = 'scratch/coupled_frontier_search_independent_separation.json'
POST = 'scratch/coupled_frontier_search_independent_post.json'
POST_SOURCE = 'scratch/coupled_frontier_search_independent_post.py'
POST_FREEZE = 'scratch/coupled_frontier_search_independent_post_frozen.json'
POST_SOURCE_SHA = '1e1073e702c880f0d7b14993515b6f5e2780e8e64bcecf2c1a85d9a051d0a331'
POST_FREEZE_SHA = 'fb28bc1bde6197ce93904d2317664567de0bd957980c2dacdf6cc2dc4ec226a1'
POST_SHA = '9e40efa7d1c7a21d5cd65abeebb2e06672b07d534533d0e5b8941326eb4727ad'
BASELINE = 'results/adjacent_lazy_lookahead_attempts.json'
BASELINE_SHA = '4aba8fe5bcb4246d4bd54d0b030902e7a0d94c74b8fa3fc8732aecbaa1478775'
PUBLIC_INPUTS = {'data/derived/messages.json', 'results/nonlinear_feedback.json'}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def digest(value):
    return sha(json.dumps(value, sort_keys=True, separators=(',', ':')).encode())


def members_decode(members):
    decoded = {}
    for name, member in members.items():
        assert name.startswith(('scratch/', 'scripts/', 'notes/', 'results/', 'data/'))
        assert '..' not in Path(name).parts and not Path(name).is_absolute()
        raw = member['utf8_exact_contents'].encode('utf-8')
        assert len(raw) == member['byte_length'] and sha(raw) == member['sha256'], name
        suffix = Path(name).suffix
        assert suffix in ('.py', '.json', '.md')
        if suffix == '.py':
            ast.parse(raw)  # Syntax only. No compile/exec/import of this source.
        elif suffix == '.json':
            decoded[name] = json.loads(raw)
    return decoded


def source_closure(members):
    found, pending = {}, [OWNER]
    while pending:
        name = pending.pop()
        if name in found:
            continue
        member = members[name]
        found[name] = member['sha256']
        tree = ast.parse(member['utf8_exact_contents'])
        for node in ast.walk(tree):
            imports = [item.name for item in node.names] if isinstance(node, ast.Import) else (
                [node.module] if isinstance(node, ast.ImportFrom) and node.module else [])
            for module in imports:
                possible = [prefix+module.replace('.', '/')+'.py' for prefix in ('scripts/', 'scratch/')]
                resolved = [path for path in possible if path in members]
                assert len(resolved) <= 1
                pending.extend(resolved)
    return found


def check_binding_map(binding, members):
    for name, expected in binding.items():
        assert name in members and members[name]['sha256'] == expected, name


def selected_windows(cipher):
    """Independent per-card occurrence lists; deterministic producer row order."""
    output = []
    for name, seq in cipher.items():
        positions = {}
        for event, card in enumerate(seq):
            positions.setdefault(card, []).append(event)
        returns = sorted((a, b, card) for card, times in positions.items() for a, b in zip(times, times[1:]))
        for a, ap, A in returns:
            for b, bp, B in returns:
                if A != B and a < b < ap < bp and bp-a <= 12:
                    output.append({'message': name, 'indices': [a, b, ap, bp], 'tracked_cards': [A, B]})
    return output


def check_recipe(archive, members, decoded):
    recipe, controls, preflight, manifest, precheck = (decoded[path] for path in (RECIPE, CONTROLS, PREFLIGHT, MANIFEST, PRECHECK))
    for name, expected in ((RECIPE, RECIPE_SHA), (CONTROLS, CONTROLS_SHA), (OWNER, OWNER_SHA), (PRECHECK, PRECHECK_SHA), (BASELINE, BASELINE_SHA)):
        assert members[name]['sha256'] == expected
    closure = source_closure(members)
    assert len(closure) == 6 and closure == recipe['source_bindings'] == controls['source_bindings'] == preflight['source_bindings']
    assert closure == precheck['complete_local_import_closure']
    assert recipe['control_result_sha256'] == CONTROLS_SHA
    assert precheck['status'].startswith('PASS') and not precheck['producer_controls_or_N83_or_Eye_search_executed']
    check_binding_map(recipe['source_bindings'], members)
    check_binding_map(recipe['public_source_input_hashes'], members)
    assert set(recipe['public_source_input_hashes']) == PUBLIC_INPUTS
    check_binding_map(precheck['bindings'], members)
    check_binding_map(manifest['frozen_member_hashes'], members)
    protected = recipe['protected_core_hashes']
    assert protected == controls['protected_core_hashes'] == manifest['protected_core_hashes_unchanged']
    assert protected == archive['captured_protected_core_hashes']
    # Large previous archives are preserved as exact captured hash bindings.
    # Their bytes/current files are not read or independently rechecked here.
    omitted = {}
    for name, expected in protected.items():
        if name in members:
            assert members[name]['sha256'] == expected
        else:
            omitted[name] = expected
    assert omitted == archive['protected_hash_bindings_without_embedded_bytes']
    assert recipe['seed'] == 8305102 and recipe['size'] == 83
    assert recipe['allowed_ranks'] == [0]+list(range(33, 59))
    assert recipe['node_limit'] == 100000 and recipe['time_limit'] is None and recipe['solution_limit'] == 1
    assert recipe['support_bound'] is None and recipe['normalize_common_first']
    assert recipe['baseline_mrv'] and recipe['hall_filter'] and recipe['degree_order'] and recipe['latent_child'] and recipe['matching']
    assert not recipe['global_rank_domains_mutated'] and not recipe['persistent_cache']
    assert not recipe['known_key_or_numeric_plaintext_supplied_to_inference'] and not recipe['ninth_supplied_to_inference']
    assert not recipe['N83_search_executed'] and not recipe['eye_inference_executed']
    cipher, specs = recipe['training_ciphertext'], recipe['training_specs']
    assert len(cipher) == 8 and list(cipher) == recipe['training_message_names']
    assert sum(map(len, cipher.values())) == 914
    assert digest(cipher) == recipe['training_ciphertext_sha256']
    assert digest(specs) == recipe['training_specs_sha256']
    assert sum(s['length'] for s in specs) == recipe['training_suffix_columns'] == 122
    assert len(recipe['withheld_names']) == 1 and recipe['withheld_names'][0] not in cipher
    assert all(a != b for seq in cipher.values() for a, b in zip(seq, seq[1:]))
    windows = selected_windows(cipher)
    assert windows == recipe['structural_windows'] and digest(windows) == recipe['structural_windows_sha256']
    lengths = Counter(bp-k+1 for row in windows for _, b, ap, bp in [row['indices']] for k in range(b+1, ap+1))
    assert len(windows) == 31 and sum(lengths.values()) == recipe['static_indexed_frontier_window_occurrences'] == 108
    assert {str(k): v for k, v in sorted(lengths.items())} == recipe['static_suffix_length_histogram']
    assert controls['status'].startswith('PASS') and not controls['N83_search_executed'] and not controls['eye_inference_executed']
    assert controls['kernel_controls']['all_exact'] and controls['kernel_controls']['seeded_literal_projection_cases'] == 320
    assert controls['kernel_controls']['literal_rank_words'] == 7680
    assert len(controls['complete_small_traversals']) == 4
    assert sum(len(row['variants']) for row in controls['complete_small_traversals']) == 12
    assert precheck['all_saved_captured_seeded_calls_exact'] == 88
    assert all(v['exact_complete_key_set'] for row in controls['complete_small_traversals'] for v in row['variants'])
    for row in controls['complete_small_traversals']:
        exact = sorted(row['literal_exact_keys_in_engine_frame'])
        for variant in row['variants']:
            run = variant['inference']
            assert run['search_exhausted']
            assert sorted(s['initial_token_order'] for s in run['solutions']) == exact
            assert run['baseline_exposed_MRV_scores_preserved']
            assert not run['global_domains_mutated_by_seeded_filter']
    return {'bound_import_sources': len(closure), 'public_generation_inputs_bound': 2,
            'structural_windows_recomputed': len(windows), 'indexed_occurrences_recomputed': sum(lengths.values()),
            'suffix_length_histogram': dict(sorted(lengths.items())), 'captured_small_traversals_bound': 12,
            'captured_operator_projection_cases_not_regenerated': 320,
            'captured_pruner_call_audits_not_regenerated': 88,
            'protected_prior_hash_bindings_without_embedded_bytes': len(omitted)}


def literal_update(deck, q):
    out = deque(deck)
    out.rotate(-q)
    a, b = out.popleft(), out.popleft()
    out.appendleft(a)
    out.appendleft(b)
    return tuple(out)


def abcab_literal_control():
    """24 normalized complete keys and18 literal rankwords; no solver/DP."""
    N, cipher, categories = 5, [0, 1, 2, 0, 1], '.AB'
    domains = [{2, 3, 4}, {0, 2, 3}, {0, 4}]
    initial = tuple(range(N))  # Exact current deck after virtual A, real B0.
    a_supports, b_supports, joint_supports = ([set() for _ in domains] for _ in range(3))
    joint_words, bad_a, bad_b = [], [], []
    words = list(product(*[sorted(domain) for domain in domains]))
    for word in words:
        deck, history = initial, [0, 1]
        a_ok = b_ok = guard_ok = True
        for q, label in zip(word, categories):
            item = deck[q]
            a_ok &= (item == 0) == (label == 'A')
            b_ok &= (item == 1) == (label == 'B')
            guard_ok &= item != history[-2]
            history.append(item)
            deck = literal_update(deck, q)
        for target, accepted in ((a_supports, a_ok and guard_ok), (b_supports, b_ok and guard_ok),
                                 (joint_supports, a_ok and b_ok and guard_ok)):
            if accepted:
                for i, q in enumerate(word):
                    target[i].add(q)
        if a_ok and guard_ok and word[0] == 4:
            bad_a.append(list(word))
        if b_ok and guard_ok and word[0] == 4:
            bad_b.append(list(word))
        if a_ok and b_ok and guard_ok:
            joint_words.append(list(word))
    assert len(words) == 18 and a_supports == b_supports == domains
    assert joint_supports == [{2, 3}, {2, 3}, {0}]
    assert joint_words == [[2, 3, 0], [3, 2, 0]] and bad_a == [[4, 0, 4]] and bad_b == [[4, 3, 4]]
    old_candidates = []
    for q in sorted(domains[0]):
        after = literal_update(initial, q)
        if after.index(0) in domains[1]:
            old_candidates.append(q)
    assert old_candidates == [2, 3, 4]
    binary_supports = []
    for left, right in zip(domains, domains[1:]):
        supported_left, supported_right = set(), set()
        for p, q in product(sorted(left), sorted(right)):
            deck = literal_update(tuple(range(N)), 0)
            deck = literal_update(deck, p)
            if deck[q] != 0:
                supported_left.add(p)
                supported_right.add(q)
        assert supported_left == left and supported_right == right
        binary_supports.append([sorted(supported_left), sorted(supported_right)])
    keys, valid = [], 0
    for tail in permutations(range(1, N)):
        key = (0,)+tail
        deck = literal_update(key, 0)
        ranks = []
        for card in cipher[1:]:
            q = deck.index(card)
            ranks.append(q)
            deck = literal_update(deck, q)
        if ranks[0] != 0:
            continue
        passed = all(q in domain for q, domain in zip(ranks[1:], domains))
        row = {'key': list(key), 'later_ranks': ranks, 'valid': passed, 'C_token': key.index(2)}
        keys.append(row)
        valid += passed
    assert len(keys) == 6 and valid == 4
    assert all(row['valid'] == (row['C_token'] in (2, 3)) for row in keys)
    return {'N': N, 'ciphertext': cipher, 'categories': categories,
            'initial_suffix_domains': [sorted(d) for d in domains],
            'single_A_supports': [sorted(d) for d in a_supports], 'single_B_supports': [sorted(d) for d in b_supports],
            'joint_supports': [sorted(d) for d in joint_supports], 'joint_literal_words': joint_words,
            'two_gap_binary_supports': binary_supports,
            'old_immediate_child_candidates': old_candidates, 'bad_candidate_A_literal_paths': bad_a,
            'bad_candidate_B_literal_paths': bad_b, 'all_six_prefix_compatible_complete_keys': keys,
            'normalized_complete_keys_checked': 24, 'rankwords_checked': len(words),
            'valid_prefix_keys': valid, 'invalid_token4_keys_rejected': 2,
            'strict_over_full_unary_single_GAC': True}


def check_tiny(saved, recomputed):
    assert saved['status'].startswith('PASS') and saved['N'] == recomputed['N'] == 5
    assert saved['ciphertext'] == recomputed['ciphertext'] and saved['suffix_categories'] == recomputed['categories']
    assert saved['initial_suffix_domains'] == recomputed['initial_suffix_domains']
    assert saved['seeded_single_A_supports'] == recomputed['single_A_supports']
    assert saved['seeded_single_B_supports'] == recomputed['single_B_supports']
    for name in ('joint_supports', 'joint_literal_words', 'old_immediate_child_candidates',
                 'bad_candidate_A_literal_paths', 'bad_candidate_B_literal_paths', 'all_six_prefix_compatible_complete_keys'):
        assert saved[name] == recomputed[name]
    assert saved['full_seeded_single_unary_GAC_fixedpoint_unchanged']
    assert saved['two_gap_binary_GAC_fixedpoint_unchanged']
    assert saved['binary_supports'] == recomputed['two_gap_binary_supports']
    assert saved['all_normalized_complete_keys_checked'] == 24 and saved['valid_prefix_compatible_keys'] == 4
    assert saved['strict_vs_full_seeded_single_GAC_and_existing_child_filter']
    assert saved['no_search_or_calibration_or_Eye_data'] and saved['no_owner_or_peer_imports']


def captured_baseline(decoded):
    old = decoded[BASELINE]
    assert old['original_records_and_source_hashes_preserved'] and old['original_timings_not_regenerated']
    found = [row for row in old['attempts'] if row['label'] == 'N83_optimized_baseline_MRV_100k']
    assert len(found) == 1
    saved, run = found[0], found[0]['record']['inference']
    assert found[0]['record']['case'] == 'plant' and found[0]['record']['seed'] == 8305102
    assert run['status'] == 'unknown' and not run['search_exhausted'] and not run['solutions']
    assert run['baseline_exposed_MRV_scores_preserved'] and run['latent_child_arc_consistency']
    assert run['statistics']['search_nodes'] == 100000 and run['statistics']['processed_trie_edges'] == 210307
    assert run['statistics']['maximum_assigned_cards'] == 51
    assert saved['elapsed_seconds_observed_in_original_stdout'] == 40.566
    return {'status': 'unknown', 'search_nodes': 100000, 'processed_edges': 210307,
            'maximum_assigned_cards': 51, 'original_observed_seconds': 40.566,
            'original_producer_source_sha256': saved['record']['source_sha256'],
            'timing_regenerated': False, 'same_session_throughput_comparison': False}


def check_captured_audits(archive, members, decoded):
    for result_path, source_path in archive['saved_independent_audits'].items():
        result = decoded[result_path]
        assert result['status'].startswith('PASS'), result_path
        assert result['source_sha256'] == members[source_path]['sha256']
        if 'bindings' in result:
            check_binding_map(result['bindings'], members)
        if 'own_seeded_kernel_sha256' in result:
            assert result['own_seeded_kernel_sha256'] == members['scratch/coupled_frontier_independent.py']['sha256']
    assert PRECHECK in archive['saved_independent_audits'] and SEPARATION in archive['saved_independent_audits']
    assert POST in archive['saved_independent_audits']
    post, freeze = decoded[POST], decoded[POST_FREEZE]
    assert members[POST_SOURCE]['sha256'] == POST_SOURCE_SHA
    assert members[POST_FREEZE]['sha256'] == POST_FREEZE_SHA
    assert members[POST]['sha256'] == POST_SHA
    assert freeze['auditor_source_sha256'] == post['source_sha256'] == POST_SOURCE_SHA
    assert post['freeze_sha256'] == POST_FREEZE_SHA and post['recipe_sha256'] == RECIPE_SHA
    assert freeze['bindings'] == post['bindings']
    assert freeze['recipe_source_bindings'] == decoded[RECIPE]['source_bindings']
    assert not freeze['trial_result_files_read'] and not freeze['N83_search_or_owner_work_executed']
    assert post['only_single_and_joint_consumed_child_not_rerun']
    assert not post['owner_or_peer_module_imported_or_search_rerun']
    assert post['captured_counters_not_every_application_audited']
    assert post['synthetic_key_seed_rank_truth_withheld_used_only_after_inference_for_validation']
    assert [row['variant'] for row in post['records']] == ['single', 'joint']
    for row in post['records']:
        mode = row['variant']
        started_path = f'scratch/coupled_frontier_search_{mode}_started.json'
        result_path = f'scratch/coupled_frontier_search_{mode}_result.json'
        saved = decoded[result_path]
        assert row['started_sha256'] == members[started_path]['sha256']
        assert row['result_sha256'] == members[result_path]['sha256']
        assert row['status'] == saved['inference']['status']
        assert row['candidate_count'] == len(saved['inference']['solutions'])
        assert row['search_exhausted'] == saved['inference']['search_exhausted']
        assert row['stop_reason'] == saved['inference']['stop_reason']
        assert row['all_source_training_prior_cap_configuration_metadata_exact']
        assert not row['runtime_counters_independently_reconstructed']
        assert row['captured_telemetry'] == {'elapsed_seconds': saved['elapsed_seconds'],
            'statistics': saved['inference']['statistics'], 'seeded_frontier_work': saved['inference']['seeded_frontier_work']}
        assert saved['heldout_scope'] == post['heldout_scope_independently_exact']
    assert archive['independent_post_check_complete']


def check_captured_design(members, decoded):
    for result_path, source_path in (
        ('scratch/coupled_frontier_design_result.json', 'scratch/coupled_frontier_design.py'),
        ('scratch/coupled_frontier_design_strict_result.json', 'scratch/coupled_frontier_design_strict.py')):
        result = decoded[result_path]
        assert result['status'].startswith('PASS') and result['source_sha256'] == members[source_path]['sha256']
        assert not result['real_eye_inputs_read'] and not result['calibration_inputs_read']
        assert not result['lazy_search_instantiated_or_run'] and not result['owner_modules_imported_or_executed']
        assert result['ordered_seed_materialized_control_cases'] == 160
        if 'read_only_source_bindings' in result:
            check_binding_map(result['read_only_source_bindings'], members)
    check_binding_map(decoded['scratch/coupled_frontier_design_recipe.json']['source_bindings'], members)
    check_binding_map(decoded['scratch/coupled_frontier_design_strict_recipe.json']['source_bindings'], members)
    assert decoded['scratch/coupled_frontier_design_strict_result.json']['full_unary_seeded_single_fixedpoint_equals_joint']


def trial_summary(archive, members, decoded):
    """Captured counters/elapsed time: checks metadata only, never rerun search."""
    rows = []
    for mode in ('single', 'joint'):
        started = decoded[f'scratch/coupled_frontier_search_{mode}_started.json']
        saved = decoded[f'scratch/coupled_frontier_search_{mode}_result.json']
        assert started == {'recipe_sha256': RECIPE_SHA, 'variant': mode, 'run_consumed': True}
        assert saved['recipe_sha256'] == RECIPE_SHA and saved['variant'] == mode and saved['seed'] == 8305102
        assert not saved['known_key_or_numeric_plaintext_supplied_to_inference'] and not saved['eye_inference_executed']
        run = saved['inference']
        assert run['seeded_frontier_mode'] == mode and run['size'] == 83
        assert run['baseline_exposed_MRV_scores_preserved'] and not run['global_domains_mutated_by_seeded_filter']
        assert run['training_events'] == 914 and run['paired_window_columns'] == 122
        assert run['declared_allowed_ranks'] == [0]+list(range(33, 59)) and run['support_bound'] is None
        assert run['structural_crossed_windows'] == 31 and run['indexed_frontier_window_occurrences'] == 108
        assert run['statistics']['search_nodes'] <= 100000
        assert run['status'] in ('unknown', 'sat')
        if run['status'] == 'unknown':
            assert not run['search_exhausted'] and not run['solutions'] and not saved['validation']
            assert run['stop_reason'] == 'node_limit' and run['statistics']['search_nodes'] == 100000
        else:
            assert archive['independent_candidate_and_heldout_validation_complete']
            assert run['solutions'] and saved['validation']
        assert isinstance(saved['elapsed_seconds'], (int, float)) and saved['elapsed_seconds'] >= 0
        work = run['seeded_frontier_work']
        assert all(isinstance(v, int) and v >= 0 for v in work.values())
        rows.append({'variant': mode, 'status': run['status'],
                     'search_exhausted': run['search_exhausted'], 'search_nodes': run['statistics']['search_nodes'],
                     'processed_edges': run['statistics']['processed_trie_edges'],
                     'maximum_assigned_cards': run['statistics']['maximum_assigned_cards'],
                     'candidate_count': len(run['solutions']), 'captured_elapsed_seconds': saved['elapsed_seconds'],
                     'captured_frontier_work': work})
    assert not any('coupled_frontier_search_child_started' in name or 'coupled_frontier_search_child_result' in name for name in members)
    return rows


def replay():
    raw = ARCHIVE.read_bytes()
    assert sha(raw) == ARCHIVE_SHA and b'\r' not in raw
    archive = json.loads(raw)
    assert archive['schema'] == 'adjacent_seeded_frontier_optional_archive_v1'
    assert archive['consumed_variants'] == ['single', 'joint']
    assert not archive['actual_Eye_inference_executed'] and not archive['ninth_supplied_to_inference']
    assert not archive['calibration_recovery_gate_passed'] and archive['all_nine_Eye_messages_unsolved']
    assert not archive['synthetic_candidate_returned'] and not archive['Eye_key_or_plaintext_recovered']
    members = archive['frozen_members']
    assert len(members) == archive['frozen_member_count']
    decoded = members_decode(members)
    bindings = check_recipe(archive, members, decoded)
    check_captured_design(members, decoded)
    check_captured_audits(archive, members, decoded)
    tiny = abcab_literal_control()
    check_tiny(decoded[SEPARATION], tiny)
    baseline, summary = captured_baseline(decoded), trial_summary(archive, members, decoded)
    assert baseline == archive['captured_prior_child_baseline'] and summary == archive['summary']
    return {'archive_sha256': ARCHIVE_SHA, 'frozen_members_verified': len(members),
            'bindings_and_selection': bindings, 'tiny_ABCAB_literal_proof_recomputed': tiny,
            'captured_trial_summary_verified': summary, 'captured_prior_child_telemetry': baseline,
            'captured_independent_audits_bound': len(archive['saved_independent_audits']),
            'archived_python_executed': False, 'producer_imported': False,
            'large_search_or_saved_small_traversals_regenerated': False, 'operator_census_regenerated': False,
            'N83_counter_or_runtime_measurements_regenerated': False,
            'actual_Eye_inference': False, 'Eye_messages_solved': False}


if __name__ == '__main__':
    print(json.dumps(replay(), indent=2))
