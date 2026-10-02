"""Exact two-gap alphabet bound for two already declared normalizations.

No key search, language score, game read, source recount or motif-equality
assumption. A local capacity pass need not extend to normalized whole text.
"""
from __future__ import annotations
from collections import Counter
from pathlib import Path
import csv
import hashlib
import io
import json
import random
import re

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / 'data/raw/ngraham_trigrams.csv'
ARCHIVE = ROOT / 'results/adjacent_local_family_attempt.json'
RAW_SHA = '2388d9ba8e62a144f12a6fd9eb3a8ca5fcb94f709a57c9256be73c3cd1d05cd4'
ARCHIVE_SHA = '2f39f517d0bd3746a59cbc06cfcd04aa0bdf6f9050ff4a4345eafe702101b820'
POLICIES = ('uppercase_ascii_letters_only', 'uppercase_ascii_nonletter_runs_space')
sha = lambda raw: hashlib.sha256(raw).hexdigest()


def body_data():
    raw = RAW.read_bytes()
    assert sha(raw) == RAW_SHA
    rows = list(csv.reader(io.StringIO(raw.decode('utf-8'))))
    assert rows[0][:2] == ['#', 'Pos']
    bodies = {}
    for row in rows[1:]:
        full = [int(x) for x in row[2:] if x]
        bodies[row[1]] = full[1:]
    assert list(bodies) == ['East 1', 'West 1', 'East 2', 'West 2', 'East 3', 'West 3', 'East 4', 'West 4', 'East 5']
    assert [len(word) for word in bodies.values()] == [98, 102, 117, 101, 136, 123, 118, 119, 113]
    assert sum(map(len, bodies.values())) == 1027
    return bodies


def family():
    result = []
    for sign in (1, -1):
        for offset in range(83):
            alphabet = [(offset + sign*j) % 83 for j in range(26)]
            if len(set([0] + alphabet)) == 27:
                result.append({'map_id': ('plus' if sign == 1 else 'minus') + '_b%02d' % offset,
                               'sign': sign, 'offset': offset, 'letter_ranks': alphabet})
    assert len(result) == 114
    return result


def return_pairs(allowed, no_double_space):
    live = sorted(set(allowed) - {1})
    return [[a, b] for a in live for b in live
            if not (no_double_space and a == b == 0)
            and b == (0 if a == 0 else 84-a)]


def literal_three(p0, a, b, key):
    slots, pointer, out = list(key), 0, []
    n = len(slots)
    for rank in (p0, a, b):
        at = (pointer + rank) % n
        out.append(slots[at])
        other = (at+1) % n
        slots[at], slots[other] = slots[other], slots[at]
        pointer = at
    return out


def controls():
    triples = 0
    for n in (3, 5, 11, 83):
        # Every physical first rank, including 1 and N-1, stays unconstrained.
        key = list(range(n))
        for p0 in range(n):
            for a in range(n):
                if a == 1:
                    continue
                for b in range(n):
                    if b == 1:
                        continue
                    out = literal_three(p0, a, b, key)
                    expected = b == (0 if a == 0 else n+1-a)
                    assert (out[0] == out[2]) == expected
                    assert out[0] != out[1] and out[1] != out[2]
                    triples += 1
    assert triples == 559284
    relabeled = [(37*j+9) % 83 for j in range(83)]
    for a in range(83):
        for b in range(83):
            if a != 1 and b != 1:
                assert (literal_three(82, a, b, relabeled)[0] == literal_three(82, a, b, relabeled)[2]) == (b == (0 if a == 0 else 84-a))
    # Repeated spaces invalidate the new premise, rather than the cipher.
    minus70 = [0] + [70-j for j in range(26)]
    assert return_pairs(minus70, False) == [[0, 0]]
    assert return_pairs(minus70, True) == []
    assert literal_three(1, 0, 0, relabeled)[0] == literal_three(1, 0, 0, relabeled)[2]
    assert return_pairs([17+j for j in range(26)], False) == [[42, 42]]
    rng = random.Random(8307301)
    normalizations = 0
    for _ in range(256):
        source = ''.join(rng.choice('abXYZ 012_!\n\tßåäö\\') for _ in range(120)).replace('\\n', '\n').upper()
        letters = ''.join(c for c in source if 'A' <= c <= 'Z')
        spaces = re.sub('[^A-Z]+', ' ', source).strip()
        scanned = []
        for c in source:
            if 'A' <= c <= 'Z':
                scanned.append(c)
            elif scanned and scanned[-1] != ' ':
                scanned.append(' ')
        assert spaces == ''.join(scanned).strip()
        assert '  ' not in spaces and ' ' not in letters
        for text in (letters, spaces):
            for model in family():
                word = [0 if c == ' ' else model['letter_ranks'][ord(c)-65] for c in text]
                assert all(not (a == b == 0) for a, b in zip(word, word[1:]))
        normalizations += 2
    return {'complete_materialized_three_event_controls': triples,
            'relabeled_rank_pair_controls': 6724, 'independent_normalization_controls': normalizations,
            'all_physical_first_ranks_including1_and82_checked': True,
            'repeated_space_negative_scope_control': True,
            'passing_nonzero_return_pair_positive_control': True}


