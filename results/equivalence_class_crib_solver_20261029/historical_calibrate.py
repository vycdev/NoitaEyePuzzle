"""Binding wrong-key calibration; no ciphertext-only recovery search here."""
import collections
import itertools
import json
import math
import random
import statistics
from common import *
from objective import SourcePrior, changed_key, legal, physical, number, old

def control_rng(tag):
    return random.Random(int.from_bytes(hashlib.sha256(f'157000000:controls:{tag}'.encode()).digest()[:8], 'little'))

def corrupt(k, count, r):
    entries = [(a, j) for a in range(k['a']) for j in range(k['m'])]
    replacements = []
    for a, j in r.sample(entries, count):
        choices = [p for p in itertools.combinations(range(k['n']), 2)
                   if set(p) != set(k['pairs'][a][j])]
        replacements.append((a, j, r.choice(choices)))
    return changed_key(k, replacements)

def hill_climb(k, truth, prior, ct):
    score, _ = prior.evaluate(k, ct)
    initial = score; evaluations = 1; sweeps = 0; optimum = False
    # Three accepted steepest-ascent moves, followed by a fourth full scan.
    # Only strict improvements move; the exact true physical tuple is blocked.
    for sweep in range(4):
        sweeps += 1; best = k; best_score = score
        for a in range(k['a']):
            for j in range(k['m']):
                for pair in itertools.combinations(range(k['n']), 2):
                    if set(pair) == set(k['pairs'][a][j]):
                        continue
                    candidate = changed_key(k, [(a, j, pair)])
                    if physical(candidate) == truth or not legal(candidate):
                        continue
                    s, _ = prior.evaluate(candidate, ct); evaluations += 1
                    if s > best_score:
                        best, best_score = candidate, s
        if best is k:
            optimum = True; break
        if sweep == 3:
            break
        k, score = best, best_score
    return k, {'initial_score': number(initial), 'score': number(score),
               'evaluations': evaluations, 'sweeps': sweeps,
               'certified_no_improving_single_factor_neighbor': optimum}

def median_extended(values):
    return statistics.median(values)

