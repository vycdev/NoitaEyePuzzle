"""Frozen step-170 pilot, calibration, interleaved sealed recovery and grading."""
import argparse
import statistics
import subprocess
import sys
from classes import *

def allowed_seconds(requested):
    # Reserve five minutes for independent replay, documentation and Git closeout.
    return max(0, min(requested, clock('stage_budget_check')['remaining_seconds'] - 300))

def pilot():
    verify_pins()
    assert json.loads((ROOT / 'STAGE0_REPLAY.json').read_text())['reading'] == 'PASS'
    clock('before_stage1_yield_pilot')
    summaries = []
    for index in range(2):
        clock(f'before_stage1_pilot_case_{index}')
        tag = 170000000 + index
        packet, answer = old.plant(old.params(11), tag)
        save(f'generated/pilot/input_{tag}.json', packet)
        save(f'generated/pilot/answer_{tag}.json', answer)
        deadline = time.monotonic() + allowed_seconds(900)
        walk = Walk(answer['key'], packet['ciphertext'], tag, 'pilot')
        distinct = set(); endpoints = []; wrong = 0
        stopped = 'isolated_true_factor_tuple' if not walk.root_neighbors else None
        while walk.root_neighbors and time.monotonic() < deadline:
            length = LENGTHS[len(endpoints) % len(LENGTHS)]
            result = walk.endpoint(length, deadline)
            if result is None:
                stopped = '15_minute_or_global_time_cap'; break
            key, pt = result
            row = make_endpoint(key, pt, answer['plaintext'], length, len(endpoints))
            endpoints.append(row)
            if row['wrong_class']:
                distinct.add(row['class_sha256']); wrong += 1
            if len(endpoints) % 5 == 0:
                if len(distinct) >= 12:
                    stopped = 'yield_target'; break
                if len(endpoints) >= 2000 and wrong / len(endpoints) < .05:
                    stopped = 'hard_constraint_dominated'; break
            if len(endpoints) % 250 == 0:
                save(f'generated/pilot/checkpoint_{tag}.json', {'endpoints': len(endpoints), 'distinct_wrong_classes': len(distinct), **walk.counters()})
        if stopped is None:
            stopped = '15_minute_or_global_time_cap'
        save(f'generated/pilot/endpoints_{tag}.json', endpoints)
        summary = {'case': tag, 'complete_endpoint_decodes': len(endpoints),
                   'wrong_class_endpoints': wrong, 'distinct_wrong_classes': len(distinct),
                   'wrong_class_fraction': wrong / len(endpoints) if endpoints else None,
                   'hard_constraint_dominated': len(endpoints) >= 2000 and wrong / len(endpoints) < .05,
                   'stop': stopped, 'by_length': {str(L): {'complete': sum(r['walk_length'] == L for r in endpoints),
                        'wrong': sum(r['walk_length'] == L and r['wrong_class'] for r in endpoints)} for L in LENGTHS},
                   **walk.counters(), 'checkpoint': clock(f'stage1_pilot_case_{index}_checkpoint')}
        summaries.append(summary)
        save('YIELD_CHECKPOINT.json', {'cases': summaries})
        print(json.dumps(summary), flush=True)
    if all(r['distinct_wrong_classes'] >= 12 for r in summaries):
        reading, next_stage = 'ADVANCE: CLASS CALIBRATION', 2
    elif all(r['hard_constraint_dominated'] for r in summaries):
        reading, next_stage = 'HARD-CONSTRAINT-DOMINATED', 3
    else:
        reading, next_stage = 'STOP: INSUFFICIENT YIELD', None
    save('YIELD_PILOT.json', {'reading': reading, 'next_stage': next_stage, 'cases': summaries,
                            'checkpoint': clock('stage1_yield_pilot_checkpoint')})
    if next_stage == 3:
        threshold = json.loads((ROOT / 'STAGE0_REPLAY.json').read_text())['historical_threshold_min_true_minus_one']
        save('CLASS_CALIBRATION.json', {'reading': 'NOT RUN: HARD-CONSTRAINT-DOMINATED', 'plants': 0,
             'class_best_count': None, 'finite_gap_medians': None,
             'threshold': threshold, 'threshold_basis': 'eight exactly replayed step157 true scores; frozen fallback for the explicitly authorized Stage1-to-Stage3 branch'})
        authorize_search('hard_constraint_dominated_stage1_bypass', threshold)
    return next_stage