def frozen_context():
    raw = ARCHIVE.read_bytes()
    assert sha(raw) == ARCHIVE_SHA
    archive = json.loads(raw)
    decoded = {}
    for name in ('context_recipe', 'context_result'):
        item = archive['frozen_artifacts'][name]
        data = item['utf8_lf_contents'].encode('utf-8')
        assert sha(data) == item['sha256'] and len(data) == item['byte_length']
        decoded[name] = json.loads(data)
    recipe, result = decoded['context_recipe'], decoded['context_result']
    assert len(recipe['candidates']) == result['original_core_matches_replayed'] == 20
    assert result['recipe'] == recipe
    return recipe['candidates'], {row['candidate_id']: row for row in result['context_results']}


def run():
    bodies = body_data()
    training = dict(list(bodies.items())[:8])
    witnesses = []
    for name, seq in training.items():
        assert all(a != b for a, b in zip(seq, seq[1:]))
        for i in range(2, len(seq)):
            if seq[i] == seq[i-2]:
                witnesses.append({'message': name, 'body_zero_based_indices': [i-2, i-1, i],
                                  'full_zero_based_indices': [i-1, i, i+1],
                                  'ciphertext': seq[i-2:i+1]})
    assert witnesses
    rows = []
    for policy in POLICIES:
        for model in family():
            allowed = model['letter_ranks'] + ([0] if policy == POLICIES[1] else [])
            pairs = return_pairs(allowed, policy == POLICIES[1])
            rows.append({**model, 'normalization': policy, 'allowed_ranks': sorted(allowed),
                         'consecutive_zero_ranks_permitted': False, 'admissible_two_gap_return_pairs': pairs,
                         'global_normalized_alphabet_status': 'not_excluded_by_this_bound' if pairs else 'excluded',
                         'contradiction_witness': None if pairs else witnesses[0]})
    indexed = {(row['normalization'], row['map_id']): row for row in rows}
    candidates, contexts = frozen_context()
    implications = []
    for candidate in candidates:
        row = indexed[candidate['normalization'], candidate['map_id']]
        implications.append({'candidate_id': candidate['candidate_id'], 'normalization': candidate['normalization'],
            'map_id': candidate['map_id'], 'gram_sha256': candidate['original_gram_sha256'],
            'source_id': candidate['original_source_ref']['source_id'],
            'source_offset': candidate['original_source_ref']['normalized_offset'],
            'global_normalized_alphabet_status': row['global_normalized_alphabet_status'],
            'original_local_context_results_preserved': contexts[candidate['candidate_id']]['context_results']})
    summary = {policy: dict(Counter(row['global_normalized_alphabet_status'] for row in rows if row['normalization'] == policy)) for policy in POLICIES}
    ref_counts = dict(Counter(row['global_normalized_alphabet_status'] for row in implications))
    pair_counts = dict(sorted(Counter(status for _, _, _, status in
                              {(row['normalization'], row['map_id'], row['gram_sha256'], row['global_normalized_alphabet_status']) for row in implications}).items()))
    original33 = indexed[POLICIES[1], 'plus_b33']
    assert original33['global_normalized_alphabet_status'] == 'not_excluded_by_this_bound'
    result = {'schema': 'adjacent_normalized_alphabet_bound_v1',
        'source_sha256': sha(Path(__file__).read_bytes()), 'raw_corpus_sha256': RAW_SHA,
        'referenced_local_capacity_archive_sha256': ARCHIVE_SHA,
        'training_messages': list(training), 'training_events': sum(map(len, training.values())),
        'ninth_used_in_bound': False, 'leading_marker_removed': True,
        'premise': 'One rank per normalized ASCII A-Z character (plus single spaces for the spaces policy), the SAME declared map and normalization for all eight body plaintexts, and the83-card select/rotate/swap01 cipher',
        'proof': 'After c[i-2] is emitted it sits at relative1. For the next nonrepeating rank a, its new position is0 if a=0, otherwise84-a. Therefore c[i]=c[i-2] iff b=0 when a=0, or a+b=84. Both later ranks differ from1. Neither normalization permits00.',
        'reset_common_key_or_motif_equality_needed': False, 'common_normalized_alphabet_across_training_bodies_required': True,
        'east1_alone_has_two_gap_return_witness': any(row['message'] == 'East 1' for row in witnesses),
        'observed_return_witnesses': witnesses,
        'maps_tested': 114, 'normalization_map_cases': len(rows), 'case_counts': summary,
        'cases': rows, 'local_candidate_occurrences': implications,
        'candidate_occurrence_counts': ref_counts, 'candidate_distinct_map_gram_pair_counts': pair_counts,
        'local_capacity_results_retracted': False, 'candidate19_global_normalized_extension_excluded': implications[19]['global_normalized_alphabet_status'] == 'excluded',
        'controls': controls(), 'actual_eye_key_search': False, 'plaintext_or_key_recovered': False,
        'scope': 'Only a necessary global normalized-alphabet condition. Local window passes remain true; unnormalized double spaces, other alphabets/maps and other mechanisms remain outside this bound.'}
    path = ROOT / 'results/adjacent_normalization_bound.json'
    path.write_text(json.dumps(result, indent=2)+'\n', encoding='utf-8', newline='\n')
    print(json.dumps({'cases': summary, 'candidate_occurrences': ref_counts, 'candidate_pairs': pair_counts,
                      'first_witness': witnesses[0], 'candidate19_excluded_under_global_premise': result['candidate19_global_normalized_extension_excluded'],
                      'controls': result['controls'], 'result_sha256': sha(path.read_bytes())}))


if __name__ == '__main__':
    run()
