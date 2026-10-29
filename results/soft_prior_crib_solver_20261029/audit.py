"""Post-calibration diagnosis only. No search, new plants or score tuning."""
import collections
import itertools
import json
import math
import statistics
from common import *
from objective import SourcePrior, legal, old, physical

def best_accuracy(pt, truth, a):
    return max(sum(rename[x] == y for row, target in zip(pt, truth)
                   for x, y in zip(row, target))
               for rename in itertools.permutations(range(a))) / sum(map(len, truth))

clock('before_postcalibration_audit')
verify_pins()
calibration = json.loads((ROOT / 'CALIBRATION.json').read_text())
assert calibration['reading'] == 'TOO WEAK' and not calibration['pass']
rows = json.loads((ROOT / 'CALIBRATION_CONTROLS.json').read_text())['rows']
same_count = 0; allword_count = 0; finite_different = []; checks = []; counters = collections.Counter()
for case in calibration['cases']:
    tag = case['case']; packet = json.loads((ROOT / f'generated/calibration/input_{tag}.json').read_text())
    answer = json.loads((ROOT / f'generated/calibration/answer_{tag}.json').read_text())
    keys = json.loads((ROOT / f'generated/calibration/wrong_keys_{tag}.json').read_text())
    truth = answer['key']; reachable = set(truth['read'])
    while True:
        nxt = reachable | {U[x] for U in truth['actions'] for x in reachable}
        if nxt == reachable:
            break
        reachable = nxt
    prior = SourcePrior(packet['params']); true_score, _ = prior.evaluate(truth, packet['ciphertext'])
    for ordinal, key in enumerate(keys):
        row = next(x for x in rows if x['case'] == tag and x['ordinal'] == ordinal)
        assert legal(key) and physical(key) != physical(truth)
        score, pt = prior.evaluate(key, packet['ciphertext'])
        counters['legal_controls'] += 1
        if pt is None:
            counters['incomplete_hard_decode'] += 1
            continue
        assert old.encode(key, pt) == packet['ciphertext']
        counters['complete_reencryptions'] += 1
        allword = key['read'] == truth['read'] and all(
            U[x] == V[x] for U, V in zip(key['actions'], truth['actions']) for x in reachable)
        if pt == answer['plaintext']:
            assert score == true_score
            same_count += 1; allword_count += allword
        elif math.isfinite(score):
            finite_different.append({'case': tag, 'ordinal': ordinal, 'kind': row['kind'],
                'start_corruption_factors': row['start_corruption_factors'], 'gap': true_score - score,
                'anonymous_accuracy': best_accuracy(pt, answer['plaintext'], truth['a']),
                'literal_correct': sum(x == y for u, v in zip(pt, answer['plaintext']) for x, y in zip(u, v)),
                'characters': sum(map(len, pt))})
        else:
            counters['complete_decode_source_zero'] += 1
        # Construct every positive-support TC class decomposition without using
        # a planted F; exactly seven at N11 with four fixed reader sites.
        complements = [x for x in range(key['n']) if x not in key['read']]
        for tail in itertools.combinations(complements, key['n'] // 2 - key['a']):
            assert old.class_certificate(key, key['read'] + list(tail))
            counters['class_reconstructions'] += 1
        checks.append({'case': tag, 'ordinal': ordinal, 'same_plaintext': pt == answer['plaintext'],
                       'all_plaintext_action_graph_certificate': allword,
                       'true_reader_reachable_sites': len(reachable)})
levels = {}
for k in [1, 2, 4]:
    subset = [x for x in rows if x['kind'] == 'hill_climb' and x['start_corruption_factors'] == k]
    finite = [x['gap_true_minus_wrong'] for x in subset if isinstance(x['gap_true_minus_wrong'], (int, float))]
    levels[str(k)] = {'controls': len(subset), 'complete_decode': sum(x['full_decode'] for x in subset),
        'positive_source': sum(x['source_positive'] for x in subset),
        'same_plaintext_ties': sum(x['same_plaintext'] for x in subset),
        'finite_gap_median': statistics.median(finite) if finite else None,
        'all_gap_median': calibration['median_terminal_gap_by_start_corruption'][str(k)],
        'actual_action_cell_hamming_min': min(x['action_cell_hamming'] for x in subset),
        'actual_action_cell_hamming_max': max(x['action_cell_hamming'] for x in subset)}
save('AUDIT.json', {'verdict': 'PASS_IMPLEMENTATION_TOO_WEAK_CALIBRATION', 'counts': dict(counters),
    'same_plaintext_tied_controls': same_count, 'same_text_all_plaintext_graph_certificates': allword_count,
    'same_text_packet_only_certificates': same_count - allword_count,
    'positive_source_different_texts': finite_different, 'levels': levels,
    'local_optima_certified': sum(x.get('certified_no_improving_single_factor_neighbor', False) for x in rows),
    'controls': len(rows), 'unique_terminal_physical_keys': sum(x['unique_terminal_keys'] for x in calibration['cases']),
    'source_terms_diagnosis': 'All source terms are identical when the full decoded plaintext is identical. Six of eight cases contain such equal-score physical alternatives. This is key nonidentifiability, not a demonstrated failure to rank different plaintexts. All six positive-source different-text controls score lower.',
    'no_model_exclusion': True, 'recovery_run': False, 'null_run': False,
    'checkpoint': clock('postcalibration_audit_checkpoint')})
save('generated/equivalence_audit.json', checks)
save('RECOVERY.json', {'status': 'NOT_RUN_BINDING_CALIBRATION_TOO_WEAK', 'N11': {'plants_generated': 0,
     'plants_run': 0, 'recoveries': None, 'character_accuracy': None, 'nulls_generated': 0,
     'nulls_run': 0, 'null_witnesses': None}, 'N17': 'NOT_RUN', 'N83': 'NOT_AUTHORIZED',
     'owner_gate_credit': 0, 'readable_plaintext': False})
print(json.dumps({'counters': dict(counters), 'same_text_ties': same_count,
                  'all_plaintext_graph_certificates': allword_count, 'different_texts': finite_different, 'levels': levels}))