def authorize_search(reason, threshold):
    # This is the unchanged search module's authorization file, not a claim that
    # an omitted class-calibration test passed.
    save('CALIBRATION.json', {'pass': True, 'search_authorized_by': reason, 'threshold': threshold,
                            'formula': 'min(calibration_true_log_scores)-1',
                            'checkpoint': clock('threshold_frozen_before_recovery_generation')})

def calibrate():
    verify_pins(); clock('before_stage2_class_calibration')
    assert json.loads((ROOT / 'YIELD_PILOT.json').read_text())['next_stage'] == 2
    summaries = []; pooled = {L: [] for L in LENGTHS}
    for index in range(8):
        clock(f'before_stage2_calibration_case_{index}')
        if allowed_seconds(1200) <= 0:
            break
        tag = 170000100 + index
        packet, answer = old.plant(old.params(11), tag)
        save(f'generated/calibration/input_{tag}.json', packet)
        save(f'generated/calibration/answer_{tag}.json', answer)
        deadline = time.monotonic() + allowed_seconds(1200)
        prior = SourcePrior(packet['params'])
        true_score, true_pt = prior.evaluate(answer['key'], packet['ciphertext'])
        assert true_pt == answer['plaintext'] and math.isfinite(true_score)
        walk = Walk(answer['key'], packet['ciphertext'], tag, 'calibration')
        classes = set(); per_length = set(); rows = []; attempts = 0; complete_wrong = 0
        while walk.root_neighbors and len(classes) < 32 and time.monotonic() < deadline:
            L = LENGTHS[attempts % len(LENGTHS)]
            result = walk.endpoint(L, deadline)
            if result is None:
                break
            attempts += 1
            key, pt = result; sig = class_hash(pt)
            if canonical(pt) == canonical(true_pt):
                continue
            complete_wrong += 1
            if (sig, L) in per_length:
                continue
            classes.add(sig); per_length.add((sig, L))
            score, decoded = prior.evaluate(key, packet['ciphertext'])
            assert pt == decoded
            gap = true_score - score
            row = {**make_endpoint(key, pt, true_pt, L, len(rows)), 'score': number(score),
                   'true_minus_wrong': number(gap), 'true_score': true_score,
                   **accuracy(pt, true_pt, packet['params']['a'])}
            rows.append(row)
            if math.isfinite(gap):
                pooled[L].append(gap)
            if len(classes) % 8 == 0:
                save(f'generated/calibration/checkpoint_{tag}.json', {'distinct_wrong_classes': len(classes), 'rows': len(rows), **walk.counters()})
        save(f'generated/calibration/controls_{tag}.json', rows)
        best = max((r['score'] if isinstance(r['score'], (int, float)) else -math.inf for r in rows), default=-math.inf)
        # Empty wrong-class collections cannot count as a demonstrated win.
        summary = {'case': tag, 'true_score': true_score, 'distinct_wrong_classes': len(classes),
                   'comparisons_class_and_length': len(rows), 'complete_endpoints': attempts,
                   'wrong_class_endpoints': complete_wrong, 'best_wrong_score': number(best),
                   'true_class_strictly_best': bool(rows) and true_score > best,
                   'finite_gaps_by_length': {str(L): [r['true_minus_wrong'] for r in rows if r['walk_length'] == L and isinstance(r['true_minus_wrong'], (int, float))] for L in LENGTHS},
                   **walk.counters(), 'checkpoint': clock(f'stage2_calibration_case_{index}_checkpoint')}
        summaries.append(summary)
        save('CLASS_CALIBRATION_CHECKPOINT.json', {'cases': summaries})
        print(json.dumps(summary), flush=True)
    medians = {str(L): statistics.median(pooled[L]) if pooled[L] else None for L in LENGTHS}
    populated = all(pooled[L] for L in LENGTHS)
    nondecreasing = bool(populated and all(medians[str(x)] <= medians[str(y)] for x, y in zip(LENGTHS, LENGTHS[1:])))
    wins = sum(r['true_class_strictly_best'] for r in summaries)
    passed = len(summaries) == 8 and wins >= 7 and nondecreasing
    threshold = min(r['true_score'] for r in summaries) - 1 if summaries else None
    reading = 'PASS' if passed else ('TOO WEAK' if len(summaries) == 8 else 'INCOMPLETE: GLOBAL TIME LIMIT')
    result = {'reading': reading, 'pass': passed, 'plants': len(summaries), 'class_best_count': wins,
              'finite_gap_medians': medians, 'finite_gap_counts': {str(L): len(pooled[L]) for L in LENGTHS},
              'finite_gap_nondecreasing': nondecreasing, 'threshold': threshold,
              'threshold_usable': passed, 'cases': summaries,
              'checkpoint': clock('stage2_class_calibration_checkpoint')}
    save('CLASS_CALIBRATION.json', result)
    if passed:
        authorize_search('fresh_class_calibration_pass', threshold)
    return passed

