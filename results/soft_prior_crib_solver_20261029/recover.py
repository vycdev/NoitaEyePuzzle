"""Stage 2 generation, sealed search outputs, then anonymous-text grading."""
import argparse
import json
import math
import random
import subprocess
import sys
import time
from scipy.optimize import linear_sum_assignment
from common import *
from objective import SourcePrior, legal, old

def shuffled_null(packet, tag):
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
        assert all((row[x] == row[y]) == (null['ciphertext'][i][x] == null['ciphertext'][i][y])
                   for x in range(len(row)) for y in range(x))
    assert old.tree(null['ciphertext']) == p['prefix']
    assert null['ciphertext'] != ct
    null['returns'] = old.observations(null['ciphertext'])
    return null, {'opening_tree_exact': True, 'every_within_body_isomorphism_exact': True,
                  'body_specific_label_maps': maps,
                  'scope': 'body-specific key/gauge shuffle; no assumed proof of common-key infeasibility'}

def run(n):
    calibration = json.loads((ROOT / 'CALIBRATION.json').read_text())
    assert calibration['pass']
    clock('before_stage2_generation_N' + str(n)); verify_pins()
    p = old.params(n); cases = 4 if n == 11 else 2; inputs = []; truths = {}
    for i in range(cases):
        tag = 157100000 + (n - 11) * 100 + i
        packet, answer = old.plant(p, tag); truths[packet['id']] = answer
        null, certificate = shuffled_null(packet, tag)
        save(f'generated/recovery/N{n}_null_certificate_{i}.json', certificate)
        for kind, item in [('plant', packet), ('null', null)]:
            path = f'generated/recovery/{item["id"]}_input.json'; save(path, item)
            inputs.append({'id': item['id'], 'kind': kind, 'input': path, 'sha256': digest(ROOT / path)})
    save(f'generated/recovery/N{n}_answers.json', truths)
    save(f'N{n}_INPUT_SEALS.json', {'inputs': inputs, 'answers_sha256': digest(ROOT / f'generated/recovery/N{n}_answers.json')})
    clock('stage2_generation_checkpoint_N' + str(n))
    seals = []
    for item in inputs:
        clock('before_recovery_case_' + item['id'])
        path = item['input'].replace('_input.json', '_output.json')
        subprocess.run([sys.executable, str(ROOT / 'search.py'), item['input'], path], check=True,
                       env={**os.environ, 'PYTHONDONTWRITEBYTECODE': '1', 'TMPDIR': str(ROOT / 'generated/tmp')})
        seals.append({**item, 'output': path, 'output_sha256': digest(ROOT / path),
                      'utc': datetime.datetime.now(datetime.timezone.utc).isoformat()})
        save(f'N{n}_OUTPUT_SEALS.json', {'all_sealed': len(seals) == len(inputs), 'answers_loaded': False, 'seals': seals})
    # All outputs are sealed before this evaluator reads the answer file.
    truths = json.loads((ROOT / f'generated/recovery/N{n}_answers.json').read_text())
    rows = []
    for item in seals:
        out = json.loads((ROOT / item['output']).read_text()); selected = out['beam'][0] if out['beam'] else None
        row = {'id': item['id'], 'kind': item['kind'], 'witnesses': out['distinct_witnesses'],
               'above_threshold': out['above_threshold'], 'seconds': out['seconds']}
        if item['kind'] == 'plant':
            truth = truths[item['id']]; prior = SourcePrior(p)
            packet = json.loads((ROOT / item['input']).read_text())
            true_score, _ = prior.evaluate(truth['key'], packet['ciphertext'])
            row['true_score'] = true_score
            if selected:
                assert legal(selected['key']) and legal(truth['key'])
                assert old.encode(selected['key'], selected['plaintext']) == packet['ciphertext']
                counts = [[0] * p['a'] for _ in range(p['a'])]
                for guess, actual in zip(selected['plaintext'], truth['plaintext']):
                    for g, a in zip(guess, actual):
                        counts[g][a] += 1
                xs, ys = linear_sum_assignment(counts, maximize=True)
                correct = sum(counts[x][y] for x, y in zip(xs, ys))
                total = sum(map(len, truth['plaintext']))
                finite_score = isinstance(selected['score'], (int, float)) and math.isfinite(selected['score'])
                row.update({'character_correct': int(correct), 'characters': total, 'accuracy': correct / total,
                            'exact_reencrypt': True, 'equivalence_certificate': 'two legal complete keys re-encrypt both plaintexts to the identical full packet',
                            'anonymous_alignment': [[int(x), int(y)] for x, y in zip(xs, ys)],
                            'best_score': selected['score'], 'true_minus_best_score': true_score - selected['score'] if finite_score else '+inf'})
                row['success'] = correct / total >= .98 and finite_score
            else:
                row.update({'success': False, 'accuracy': None, 'true_minus_best_score': '+inf'})
        rows.append(row)
    plants = [x for x in rows if x['kind'] == 'plant']; nulls = [x for x in rows if x['kind'] == 'null']
    wins = sum(x['success'] for x in plants); false_positives = sum(x['above_threshold'] for x in nulls)
    reading = 'PASS' if wins >= (3 if n == 11 else 2) and false_positives == 0 else ('PARTIAL' if any(x['witnesses'] for x in plants) else 'FAIL')
    save(f'N{n}_RECOVERY.json', {'reading': reading, 'successes': wins, 'plants': cases, 'null_above_threshold': false_positives,
         'nulls': cases, 'rows': rows, 'checkpoint': clock('stage2_recovery_checkpoint_N' + str(n))})
    print(json.dumps({'N': n, 'reading': reading, 'successes': wins, 'null_above_threshold': false_positives}))

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--n', type=int, default=11); args = ap.parse_args(); run(args.n)