def main():
    clock('before_stage1_binding_calibration')
    verify_pins()
    assert digest(ROOT / 'PROTOCOL_V2.json') == json.loads((ROOT / 'PROTOCOL_V2_SEAL.json').read_text())['sha256']
    for row in json.loads((ROOT / 'PROTOCOL_V2_SEAL.json').read_text())['implementation']:
        assert digest(ROOT / row['path']) == row['sha256'], row['path']
    p = old.params(11); results = []; gaps = {k: [] for k in [1, 2, 4]}
    raw_gaps = {k: [] for k in [1, 2, 4]}; all_controls = []; case_inputs = []
    for case in range(8):
        checkpoint = clock(f'before_calibration_case_{case}')
        tag = 157000100 + case
        packet, answer = old.plant(p, tag)
        save(f'generated/calibration/input_{tag}.json', packet)
        save(f'generated/calibration/answer_{tag}.json', answer)
        prior = SourcePrior(p); key = answer['key']; ct = packet['ciphertext']; true = physical(key)
        assert legal(key)
        true_score, true_pt = prior.evaluate(key, ct)
        assert true_pt == answer['plaintext'] and math.isfinite(true_score)
        r = control_rng(tag); controls = []; starts = set()
        def accept_start(count, prefix=None):
            for attempt in range(20000):
                candidate = corrupt(key, count, r)
                sig = physical(candidate)
                if sig == true or sig in starts or not legal(candidate):
                    continue
                if prefix is not None:
                    if old.encode(candidate, [row[:prefix] for row in answer['plaintext']]) != [row[:prefix] for row in ct]:
                        continue
                starts.add(sig)
                return candidate, attempt + 1
            raise RuntimeError('bounded wrong-key control construction exhausted')
        # Sixteen prefix-matched legal alternatives, eight at each fixed t=1,2.
        for prefix in [1, 1, 2, 2]:
            for rep in range(4):
                candidate, attempts = accept_start(1 + rep % 4, prefix)
                controls.append((candidate, {'kind': 'prefix', 'prefix': prefix,
                    'start_corruption_factors': 1 + rep % 4, 'draw_attempts': attempts}))
        # Forty-eight wrong-key local searches: sixteen at each corruption level.
        for corruption in [1, 2, 4]:
            for rep in range(16):
                candidate, attempts = accept_start(corruption)
                initial = candidate
                candidate, receipt = hill_climb(candidate, true, prior, ct)
                initial_score, _ = prior.evaluate(initial, ct)
                raw_gaps[corruption].append(true_score - initial_score)
                terminal_score, _ = prior.evaluate(candidate, ct)
                gaps[corruption].append(true_score - terminal_score)
                controls.append((candidate, {'kind': 'hill_climb', 'start_corruption_factors': corruption,
                    'draw_attempts': attempts, **receipt}))
        rows = []; terminal_signatures = set()
        for ordinal, (candidate, receipt) in enumerate(controls):
            score, pt = prior.evaluate(candidate, ct)
            assert physical(candidate) != true and legal(candidate)
            same_text = pt == true_pt if pt is not None else False
            if pt is not None:
                assert old.encode(candidate, pt) == ct
            action_hamming = sum(x != y for U, V in zip(candidate['actions'], key['actions']) for x, y in zip(U, V))
            terminal_signatures.add(physical(candidate))
            row = {'case': tag, 'ordinal': ordinal, **receipt, 'score': number(score),
                   'gap_true_minus_wrong': number(true_score - score), 'full_decode': pt is not None,
                   'source_positive': math.isfinite(score), 'same_plaintext': same_text,
                   'legal_key': True, 'action_cell_hamming': action_hamming,
                   'score_tie': score == true_score, 'wrong_beats_true': score > true_score}
            rows.append(row)
        assert len(rows) == 64
        wrong_scores = [prior.evaluate(k, ct)[0] for k, _ in controls]
        best = max(wrong_scores)
        summary = {'case': tag, 'true_score': true_score, 'true_strictly_best': true_score > best,
                   'best_wrong_score': number(best), 'best_gap': number(true_score - best),
                   'wrong_keys': 64, 'unique_start_keys': len(starts), 'unique_terminal_keys': len(terminal_signatures),
                   'full_decode_controls': sum(x['full_decode'] for x in rows),
                   'positive_source_controls': sum(x['source_positive'] for x in rows),
                   'same_plaintext_controls': sum(x['same_plaintext'] for x in rows),
                   'ties': sum(x['score_tie'] for x in rows),
                   'better_wrong_keys': sum(x['wrong_beats_true'] for x in rows),
                   'certified_local_optima': sum(x.get('certified_no_improving_single_factor_neighbor', False) for x in rows),
                   'characters': sum(map(len, true_pt)),
                   'gap_by_corruption': {str(k): number(median_extended([true_score - prior.evaluate(c, ct)[0]
                       for c, d in controls if d['kind'] == 'hill_climb' and d['start_corruption_factors'] == k])) for k in [1, 2, 4]}}
        save(f'generated/calibration/wrong_keys_{tag}.json', [k for k, _ in controls])
        save(f'generated/calibration/rows_{tag}.json', rows)
        case_inputs.append({'id': tag, 'input_sha256': digest(ROOT / f'generated/calibration/input_{tag}.json'),
                            'answer_sha256': digest(ROOT / f'generated/calibration/answer_{tag}.json')})
        results.append(summary); all_controls.extend(rows)
        save('CALIBRATION_CHECKPOINT.json', {'cases': results, 'checkpoint': clock(f'calibration_case_{case}_checkpoint')})
        print(json.dumps(summary), flush=True)
    medians = {k: median_extended(v) for k, v in gaps.items()}
    grows = medians[1] <= medians[2] <= medians[4] and medians[1] < medians[4]
    wins = sum(x['true_strictly_best'] for x in results)
    passed = wins >= 7 and grows
    # Frozen threshold rule: below the weakest calibrated true score by one nat.
    # It is only usable if calibration passes. No Stage-2 answers are involved.
    threshold = min(x['true_score'] for x in results) - 1
    save('CALIBRATION.json', {'reading': 'PASS' if passed else 'TOO WEAK', 'pass': passed,
        'strict_best_count': wins, 'plants': 8, 'wrong_keys_per_plant': 64,
        'gap_grows': grows, 'median_terminal_gap_by_start_corruption': {str(k): number(v) for k, v in medians.items()},
        'median_initial_gap_by_corruption': {str(k): number(median_extended(v)) for k, v in raw_gaps.items()},
        'threshold': threshold, 'threshold_usable': passed, 'cases': results, 'input_seals': case_inputs,
        'source_prior_cache_note': 'Text likelihood cached; no true base, motif placement or BE child enters objective.',
        'checkpoint': clock('stage1_calibration_checkpoint')})
    save('CALIBRATION_CONTROLS.json', {'rows': all_controls})

if __name__ == '__main__':
    main()