def shuffled_null(packet, tag):
    # Byte-for-byte step157 null construction and RNG salt, with fresh tag.
    r = random.Random(157000000 + tag)
    null = json.loads(json.dumps(packet)); null['id'] += '_null'
    ct = packet['ciphertext']; p = packet['params']; maps = []
    for i, row in enumerate(ct):
        opening = max(old.lcp(row, other) for j, other in enumerate(ct) if i != j) + 1
        fixed = set(row[:opening]); free = [x for x in range(p['n']) if x not in fixed]
        mapping = list(range(p['n']))
        if len(free) > 1:
            for attempt in range(1000):
                permuted = r.sample(free, len(free))
                if any(x != y for x, y in zip(free, permuted)):
                    break
            for x, y in zip(free, permuted):
                mapping[x] = y
        null['ciphertext'][i] = [mapping[x] for x in row]; maps.append(mapping)
        assert null['ciphertext'][i][:opening] == row[:opening]
        assert all((row[x] == row[y]) == (null['ciphertext'][i][x] == null['ciphertext'][i][y]) for x in range(len(row)) for y in range(x))
    assert old.tree(null['ciphertext']) == p['prefix']
    assert null['ciphertext'] != ct
    null['returns'] = old.observations(null['ciphertext'])
    return null, {'opening_tree_exact': True, 'every_within_body_isomorphism_exact': True,
                  'body_specific_label_maps': maps, 'common_key_infeasibility_assumed': False}

def generate_recovery(n):
    verify_pins(); clock(f'before_stage{3 if n == 11 else 4}_generation_N{n}')
    assert json.loads((ROOT / 'CALIBRATION.json').read_text())['pass']
    count = 4 if n == 11 else 2; inputs = []; answers = {}
    for i in range(count):
        tag = 170100000 + (n - 11) * 100 + i
        packet, answer = old.plant(old.params(n), tag)
        answers[packet['id']] = answer
        null, cert = shuffled_null(packet, tag)
        save(f'generated/recovery/N{n}_null_certificate_{i}.json', cert)
        for kind, item in [('plant', packet), ('null', null)]:
            path = f'generated/recovery/{item["id"]}_input.json'
            save(path, item)
            inputs.append({'id': item['id'], 'kind': kind, 'input': path, 'sha256': digest(ROOT / path)})
    answer_path = f'generated/recovery/N{n}_answers.json'
    save(answer_path, answers)
    save(f'N{n}_INPUT_SEALS.json', {'inputs': inputs, 'answers': answer_path, 'answers_sha256': digest(ROOT / answer_path),
         'checkpoint': clock(f'stage_recovery_generation_checkpoint_N{n}')})
    print(json.dumps({'generated_N': n, 'inputs': len(inputs)}), flush=True)

