"""Replay captured finite prefix screens without executing archived code.

Stdlib only. No game access, compiler, archived imports, count regeneration,
source-word export, or Eye-key inference. Public candidate extensions are
regenerated; the two large source counts remain explicitly captured evidence.
"""
from __future__ import annotations
import ast
from collections import Counter, deque
import csv
import hashlib
import io
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT/'results/adjacent_prefix_capacity_attempts.json'
ARCHIVE_SHA = '6f2a6018d7b16a39f42128d02708c4fa44ddd9c326a485c3ba12c322e6a15780'
ENGLISH = ('uppercase_ascii_letters_only', 'uppercase_ascii_nonletter_runs_space')
FINNISH = ('finnish_letters', 'finnish_spaces', 'folded_ascii_letters', 'folded_ascii_spaces')
sha = lambda data: hashlib.sha256(data).hexdigest()
blob = lambda value: (json.dumps(value, indent=2)+'\n').encode('utf-8')


def canonical(values):
    seen = {}
    return [seen.setdefault(value, len(seen)) for value in values]


def materialized(ranks, initial=None):
    deck, outputs = deque(range(83) if initial is None else initial), []
    for rank in ranks:
        deck.rotate(-rank)
        outputs.append(deck[0])
        deck[0], deck[1] = deck[1], deck[0]
    return canonical(outputs)


def family(size):
    return [{'map_id': ('plus' if sign == 1 else 'minus')+'_b%02d' % offset,
             'offset': offset, 'sign': sign}
            for sign in (1, -1) for offset in range(83)
            if 0 not in [(offset+sign*j) % 83 for j in range(size)]]


def normalize_origins(book):
    text, origins = [], []
    for at, original in enumerate(book):
        for char in original.upper():
            char = {'\u00c5': 'A', '\u00c4': 'A', '\u00d6': 'O'}.get(char, char)
            if 'A' <= char <= 'Z':
                text.append(char); origins.append(at)
    return ''.join(text), origins


