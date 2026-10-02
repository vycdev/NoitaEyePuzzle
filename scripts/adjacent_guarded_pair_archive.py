"""Cheap frozen guarded-pair evidence replay, using exactly four input reads.

Archived sources are hashed and parsed as ASTs only. Full N83 fixedpoints and
operator controls remain captured independent evidence. No producer imports,
archived-source execution, solver, game files, key search or real propagation.
"""
from itertools import permutations, product
from pathlib import Path
import ast
import csv
import hashlib
import io
import json

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT/'results/adjacent_guarded_pair_attempt.json'
ARCHIVE_SHA = '91c9c08f28d41d22fcd0037b91a53b44233b3ab81c18c640a1f4b85a7c097ef5'
DEPENDENCIES = {
    'results/adjacent_guarded_return_attempt.json': 'd52fd4f8d2b67658d2bc7ee555d4f4bcb04188d11f78401db1807d0431eb4ba8',
    'results/adjacent_paired_return_attempt.json': '4fbfa715bc4b2bfd754f7c452a904cf5d443dc37199fa9cd9fdae44a29092d03',
}
RAW_SHA = '2388d9ba8e62a144f12a6fd9eb3a8ca5fcb94f709a57c9256be73c3cd1d05cd4'
RECIPE = 'scratch/coupled_guarded_gate/recipe.json'
RECIPE_SHA = '4b7d862f2d4b2d7bce7f357ff090e0fcc4533ec9da903e313805ef9eafd666bb'
ATTEMPT = 'scratch/coupled_guarded_gate/attempt.json'
ATTEMPT_SHA = '9386dfccef5db3bf508cce74453c29b1c551cc716008b5f0ac66aecb4ab2677e'
PREPARED = 'scratch/coupled_guarded_independent_prepared.json'
POST = 'scratch/coupled_guarded_independent_post.json'
BOOKS = {
    'contiguous_english27': list(range(27)),
    'contiguous_finnish30': list(range(30)),
    'ASCII32_uppercase_and_space': [0]+list(range(33, 59)),
    'raw_ASCII_uppercase_and_space_mod83': sorted({32}|{ord(c) % 83 for c in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'}),
    'arbitrary_unbounded_rank_alphabet': list(range(83)),
}
NAMES = ['East 1', 'West 1', 'East 2', 'West 2', 'East 3', 'West 3', 'East 4', 'West 4']


def sha(data):
    return hashlib.sha256(data).hexdigest()


def compact(value):
    return json.dumps(value, separators=(',', ':')).encode()


def decode_members(members):
    decoded = {}
    for path, item in members.items():
        assert path.startswith(('scratch/', 'scripts/')) and '..' not in Path(path).parts
        raw = item['utf8_exact_contents'].encode('utf-8')
        assert len(raw) == item['byte_length'] and sha(raw) == item['sha256']
        if path.endswith('.py'):
            ast.parse(raw)
        else:
            assert path.endswith('.json')
            decoded[path] = json.loads(raw)
    return decoded


def raw_structure():
    raw = (ROOT/'data/raw/ngraham_trigrams.csv').read_bytes()
    assert sha(raw) == RAW_SHA
    rows = list(csv.reader(io.StringIO(raw.decode('utf-8'))))
    assert rows[0][:2] == ['#', 'Pos']
    cipher = {row[1]: [int(v) for v in row[2:] if v][1:] for row in rows[1:9]}
    assert list(cipher) == NAMES and sum(map(len, cipher.values())) == 914
    assert all(a != b for seq in cipher.values() for a, b in zip(seq, seq[1:]))
    factors, windows = [], []
    events = sorted((name, i) for name, seq in cipher.items() for i in range(len(seq)))
    ids = {event: at for at, event in enumerate(events)}
    singles = single_rank_occurrences = single_guards = 0
    for name, seq in cipher.items():
        intervals = []
        for end, card in enumerate(seq):
            earlier = [i for i in range(end) if seq[i] == card]
            start = max(earlier) if earlier else None
            if end >= 2:
                factors.append(('two_gap', len(factors), [ids[name, end-1], ids[name, end]]))
            if start is not None:
                intervals.append((start, end, card))
                if end-start >= 3:
                    factors.append(('guarded_return', len(factors), [ids[name, i] for i in range(start+1, end+1)]))
                    singles += 1
                    single_rank_occurrences += end-start
                    single_guards += end-start-1
        for a, ap, A in sorted(intervals):
            for b, bp, B in sorted(intervals):
                if A != B and a < b < ap < bp and bp-a <= 12:
                    categories = ''.join('A' if c == A else 'B' if c == B else '.' for c in seq[a:bp+1])
                    windows.append({'message': name, 'indices': [a,b,ap,bp], 'tracked_cards': [A,B],
                        'span': bp-a, 'categories': categories,
                        'internal_two_gap_event_pairs': [[i-1,i] for i in range(a+2,bp+1)],
                        'observed_gap2_equalities': [seq[i] == seq[i-2] for i in range(a+2,bp+1)],
                        'anonymous_endpoint_guard_occurrences': sum(categories[i-a] == categories[i-a-2] == '.' for i in range(a+2,bp+1))})
    assert len(factors) == 1312 and singles == 414
    assert single_rank_occurrences == 12861 and single_guards == 12447
    assert sum(kind == 'two_gap' for kind, *_ in factors) == 898
    assert len(windows) == 34
    for ci, w in enumerate(windows):
        a, _, _, b = w['indices']
        factors.append(('guarded_pair', ci, [ids[w['message'], i] for i in range(a+1,b+1)]))
    assert len(factors) == 1346 and all(len(vs) == len(set(vs)) for _, _, vs in factors)
    return windows, factors


def emitted(deck, ranks):
    deck, output = list(deck), []
    for q in ranks:
        output.append(deck[q])
        deck = deck[q:]+deck[:q]
        deck[0], deck[1] = deck[1], deck[0]
    return output


def projections(words, length):
    return [set(word[i] for word in words) for i in range(length)]


def tiny_literal_proof():
    seq = [0,1,2,3,0,4,1]
    ds = [{0,2}, {0,2,4}, {0,2,3}, {0,2,3}, {0,2}, {2,3}]
    flags = [seq[i] == seq[i-2] for i in range(2,len(seq))]
    assert flags == [False]*5
    # Every old individual constraint already supports each input rank.
    for left, right in zip(ds, ds[1:]):
        pairs = [(p,q) for p,q in product(left,right)
                 if emitted([1,0,2,3,4], (p,q))[-1] != 0]
        assert projections(pairs, 2) == [left,right]
    for start, end in ((0,4), (1,6)):
        words = []
        for word in product(*ds[start:end]):
            out = [0]+emitted([1,0,2,3,4], word)
            if out[-1] == 0 and 0 not in out[1:-1] and all(out[i] != out[i-2] for i in range(2,len(out))):
                words.append(word)
        assert projections(words, end-start) == ds[start:end]
    plain_words, guarded_words, full_words = set(), set(), set()
    keys = checked = complete_paths = partial_paths = 0
    for tail in permutations(range(1,5)):
        deck = list(tail)
        deck.insert(1,0)
        keys += 1
        for word in product(*ds):
            checked += 1
            out = [0]+emitted(deck, word)
            categories = ''.join('A' if c == 0 else 'B' if c == 1 else '.' for c in out)
            if categories == 'AB..A.B':
                plain_words.add(word)
                if all(out[i] != out[i-2] for i in range(2,len(out))):
                    guarded_words.add(word)
                    partial_paths += 1
            if out == seq:
                complete_paths += 1
                full_words.add(word)
    assert keys == 24 and checked == 5184
    assert len(plain_words) == 6 and projections(plain_words,6) == ds
    assert len(guarded_words) == 4
    keep = projections(guarded_words,6)
    assert keep == ds[:3]+[{2,3}]+ds[4:]
    assert complete_paths == 1 and full_words == {(2,2,0,2,0,2)}
    assert full_words <= guarded_words
    bad = sorted(word for word in plain_words if word[3] == 0)
    assert bad == [(0,2,2,0,0,2), (2,0,3,0,0,2)]
    # Both bad old-pair paths require q4=q5=0, contradicting observed D!=E.
    assert all(word[3] == word[4] == 0 for word in bad)
    return {'N': 5, 'ciphertext': seq, 'later_rank_domains': [sorted(d) for d in ds],
        'all_old_guarded_single_two_gap_plain_pair_projections_unchanged': True,
        'normalized_post_A_fullkeys': keys, 'rank_words_per_key': 216,
        'literal_complete_key_rankword_checks': checked, 'old_plain_pair_rankwords': len(plain_words),
        'guarded_partial_rankwords': len(guarded_words), 'partial_key_rank_paths': partial_paths,
        'fully_labeled_key_rank_paths': complete_paths, 'true_rank_word': [2,2,0,2,0,2],
        'guarded_pair_supports': [sorted(d) for d in keep],
        'removed_body_event': 4, 'removed_fourth_later_rank_q4': 0,
        'removed_zero_based_rank_word_index': 3, 'all_true_ranks_retained': True}


def matrix_primitives():
    def transposed(u):
        return 1-u if u < 2 else u
    def apply(state, q, n, inverse=False):
        mask = (1 << n)-1
        out = 0
        for x in range(n):
            row = (state >> (x*n)) & mask
            if inverse:
                row = (row & ~3) | ((row & 1) << 1) | ((row & 2) >> 1)
                row = ((row << q) & mask) | (row >> (n-q))
                destination = (transposed(x)+q) % n
            else:
                row = (row >> q) | ((row & ((1 << q)-1)) << (n-q))
                row = (row & ~3) | ((row & 1) << 1) | ((row & 2) >> 1)
                destination = transposed((x-q) % n)
            out |= row << (destination*n)
        return out
    checked = mixed = 0
    for n in (3,5,7):
        for q in range(n):
            for x in range(n):
                for y in range(n):
                    before = 1 << (x*n+y)
                    expected = 1 << (transposed((x-q) % n)*n+transposed((y-q) % n))
                    assert apply(before,q,n) == expected
                    assert apply(expected,q,n,True) == before
                    checked += 1
            state = sum(1 << (x*n+y) for x in range(n) for y in range(n) if x != y and (x+2*y+q) % 3)
            expected = sum(1 << (transposed((x-q) % n)*n+transposed((y-q) % n))
                           for x in range(n) for y in range(n) if state & (1 << (x*n+y)))
            assert apply(state,q,n) == expected and apply(expected,q,n,True) == state
            mixed += 1
    assert checked == 495 and mixed == 15
    return {'tiny_sizes': [3,5,7], 'singleton_state_rank_checks': checked,
            'mixed_distinct_state_checks': mixed, 'full_N83_basis_recomputed': False}


def replay():
    raw = ARCHIVE.read_bytes()
    assert sha(raw) == ARCHIVE_SHA and b'\r' not in raw
    archive = json.loads(raw)
    assert archive['schema'] == 'adjacent_guarded_pair_optional_archive_v1'
    assert archive['actual_Eye_guarded_pair_inference_executed']
    assert archive['independent_resets_no_motifs'] and not archive['ninth_used_for_inference']
    assert not archive['actual_Eye_key_search_executed'] and not archive['key_or_plaintext_recovered']
    assert not archive['solution_or_new_model_exclusion_claimed']
    members, decoded = {}, {}
    assert [(d['path'],d['sha256']) for d in archive['dependencies']] == list(DEPENDENCIES.items())
    for dep in archive['dependencies']:
        raw = (ROOT/dep['path']).read_bytes()
        assert sha(raw) == dep['sha256'] and b'\r' not in raw
        prior = json.loads(raw)
        assert not prior['key_or_plaintext_recovered']
        prior_members = prior['frozen_members']
        assert len(prior_members) == dep['member_count']
        for path, digest in dep['member_bindings'].items():
            assert prior_members[path]['sha256'] == digest
        assert not set(members) & set(prior_members)
        members.update(prior_members)
        decoded.update(decode_members(prior_members))
    new = archive['frozen_members']
    assert len(new) == archive['frozen_member_count'] == 15 and not set(new) & set(members)
    members.update(new)
    decoded.update(decode_members(new))
    assert len(members) == 54
    assert members[RECIPE]['sha256'] == archive['frozen_recipe_sha256'] == RECIPE_SHA
    assert members[ATTEMPT]['sha256'] == archive['frozen_attempt_sha256'] == ATTEMPT_SHA
    recipe, attempt = decoded[RECIPE], decoded[ATTEMPT]
    assert decoded['scratch/coupled_guarded_gate/started.json'] == {'recipe_sha256': RECIPE_SHA, 'single_frozen_attempt': True}
    assert attempt['recipe_sha256'] == RECIPE_SHA and attempt['single_frozen_attempt']
    assert attempt['no_rank_word_or_key_search'] and not attempt['key_or_plaintext_recovered']
    for field in ('owner_hashes', 'frozen_dependencies'):
        for path, digest in recipe[field].items():
            assert members[path]['sha256'] == digest
    assert recipe['source_sha256'] == archive['raw_corpus_sha256'] == RAW_SHA
    assert recipe['size'] == archive['size'] == 83 and recipe['events'] == archive['first8_training_events'] == 914
    assert recipe['books'] == BOOKS and list(recipe['books']) == list(BOOKS)
    assert recipe['training_names'] == NAMES and recipe['no_adjacent_ciphertext_repeats_checked']
    for field in ('common_reset_assumed','literal_prefix_ranks_linked','motif_or_source_crib_assumed','ninth_used_for_inference'):
        assert recipe[field] is False
    windows, factors = raw_structure()
    assert windows == recipe['paired_window_selection']
    assert recipe['factor_counts'] == {'two_gap':898,'guarded_return':414,'guarded_pair':34}
    assert sum(w['span'] for w in windows) == recipe['paired_rank_occurrences'] == archive['paired_rank_occurrences'] == 320
    assert sum(len(w['observed_gap2_equalities']) for w in windows) == recipe['paired_internal_guard_occurrences'] == archive['paired_internal_guard_occurrences'] == 286
    assert sum(w['anonymous_endpoint_guard_occurrences'] for w in windows) == recipe['paired_anonymous_endpoint_guard_occurrences'] == archive['anonymous_endpoint_guard_occurrences'] == 110
    assert archive['unchanged_two_gap_factors'] == 898 and archive['unchanged_guarded_single_returns'] == 414
    assert archive['same_paired_windows_strengthened'] == 34
    assert recipe['paired_one_sweep_rank_row_upper_bound_per_full83_book'] == 53120
    assert recipe['maximum_local_guarded_state_bits'] == max(w['span'] for w in windows)*83**3
    previous = decoded['scratch/joint_chain_return_gate/attempt.json']
    assert previous['recipe_sha256'] == members['scratch/joint_chain_return_gate/recipe.json']['sha256']
    assert len(previous['results']) == len(recipe['initial_baselines']) == len(attempt['results']) == 5

    pre, post = decoded[PREPARED], decoded[POST]
    assert pre['status'].startswith('PASS') and post['status'].startswith('PASS')
    assert pre['recipe_sha256'] == post['recipe_sha256'] == RECIPE_SHA
    assert post['attempt_sha256'] == ATTEMPT_SHA and post['precheck_sha256'] == members[PREPARED]['sha256']
    assert pre['source_bindings'] == post['source_bindings']
    for path, digest in pre['source_bindings'].items():
        assert members[path]['sha256'] == digest
    assert pre['owner_hashes'] == recipe['owner_hashes'] and pre['frozen_dependencies'] == recipe['frozen_dependencies']
    assert pre['no_owner_or_peer_imports'] and not pre['actual_new_Eye_propagation_or_future_attempt_read']
    assert post['no_owner_or_peer_imports_or_producer_rerun']
    assert post['all_old_bindings_books_skips_guards_every_support_trace_final_masks_exact']
    assert post['work_counters_verified'] is False
    assert pre['raw_structure_only'] == {'events':914,'two_gap':898,'guarded_returns':414,'guarded_pairs':34,'paired_rank_occurrences':320,'paired_guards':286,'anonymous_endpoint_guards':110}
    assert archive['saved_independent_audits'] == {'operator':'scratch/coupled_bitset_independent.json','whole_procedure_precheck':PREPARED,'complete_real_postcheck':POST}

    summary = []
    schedule = [(k,ci) for k,ci,_ in factors]
    for prior, baseline, actual, audit in zip(previous['results'],recipe['initial_baselines'],attempt['results'],post['audits']):
        name = prior['book']
        assert name == baseline['book'] == actual['book'] == audit['book']
        assert baseline['previous_guarded_filter_executed'] == prior['actual_guarded_filter_executed'] == actual['actual_coupled_guarded_filter_executed']
        if not actual['actual_coupled_guarded_filter_executed']:
            assert name == 'contiguous_english27' and audit['old_rejection_skip_exact']
            assert actual['outcome'] == baseline['outcome'] == 'already_rejected_by_old_baseline'
            summary.append({'book':name,'guarded_pair_filter_executed':False,'outcome':actual['outcome'],'new_model_exclusion':False})
            continue
        result = actual['result']
        masks = baseline['final_domain_masks']
        assert masks == prior['result']['final_domain_masks'] == result['final_domain_masks']
        assert len(masks) == 914 and all(0 < m < 1 << 83 for m in masks)
        assert sha(compact(masks)) == baseline['final_domain_masks_sha256'] == audit['final_masks_sha256']
        assert result['outcome'] == baseline['previous_outcome'] == audit['outcome'] == 'incomplete_nonempty_domains'
        assert result['sweeps'] == audit['sweeps'] == 1 and not result['reductions']
        assert audit['reduction_entries'] == audit['additional_domain_values_removed'] == 0 and not audit['new_exclusion']
        apps = result['applications']
        assert len(apps) == audit['every_application_including_unchanged_exact'] == 1346
        assert [(a['kind'],a['constraint']) for a in apps] == schedule
        assert all(a['sweep'] == 1 and len(a['supports_sha256']) == 64 and all(c in '0123456789abcdef' for c in a['supports_sha256']) for a in apps)
        assert sha(compact(apps)) == audit['applications_sha256']
        before = sum(m.bit_count() for m in masks)
        summary.append({'book':name,'guarded_pair_filter_executed':True,'baseline_domain_values':before,'final_domain_values':before,'additional_domain_values_removed':0,'additional_reductions':0,'sweeps':1,'applications':1346,'outcome':result['outcome'],'new_model_exclusion':False})
    assert [r['book'] for r in summary] == list(BOOKS) and summary == archive['summary']
    assert sum(r.get('applications',0) for r in summary) == 5384

    owner_plant = recipe['controls']['whole_original_N83_plant']
    plant = pre['whole_N83_plant']
    assert owner_plant['fixture_sha256'] == plant['fixture_sha256'] == members['scratch/adjacent_matched_crib/private_fixture.json']['sha256']
    assert owner_plant['training_events'] == plant['events'] == 914
    assert owner_plant['selected_pairs'] == plant['selected_pairs'] == 56
    assert owner_plant['true_ranks_all_retained'] and plant['all_true_ranks_retained']
    assert not owner_plant['private_key_seed_truth_ninth_supplied_to_inference_arguments'] and not plant['key_truth_seed_ninth_supplied_to_whole_filters']
    assert owner_plant['sweeps'] == plant['sweeps'] == 1 and owner_plant['reductions'] == plant['new_reductions'] == 0
    assert owner_plant['final_domain_masks_sha256'] == plant['final_masks_sha256']
    assert owner_plant['applications_sha256'] == plant['every_application_sha256']
    assert not recipe['controls']['actual_eye_guarded_pair_inference_executed']

    operator = decoded['scratch/coupled_bitset_independent.json']
    design = decoded['scratch/coupled_bitset_design_result.json']
    design_recipe = decoded['scratch/coupled_bitset_design_recipe.json']
    assert operator['status'].startswith('PASS') and design['status'].startswith('PASS')
    assert operator['source_sha256'] == members['scratch/coupled_bitset_independent.py']['sha256']
    assert operator['owner_source_sha256'] == design['source_sha256'] == design_recipe['source_sha256'] == members['scratch/coupled_bitset_design.py']['sha256']
    assert operator['owner_result_sha256'] == members['scratch/coupled_bitset_design_result.json']['sha256']
    assert design['recipe_sha256'] == members['scratch/coupled_bitset_design_recipe.json']['sha256']
    assert not operator['owner_or_peer_modules_imported'] and not operator['actual_Eye_data_read_or_inferred']
    assert design['no_producer_imports'] and not design['real_inputs_read'] and not design['actual_eye_propagation_run']
    assert operator['matrix_controls']['N83_basis_mappings'] == 571787
    assert next(r for r in design['permutation_basis'] if r['N'] == 83)['complete_states_times_ranks'] == 571787
    assert operator['matrix_controls']['all_row_column_rotations_swaps_inverse_exact']
    assert operator['matrix_controls']['diagonal_distinctness_cardinality_and_roundtrip_preserved']
    tiny = tiny_literal_proof()
    assert tiny['guarded_pair_supports'] == operator['tiny_separation']['guarded_pair_supports'] == design['strict_separation']['guarded_pair_supports']
    assert operator['tiny_separation']['partial_observation_rankword_count'] == tiny['guarded_partial_rankwords'] == 4
    assert operator['tiny_separation']['fully_specified_cipher_true_rankwords'] == [tiny['true_rank_word']]
    assert operator['tiny_separation']['partial_observation_not_claimed_equal_fully_specified_cipher']
    assert recipe['controls']['strict_separation']['true_ranks_all_retained']
    assert recipe['controls']['strict_separation']['full_keys'] == tiny['normalized_post_A_fullkeys'] == 24
    assert recipe['controls']['strict_separation']['full_rank_words'] == tiny['literal_complete_key_rankword_checks'] == 5184
    return {'archive_sha256':ARCHIVE_SHA,'new_frozen_members_verified':15,
        'total_exact_members_with_dependencies':54,'input_file_reads':4,
        'raw_windows_verified':34,'raw_internal_guard_occurrences':286,'raw_anonymous_endpoint_guard_occurrences':110,
        'captured_every_real_application_verified_by_frozen_independent_postcheck':5384,
        'saved_summary_verified':summary,'tiny_literal_proof_recomputed':tiny,
        'small_matrix_primitives_recomputed':matrix_primitives(),
        'archived_python_executed':False,'producer_imported':False,
        'full_N83_propagation_or_operator_census_regenerated':False,
        'saved_real_work_counters_independently_verified':False,
        'actual_Eye_key_search':False,'key_or_plaintext_recovered':False}


if __name__ == '__main__':
    print(json.dumps(replay(),indent=2))
