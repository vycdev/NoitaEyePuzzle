"""Freeze selections, then independently compare them with constructed answers."""
from collections import Counter, defaultdict
from datetime import datetime, timezone
import gzip
import hashlib
import json
import math
from pathlib import Path
import sys

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def save(name, obj):
    with (OUT / name).open('x', encoding='utf-8', newline='\n') as handle:
        json.dump(obj, handle, ensure_ascii=False, indent=2)
        handle.write('\n')


def get(path):
    return json.loads((OUT / path).read_bytes())


def violations(bodies, key):
    count = 0
    for body in bodies:
        pools = defaultdict(list)
        for label in body:
            pools[key[label]].append(label)
        count += sum(a == b for row in pools.values() for a, b in zip(row, row[1:]))
    return count


def load_context(path):
    model = json.loads(gzip.decompress(path.read_bytes()))
    counts = {tuple(r['tokens']): r['count'] for r in model['counts']}
    following = defaultdict(Counter)
    for gram, count in counts.items():
        if len(gram) > 1 and count:
            following[gram[:-1]][gram[-1]] = count
    totals = {h: (sum(row.values()), len(row)) for h, row in following.items()}
    a = len(model['alphabet'])
    base = [(counts.get((w,), 0) + .5) / (sum(counts.get((v,), 0) for v in range(a)) + .5*a) for w in range(a)]
    cache = {}

    def log_probability(window):
        if window in cache:
            return cache[window]
        target, context = window[-1], window[:-1]
        probability = base[target]
        for length in range(1, min(5, len(context))+1):
            h = context[-length:]
            n, t = totals.get(h, (0, 0))
            if n:
                probability = (following[h][target] + t*probability) / (n+t)
        answer = math.log(probability)
        cache[window] = answer
        return answer

    def score(bodies, key):
        value = 0.0
        for body in bodies:
            decoded = [key[c] for c in body]
            for i in range(len(decoded)):
                value += log_probability(tuple(decoded[max(0, i-5):i+1]))
        return value
    return score


def quad_score(bodies, key, a, weights):
    counts = Counter(key[c] for body in bodies for c in body)
    total = sum(counts.values())
    entropy = -sum((n/total)*math.log(n/total) for n in counts.values()) / math.log(a)
    quad_sum = 0.0
    for body in bodies:
        for i in range(len(body)-3):
            index = 0
            for c in body[i:i+4]:
                index = index*a + key[c]
            quad_sum += weights[index]
    return quad_sum * entropy


def freeze():
    rows, paths = [], [Path(__file__), OUT / 'COMBINATION_PLAN.json', OUT / 'PREPARE_RESULT.json']
    for i in range(1, 5):
        case_id = f'case_{i:02d}'
        names = [f'baseline_{case_id}.json', f'context_candidate_{case_id}.json',
                 f'soft_attempt02/soft_{case_id}.json', f'combined/candidate_{case_id}.json']
        baseline, context, soft, combined = [get(n) for n in names]
        assert baseline['status'] == soft['status'] == 'COMPLETE'
        paths.extend(OUT / n for n in names)
        b, s = baseline['candidate'], soft['candidate']
        methods = []

        def add(name, record, objective, score_field='score'):
            methods.append({'method': name, 'objective': objective,
                            'candidate': None if record is None else {'map': record['map'], 'score': record[score_field]}})
        add('baseline', b, 'quad_entropy', 'train_score')
        add('context_unrestricted', context['best_unconstrained'], 'context')
        add('context_legal', context['best_legal'], 'context')
        add('soft_unrestricted', s['unconstrained_best']['snapshot'], 'quad_entropy')
        add('soft_legal', None if s['legal_best'] is None else s['legal_best']['snapshot'], 'quad_entropy')
        add('combined_unrestricted', combined['best_unconstrained'], 'context')
        add('combined_legal', combined['best_legal'], 'context')
        rows.append({'case_id': case_id, 'methods': methods})
    prepared = get('PREPARE_RESULT.json')
    save('SELECTION.json', {'status': 'FROZEN_BEFORE_CONSTRUCTED_TRUTH_EVALUATION',
         'utc': datetime.now(timezone.utc).isoformat(), 'cases': rows,
         'pins': {p.relative_to(ROOT).as_posix(): sha(p.read_bytes()) for p in paths},
         'fixture_sha256': prepared['fixture_sha256'], 'truth_sha256': prepared['truth_sha256']})
    print('ALL_METHOD_SELECTIONS_FROZEN')