def grade(n):
    seal = json.loads((ROOT / f'N{n}_OUTPUT_SEALS.json').read_text())
    expected = json.loads((ROOT / f'N{n}_INPUT_SEALS.json').read_text())
    assert seal['all_attempted_outputs_sealed'] and not seal['answers_loaded']
    for item in seal['seals']:
        assert digest(ROOT / item['output']) == item['output_sha256']
        assert digest(ROOT / item['witness_catalog']) == item['witness_catalog_sha256']
    answers = json.loads((ROOT / expected['answers']).read_text())
    rows = []
    for item in seal['seals']:
        packet = json.loads((ROOT / item['input']).read_text())
        out = json.loads((ROOT / item['output']).read_text())
        selected = out['beam'][0] if out['beam'] else None
        row = {'id': item['id'], 'kind': item['kind'], 'witnesses': out['distinct_witnesses'],
               'above_threshold': out['above_threshold'], 'seconds': out['seconds']}
        if item['kind'] == 'plant':
            truth = answers[item['id']]
            true_score, _ = SourcePrior(packet['params']).evaluate(truth['key'], packet['ciphertext'])
            row['true_score'] = true_score
            if selected:
                comparison = accuracy(selected['plaintext'], truth['plaintext'], packet['params']['a'])
                certificate = equivalence(selected['key'], truth['key'], selected['plaintext'], truth['plaintext'], packet['ciphertext'])
                finite = isinstance(selected['score'], (int, float)) and math.isfinite(selected['score'])
                row.update(comparison); row.update(certificate)
                row['same_plaintext_class'] = canonical(selected['plaintext']) == canonical(truth['plaintext'])
                row['best_score'] = selected['score']
                row['true_minus_best_score'] = true_score - selected['score'] if finite else '+inf'
                row['success'] = comparison['accuracy'] >= .98 and certificate['exact_full_reencryption']
                row['failure_attribution'] = None if row['success'] else ('score' if finite and selected['score'] >= true_score else 'search')
                row['selected_class_sha256'] = class_hash(selected['plaintext'])
            else:
                row.update(success=False, accuracy=None, best_score=None, true_minus_best_score='+inf', failure_attribution='search: no complete witness')
        else:
            row['null_clean'] = not out['above_threshold']
        rows.append(row)
    plants = [r for r in rows if r['kind'] == 'plant']; nulls = [r for r in rows if r['kind'] == 'null']
    wins = sum(r['success'] for r in plants); clean = sum(r['null_clean'] for r in nulls)
    complete = len(rows) == len(expected['inputs'])
    required = 3 if n == 11 else 2
    reading = ('PASS' if wins >= required and clean == len(nulls) else ('PARTIAL' if wins in [1, 2] else 'FAIL')) if complete else 'INCOMPLETE: GLOBAL TIME LIMIT'
    save(f'N{n}_RECOVERY.json', {'reading': reading, 'successes': wins, 'plants': len(plants),
         'nulls_clean': clean, 'nulls': len(nulls), 'all_cases_completed': complete, 'rows': rows,
         'checkpoint': clock(f'stage_recovery_grading_checkpoint_N{n}')})

def run_recovery(n):
    if not (ROOT / f'N{n}_INPUT_SEALS.json').exists():
        generate_recovery(n)
    expected = json.loads((ROOT / f'N{n}_INPUT_SEALS.json').read_text())
    seals = []
    for item in expected['inputs']:
        if clock('before_recovery_case_' + item['id'])['remaining_seconds'] < 1220:
            break
        output = item['input'].replace('_input.json', '_output.json')
        catalog = item['input'].replace('_input.json', '_witnesses.json')
        subprocess.run([sys.executable, str(ROOT / 'worker.py'), item['input'], output, catalog], check=True,
                       env={**os.environ, 'PYTHONDONTWRITEBYTECODE': '1', 'TMPDIR': str(ROOT / 'generated/tmp')})
        seals.append({**item, 'output': output, 'output_sha256': digest(ROOT / output),
                      'witness_catalog': catalog, 'witness_catalog_sha256': digest(ROOT / catalog),
                      'utc': datetime.datetime.now(datetime.timezone.utc).isoformat()})
        save(f'N{n}_OUTPUT_SEALS.json', {'all_attempted_outputs_sealed': True, 'all_cases_completed': len(seals) == len(expected['inputs']),
              'answers_loaded': False, 'seals': seals})
        print(json.dumps({'sealed': item['id'], 'completed': len(seals), 'expected': len(expected['inputs'])}), flush=True)
    if not seals:
        save(f'N{n}_OUTPUT_SEALS.json', {'all_attempted_outputs_sealed': True, 'all_cases_completed': False, 'answers_loaded': False, 'seals': []})
    grade(n)

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('stage', choices=['pilot', 'calibrate', 'recovery', 'generate', 'grade'])
    parser.add_argument('--n', type=int, default=11)
    args = parser.parse_args()
    if args.stage == 'pilot': pilot()
    elif args.stage == 'calibrate': calibrate()
    elif args.stage == 'generate': generate_recovery(args.n)
    elif args.stage == 'grade': grade(args.n)
    else: run_recovery(args.n)