def replay():
    raw_archive = ARCHIVE.read_bytes()
    assert sha(raw_archive) == ARCHIVE_SHA
    archive = json.loads(raw_archive)
    assert archive['schema'] == 'adjacent_prefix_capacity_attempts_v1'
    saved, parsed, python_files = archive['frozen_artifacts'], {}, 0
    assert len(saved) == 31 and not any(name.endswith('.exe') for name in saved)
    for name, artifact in saved.items():
        raw = artifact['utf8_exact_contents'].encode('utf-8')
        assert sha(raw) == artifact['sha256'] and len(raw) == artifact['byte_length'], name
        if artifact['kind'] == 'py':
            ast.parse(artifact['utf8_exact_contents'], filename=name); python_files += 1
        elif artifact['kind'] == 'json':
            parsed[name] = json.loads(raw)
        else:
            assert artifact['kind'] in ('cpp', 'md')
    public = archive['public_references']
    assert set(public) == {'data/raw/ngraham_trigrams.csv', 'data/raw/gutenberg_45046_finnish.txt',
                           'results/adjacent_local_family_attempt.json', 'results/adjacent_local_gram_attempt.json'}
    reference_bytes = {}
    for name, binding in public.items():
        raw = (ROOT/name).read_bytes()
        assert sha(raw) == binding['sha256'] and len(raw) == binding['byte_length']
        reference_bytes[name] = raw

    def data(path):
        return parsed[path]

    def binding(path, required):
        path = path.replace('\\', '/')
        assert re.fullmatch('[0-9a-f]{64}', required)
        if path in saved: assert saved[path]['sha256'] == required
        elif path in public: assert public[path]['sha256'] == required
        else: assert path.endswith('.exe'), path  # Hash recorded historically; no executable is opened.

    raw_eyes = reference_bytes['data/raw/ngraham_trigrams.csv']
    rows = list(csv.reader(io.StringIO(raw_eyes.decode('utf-8'))))[1:]
    bodies = {row[1]: [int(x) for x in row[2:] if x][1:] for row in rows}
    assert list(bodies) == ['East 1', 'West 1', 'East 2', 'West 2', 'East 3', 'West 3', 'East 4', 'West 4', 'East 5']
    assert [len(x) for x in bodies.values()] == [98, 102, 117, 101, 136, 123, 118, 119, 113]
    trio = list(bodies)[:3]
    target = canonical(bodies[trio[0]][:24])
    assert all(bodies[name][:24] == bodies[trio[0]][:24] for name in trio) and len(set(target)) == 20
    witnesses = [{'message': name, 'body_zero_based_indices': [i-2, i-1, i],
                  'full_zero_based_indices': [i-1, i, i+1], 'ciphertext': sequence[i-2:i+1]}
                 for name, sequence in list(bodies.items())[:8] for i in range(2, len(sequence))
                 if sequence[i] == sequence[i-2]]
    assert len(witnesses) == 5 and witnesses[0]['ciphertext'] == [12, 21, 12]
    assert all(a != b for sequence in list(bodies.values())[:8] for a, b in zip(sequence, sequence[1:]))
    literal_pairs = [(a, b) for a in range(83) for b in range(83) if materialized([0, a, b]) == [0, 1, 0]]
    assert literal_pairs == [(a, 0 if a == 0 else 84-a) for a in range(83) if a != 1]

    # Preserve and regenerate the ORIGINAL English bound, never the current replacement file.
    ep = 'scratch/adjacent_prefix24/'
    bound = data(ep+'normalization_bound_input.json')
    binding(ep+'normalization_bound_input_source.py', bound['source_sha256'])
    assert saved[ep+'normalization_bound_input.json']['sha256'] == 'afb80c73a9b5021df67004f624cc6ab5075b818da3b0b71554be3a22ed48c7aa'
    assert bound['raw_corpus_sha256'] == sha(raw_eyes)
    assert bound['referenced_local_capacity_archive_sha256'] == public['results/adjacent_local_family_attempt.json']['sha256']
    assert bound['observed_return_witnesses'] == witnesses
    assert bound['training_messages'] == list(bodies)[:8] and bound['training_events'] == 914
    assert bound['ninth_used_in_bound'] is False and bound['common_normalized_alphabet_across_training_bodies_required'] is True
    assert bound['reset_common_key_or_motif_equality_needed'] is False
    expected_cases, retained = [], {}
    for policy in ENGLISH:
        kept = []
        for model in family(26):
            letters = [(model['offset']+model['sign']*j) % 83 for j in range(26)]
            allowed = sorted(letters+([0] if policy == ENGLISH[1] else []))
            pairs = [[a, b] for a, b in literal_pairs if a in allowed and b in allowed and (a, b) != (0, 0)]
            status = 'not_excluded_by_this_bound' if pairs else 'excluded'
            expected_cases.append({**model, 'letter_ranks': letters, 'normalization': policy,
                                   'allowed_ranks': allowed, 'consecutive_zero_ranks_permitted': False,
                                   'admissible_two_gap_return_pairs': pairs, 'global_normalized_alphabet_status': status,
                                   'contradiction_witness': None if pairs else witnesses[0]})
            if pairs: kept.append(model)
        retained[policy] = kept
        assert len(kept) == 52
        assert bound['case_counts'][policy] == {'excluded': 62, 'not_excluded_by_this_bound': 52}
    assert bound['cases'] == expected_cases and bound['maps_tested'] == 114 and bound['normalization_map_cases'] == 228

    er, ec = data(ep+'recipe.json'), data(ep+'assessment.json')
    binding('scratch/adjacent_prefix24_assess.py', er['source_sha256'])
    binding('scripts/adjacent_local_gram_probe.py', er['helper_sha256'])
    binding(ep+'normalization_bound_input.json', er['bound_result_sha256'])
    assert ec['recipe'] == er and ec['recipe_sha256'] == saved[ep+'recipe.json']['sha256']
    assert er['target'] == target and er['window_length'] == 24 and er['maps'] == retained
    assert er['normalizations'] == list(ENGLISH) and er['physical_first_rank_omitted_from_local_tail'] is True
    assert er['maps_pruned_only_by_preexisting_global_normalized_alphabet_bound'] == 62
    assert er['source_binding']['english_cells_evaluated'] == 3706
    assert er['source_binding']['translation_sha256'] == '65bf2afded9ffaccb402eeae58685378448cf605c00ec0217d6da19869e9bc06'
    prior = json.loads(reference_bytes['results/adjacent_local_gram_attempt.json'])
    prior_recipe = prior['frozen_artifacts']['recipe']
    prior_raw = prior_recipe['utf8_lf_contents'].encode('utf-8')
    assert sha(prior_raw) == prior_recipe['sha256'] and len(prior_raw) == prior_recipe['byte_length']
    assert er['source_binding'] == json.loads(prior_raw)['source_binding']
    assert [p['normalized_characters'] for p in er['pool_metadata']] == [86088, 100034]
    assert [p['distinct_exact24_grams'] for p in er['pool_metadata']] == [26555, 35553]
    assert [p['all24_character_offset_occurrences'] for p in er['pool_metadata']] == [30255, 41560]
    assert len(ec['policies']) == 2
    for policy, meta, recorded in zip(ENGLISH, er['pool_metadata'], ec['policies']):
        assert recorded['normalization'] == policy and len(recorded['maps']) == 52
        for model, row in zip(retained[policy], recorded['maps']):
            assert {k: row[k] for k in model} == model and row['distinct_grams_tested'] == meta['distinct_exact24_grams']
            assert row['target_matching_distinct_grams'] == row['target_matching_offset_occurrences'] == 0
            assert row['all_matching_gram_hashes_and_offset_metadata'] == []
    assert ec['all_frozen_source_map_cases_completed'] is True
    assert ec['source_or_rankword_exported'] is False and ec['actual_eye_key_inference'] is False and ec['plaintext_recovered'] is False
    pre, post = data(ep+'pre_audit.json'), data(ep+'post_audit.json')
    assert pre['passed'] is True and pre['pool_metadata'] == er['pool_metadata'] and pre['recipe_sha256'] == ec['recipe_sha256']
    assert post['passed'] is True and post['all104_map_rows_and_zero_counts_match'] is True
    assert post['assessment_sha256'] == saved[ep+'assessment.json']['sha256'] and post['recipe_sha256'] == ec['recipe_sha256']
    english_cases = sum(52*p['distinct_exact24_grams'] for p in er['pool_metadata'])
    assert english_cases == post['complete_distinct_map_gram_cases'] == 3229616
    assert data(ep+'started.json')['recipe_sha256'] == ec['recipe_sha256']

    fp = 'scratch/adjacent_finnish_prefix24/'
    fr, fc = data(fp+'recipe.json'), data(fp+'assessment.json')
    for path, field in [('scratch/adjacent_finnish_prefix24.py', 'source_sha256'),
                        ('scripts/whole_finnish_source_probe.py', 'helper_sha256'),
                        ('scratch/adjacent_prefix24_native.cpp', 'cpp_sha256')]: binding(path, fr[field])
    assert re.fullmatch('[0-9a-f]{64}', fr['executable_sha256'])
    assert fc['recipe'] == fr and fc['recipe_sha256'] == saved[fp+'recipe.json']['sha256']
    assert fr['target'] == target and fr['window_length'] == 24 and fr['normalizations'] == list(FINNISH)
    assert fr['raw_source_sha256'] == public['data/raw/gutenberg_45046_finnish.txt']['sha256'] and fr['raw_source_bytes'] == 539923
    assert fr['global_alphabet_bound_used_to_prune'] is False and fr['common_reset_or_common_map_between_messages_required'] is False
    assert fr['whole_archive_including_paratext'] is True and fr['literal_first_source_rank_is_free_in_local_capacity_check'] is True
    assert [p['distinct_exact24_grams'] for p in fr['pool_metadata']] == [409854, 475924, 409806, 475832]
    assert len(fc['policies']) == 4
    candidates, captured_rows = [], []
    for t, (policy, meta, recorded) in enumerate(zip(FINNISH, fr['pool_metadata'], fc['policies'])):
        size = 26 if policy.startswith('folded') else 29
        maps = family(size); assert fr['maps'][policy] == maps
        assert len(maps) == (114 if size == 26 else 108)
        assert recorded['normalization'] == policy and len(recorded['maps']) == len(maps)
        for m, (model, row) in enumerate(zip(maps, recorded['maps'])):
            assert {k: row[k] for k in model} == model and row['distinct_grams_tested'] == meta['distinct_exact24_grams']
            hits = row['all_matching_gram_hashes_and_offsets']
            assert len(hits) == row['target_matching_distinct_grams']
            assert row['target_matching_offset_occurrences'] == sum(h['offset_occurrences'] for h in hits)
            for hit in hits:
                assert hit['offset_occurrences'] == len(hit['all_normalized_offsets']) == len(hit['all_raw_origin_spans'])
                candidates.append({'policy': policy, **model, **hit})
            captured_rows.append((t, m, row))
    assert len(candidates) == 1 and candidates[0]['policy'] == 'folded_ascii_letters' and candidates[0]['map_id'] == 'plus_b55'
    assert fc['all444_map_policy_rows_completed'] is True and fc['source_text_or_rankwords_exported'] is False
    assert fc['eye_key_inference'] is False and fc['plaintext_recovered'] is False
    assert data(fp+'started.json')['recipe_sha256'] == fc['recipe_sha256']
    precheck = data('scratch/finnish_native_precheck.json')
    assert precheck['verdict'] == 'PASS' and precheck['no_full_source_match_count'] is True
    for name, required in precheck['frozen_hashes'].items(): binding(name, required)
    assert precheck['metadata']['all_distinct_map_gram_cases'] == 196626756
    ar, ac = data('scratch/finnish_absolute_audit.recipe.json'), data('scratch/finnish_absolute_audit.assessment.json')
    for name, required in ar['bindings'].items(): binding(name, required)
    assert ar['producer_recipe_sha256'] == fc['recipe_sha256'] and ar['target'] == target
    assert ar['producer_assessment_not_read_in_prepare'] is True and ar['full_source_match_count_not_run_in_prepare'] is True
    assert ar['controls']['source_match_count_run'] is False
    assert ac['prospective_recipe_sha256'] == saved['scratch/finnish_absolute_audit.recipe.json']['sha256']
    assert ac['producer_assessment_sha256'] == saved[fp+'assessment.json']['sha256']
    assert ac['verdict'] == 'PASS' and ac['all444_rows_and_all_hashes_offsets_origin_spans_exact'] is True
    assert ac['producer_or_its_native_executable_imported_or_invoked'] is False
    assert len(ac['independent_sorted_gram_indices_and_row_hashes']) == len(ar['expected_ordered_rows']) == len(captured_rows) == 444
    for (t, m, row), audit, plan in zip(captured_rows, ac['independent_sorted_gram_indices_and_row_hashes'], ar['expected_ordered_rows']):
        assert audit['task'] == plan['task'] == t and audit['map'] == plan['map'] == m
        assert audit['map_id'] == plan['map_id'] == row['map_id'] and plan['distinct_grams_tested'] == row['distinct_grams_tested']
        assert audit['whole_match_row_sha256'] == sha(blob(row))
        assert audit['reference_row_sha256'] == sha(blob(row['all_matching_gram_hashes_and_offsets']))
        indices = audit['matching_sorted_gram_indices']
        assert indices == sorted(set(indices)) and len(indices) == row['target_matching_distinct_grams']
        assert all(type(i) is int and 0 <= i < row['distinct_grams_tested'] for i in indices)
    assert [a['matching_sorted_gram_indices'] for a in ac['independent_sorted_gram_indices_and_row_hashes'] if a['matching_sorted_gram_indices']] == [[61178]]
    finnish_cases = sum(len(fr['maps'][p['normalization']])*p['distinct_exact24_grams'] for p in fr['pool_metadata'])
    assert finnish_cases == ac['all_distinct_map_gram_cases'] == 196626756 and ac['matching_map_gram_pairs'] == 1
    assert data('scratch/finnish_absolute_audit.started.json')['prospective_recipe_sha256'] == ac['prospective_recipe_sha256']

    # Regenerate the sole public candidate's whole-body extension, without enumerating source candidates.
    xp = 'scratch/finnish_prefix_extension/'
    xr, xc = data(xp+'recipe.json'), data(xp+'assessment.json')
    binding('scratch/finnish_prefix_extension.py', xr['owner_sha256'])
    assert xr['assessment_sha256'] == saved[fp+'assessment.json']['sha256'] and xr['raw_book_sha256'] == fr['raw_source_sha256']
    assert xr['raw_eyes_sha256'] == sha(raw_eyes) and xr['candidates'] == candidates
    assert xr['complete_body_names'] == trio and xr['body_lengths'] == {n: len(bodies[n]) for n in trio}
    assert xr['adaptive_context_length_or_semantic_selection'] is False and xr['eye_key_inference'] is False
    assert xc['recipe'] == xr and xc['recipe_sha256'] == saved[xp+'recipe.json']['sha256']
    text, origins = normalize_origins(reference_bytes['data/raw/gutenberg_45046_finnish.txt'].decode('utf-8'))
    meta = fr['pool_metadata'][2]
    assert len(text) == meta['normalized_characters'] and sha(text.encode('utf-8')) == meta['normalized_text_sha256']
    assert sha(blob(origins)) == meta['normalized_origins_sha256']
    outcome, first_head_checks = [], 0
    for candidate in candidates:
        assert candidate['all_normalized_offsets'] == [94045] and candidate['all_raw_origin_spans'] == [[116162, 116191]]
        ranks_for = [(candidate['offset']+candidate['sign']*j) % 83 for j in range(26)]
        allowed = set(ranks_for)
        pairs = [[a, b] for a, b in literal_pairs if a in allowed and b in allowed]
        assert pairs == [] and allowed == set(range(55, 81))
        occurrences = []
        for start, span in zip(candidate['all_normalized_offsets'], candidate['all_raw_origin_spans']):
            assert sha(text[start:start+24].encode('utf-8')) == candidate['normalized_gram_sha256']
            assert span == [origins[start], origins[start+23]+1]
            extensions = []
            for name in trio:
                fragment = text[start:start+len(bodies[name])]
                ranks = [ranks_for[ord(c)-65] for c in fragment]
                actual, expected = materialized(ranks), canonical(bodies[name])
                for first in range(83):
                    assert materialized([first]+ranks[1:], [(37*j+9) % 83 for j in range(83)]) == actual
                    first_head_checks += 1
                assert actual[:24] == expected[:24]
                mismatch = next((i for i, (a, b) in enumerate(zip(actual, expected)) if a != b), None)
                assert mismatch == 24
                extensions.append({'message': name, 'body_length': len(bodies[name]), 'available_source_characters': len(fragment),
                                   'first_mismatch_body_index': mismatch, 'full_body_local_capacity': actual == expected,
                                   'rank_fragment_sha256': sha(bytes(ranks)), 'literal_output_canonical_sha256': sha(bytes(actual))})
            occurrences.append({'normalized_offset': start, 'raw_prefix_origin_span': span, 'body_extensions': extensions})
        outcome.append({'candidate': candidate, 'all_occurrences_checked': occurrences,
                        'admissible_normalized_two_gap_rank_pairs': pairs, 'shared_map_first8_status': 'excluded',
                        'first8_contradiction_witness': {'message': witnesses[0]['message'],
                                                      'body_indices': witnesses[0]['body_zero_based_indices'],
                                                      'ciphertext': witnesses[0]['ciphertext']}})
    assert outcome == xc['outcomes'] and first_head_checks == xc['candidate_all83_first_head_checks'] == 249
    assert xc['all_candidates_and_full_lengths_checked'] is True and xc['plaintext_or_key_recovered'] is False
    audit = data('scratch/finnish_extension_audit.json')
    for name, required in audit['frozen_bindings'].items(): binding(name, required)
    assert audit['verdict'] == 'PASS' and audit['independent_materialized_outcomes'] == outcome
    assert audit['producer_imported'] is False and audit['full_source_count_repeated'] is False
    assert audit['raw_target_canonical_sha256'] == {n: sha(bytes(canonical(bodies[n]))) for n in trio}
    scope = archive['scope']
    assert scope['english_frozen_bound_sha256'] == er['bound_result_sha256']
    assert scope['english_frozen_bound_source_sha256'] == bound['source_sha256']
    assert scope['captured_english_complete_map_gram_cases'] == english_cases and scope['captured_finnish_complete_map_gram_cases'] == finnish_cases
    assert scope['captured_english_rows'] == 104 and scope['captured_finnish_rows'] == 444
    assert scope['captured_english_matching_pairs'] == 0 and scope['captured_finnish_matching_pairs'] == 1
    assert scope['eye_key_or_plaintext_recovered'] is False and scope['no_executable_or_game_text_captured'] is True
    assert scope['default_replay_regenerates_full_count_or_runs_archived_sources'] is False
    assert scope['default_replay_reads_game_files_or_uses_compiler'] is False
    return {'passed': True, 'captured_artifacts_hash_checked': len(saved), 'archived_python_ast_checked_only': python_files,
            'captured_english_rows_verified': 104, 'captured_finnish_rows_verified': 444,
            'large_counts_regenerated': False, 'game_files_read': False, 'compiler_or_archived_code_executed': False,
            'raw_target_and228_conditional_bound_rows_regenerated': True,
            'sole_public_candidate_full_extensions_regenerated': 3, 'first_mismatch_body_indices': [24, 24, 24],
            'literal_two_gap_pairs_checked': 6889, 'all83_first_head_extension_controls': first_head_checks,
            'eye_key_or_plaintext_recovered': False}


if __name__ == '__main__':
    assert not sys.argv[1:]
    print(json.dumps(replay(), sort_keys=True))