def evaluate():
    selection = get('SELECTION.json')
    for path, expected in selection['pins'].items():
        assert sha((ROOT / path).read_bytes()) == expected
    prepared = get('PREPARE_RESULT.json')
    save('EVALUATION_STARTED.json', {
        'utc': datetime.now(timezone.utc).isoformat(), 'source_sha256': sha(Path(__file__).read_bytes()),
        'selection_sha256': sha((OUT / 'SELECTION.json').read_bytes()),
        'expected_fixture_sha256': selection['fixture_sha256'], 'expected_truth_sha256': selection['truth_sha256'],
        'models': prepared['models'], 'policy': 'Evaluate every frozen selected method; no reselection after answers. Exact914text and83observedkeycriterion.',
        'limits': 'Constructed answers from a public book. Solvers had no truth input. Target segments are outside training prefix; repeated phrases may occur. These are fitted8body controls, not an Eyeholdout.',
    })
    save('EVALUATION_EXECUTION.json', {'utc': datetime.now(timezone.utc).isoformat()})
    raw = (OUT / 'SOLVER_INPUT.json').read_bytes()
    truth_raw = (OUT / 'CONSTRUCTED_TRUTH.json').read_bytes()
    assert sha(raw) == selection['fixture_sha256'] and sha(truth_raw) == selection['truth_sha256']
    inputs, answers = json.loads(raw)['cases'], json.loads(truth_raw)['cases']
    assert violations([[0, 1, 0]], [0, 0]) == 0
    assert violations([[0, 2, 0]], [0, 0, 1]) == 1
    assert violations([[0], [0]], [0]) == 0
    models, weights = {}, {}
    for language in ['en', 'fi']:
        model_path = OUT / (language + '.ngram.json.gz')
        expected = next(m['sha256'] for m in prepared['models'] if m['language'] == language)
        assert sha(model_path.read_bytes()) == expected
        models[language] = load_context(model_path)
        weight_name = 'case_01.weights.txt' if language == 'en' else 'case_02.weights.txt'
        weights[language] = list(map(float, (ROOT / 'results/recency_language_trial_v1' / weight_name).read_text().split()))
    result_rows = []
    for case, truth, selected in zip(inputs, answers, selection['cases']):
        assert case['case_id'] == truth['case_id'] == selected['case_id']
        bodies, alphabet, true_key = case['ciphertext_bodies'], case['alphabet'], truth['key']
        true_text = [''.join(alphabet[true_key[c]] for c in b) for b in bodies]
        assert true_text == truth['plain_bodies'] and violations(bodies, true_key) == 0
        assert len({c for b in bodies for c in b}) == 83 and sum(map(len, bodies)) == 914
        language = truth['language']
        context = models[language]
        true_scores = {'context': context(bodies, true_key),
                       'quad_entropy': quad_score(bodies, true_key, len(alphabet), weights[language])}
        for row in selected['methods']:
            candidate = row['candidate']
            record = {'case_id': case['case_id'], 'language': language, 'method': row['method'],
                      'status': 'NO_LEGAL_CANDIDATE' if candidate is None else 'EVALUATED',
                      'objective': row['objective'], 'exact_recovery': False}
            if candidate is not None:
                key = candidate['map']
                assert len(key) == 83 and all(type(v) is int and 0 <= v < len(alphabet) for v in key)
                text = [''.join(alphabet[key[c]] for c in b) for b in bodies]
                correct = sum(a == b for row_a, row_b in zip(text, true_text) for a, b in zip(row_a, row_b))
                count = sum(a == b for a, b in zip(key, true_key))
                score = context(bodies, key) if row['objective'] == 'context' else quad_score(bodies, key, len(alphabet), weights[language])
                assert abs(score - candidate['score']) < 1e-7
                record.update(characters_correct=correct, key_entries_correct=count,
                              exact_bodies=sum(a == b for a, b in zip(text, true_text)),
                              violations=violations(bodies, key), exact_recovery=(correct == 914 and count == 83),
                              selected_score=score, true_key_score=true_scores[row['objective']],
                              selected_minus_true_score=score-true_scores[row['objective']], decoded_bodies=text,
                              wrong_labels=[i for i in range(83) if key[i] != true_key[i]])
            result_rows.append(record)
    by_method = {}
    for method in selection['cases'][0]['methods']:
        name = method['method']
        chosen = [r for r in result_rows if r['method'] == name]
        by_method[name] = {'exact_cases': sum(r['exact_recovery'] for r in chosen), 'total_cases': 4,
                           'characters_correct': [r.get('characters_correct') for r in chosen],
                           'legal': [r.get('violations') == 0 if 'violations' in r else None for r in chosen]}
    save('EVALUATION_RESULT.json', {'status': 'COMPLETE', 'rows': result_rows, 'by_method': by_method,
         'new_eye_input_access': False, 'eye_solution': False,
         'threshold_unchanged': True, 'selection_unchanged': sha((OUT / 'SELECTION.json').read_bytes()) == get('EVALUATION_STARTED.json')['selection_sha256']})
    print(json.dumps(by_method, indent=2))


if __name__ == '__main__':
    {'freeze': freeze, 'evaluate': evaluate}[sys.argv[1]]()
