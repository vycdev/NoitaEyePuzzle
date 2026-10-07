"""Post-answer score diagnosis on four published constructed controls, not recovery."""
from collections import Counter, defaultdict
from datetime import datetime, timezone
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import sys

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
TRIAL = ROOT / 'results/context_search_trial_v1'
EXPECTED = {
    'SOLVER_INPUT.json': 'd514f3e9e3d58d7dba8871dc5af5141b6e42518f07a44f71c65bea57c1e7b81f',
    'CONSTRUCTED_TRUTH.json': 'c18b9252312d0965acb0afa3977a522f645610a280b212a4965bc6cf3a87a81b',
    'SELECTION.json': 'f2c02df7226169900bfba4a514b7e7dc9aaadff5f9e1d8eebfd980af32bb5f50',
    'en.ngram.json.gz': '7c54910b78e64f5b106636cea54a89e21500fbf5584729b375d72d7845b5f38d',
    'fi.ngram.json.gz': 'c4ea6435a55cf09b3cb9c6e78bebcdebed2eef81a094ebe3623f5e1576da532d',
}
SUBSETS = [[], [13], [29], [78], [13, 29], [13, 78], [29, 78], [13, 29, 78]]


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def save(name, value):
    with (OUT / name).open('x', encoding='utf-8', newline='\n') as f:
        json.dump(value, f, indent=2, ensure_ascii=False, allow_nan=False)
        f.write('\n')


def channel(bodies, mapping, coverage_first=False):
    pools = defaultdict(set)
    for label, state in enumerate(mapping):
        pools[state].add(label)
    seen, score = defaultdict(set), 0.0
    for bi, body in enumerate(bodies):
        last = {}
        for i, label in enumerate(body):
            state = mapping[label]
            unseen = pools[state] - seen[state]
            allowed = unseen if coverage_first and unseen else pools[state] - ({last[state]} if state in last else set())
            if label not in allowed:
                return {'log_probability': None, 'zero_probability': True,
                        'first_rejection': {'body': bi, 'position': i, 'label': label,
                                            'state': state, 'coverage_phase': bool(coverage_first and unseen)}}
            score -= math.log(len(allowed))
            seen[state].add(label)
            last[state] = label
    return {'log_probability': score, 'zero_probability': False, 'first_rejection': None}


def closed_form(bodies, mapping):
    sizes = Counter(mapping)
    score = 0.0
    for body in bodies:
        for state, n in Counter(mapping[c] for c in body).items():
            size = sizes[state]
            if n > 1 and size == 1:
                return None
            score -= math.log(size)
            if n > 1:
                score -= (n-1) * math.log(size-1)
    return score


def main():
    if sys.flags.optimize:
        raise RuntimeError('Assertions must be enabled')
    source_paths = [Path(__file__), TRIAL / 'evaluate.py',
                    ROOT / 'results/recency_natural_plant_v1/recency_natural_plant_v1.py']
    save('STARTED.json', {'utc': datetime.now(timezone.utc).isoformat(),
        'source_pins': {p.relative_to(ROOT).as_posix(): sha(p) for p in source_paths},
        'expected_public_control_inputs': EXPECTED,
        'menu': 'All seven frozen method selections and the known true map for each of four controls; also all eight already disclosed known-answer repair subsets on Finnish case03 labels13,29,78. No optimization, new candidates beyond this menu, or Eye input.',
        'models': ['uniform within each pool, excluding its last output; body memory reset',
                   'global unused-symbol-first coverage, then the same uniform exclusion; body memory reset'],
        'objective': 'Unchanged full-body WB log likelihood plus the exact specified emission-channel log likelihood; no temperature, penalty or coefficient tuning.',
        'decision': 'Compare known-answer and wrong-key ranking only. This is post-answer diagnostic data and cannot pass a fresh recovery gate or identify an Eye encoder.',
        'scope': 'All four answers were already published. Original plants use global first-use coverage; ordinary uniform recency is an explicitly different emission assumption.'})
    # Tiny exact controls, before accessing the public constructed input/truth.
    assert abs(channel([[0, 1, 0]], [0, 0])['log_probability'] + math.log(2)) < 1e-12
    assert channel([[0, 0]], [0])['zero_probability']
    assert channel([[0], [0]], [0])['log_probability'] == 0
    assert not channel([[0, 1, 0]], [0, 0, 0])['zero_probability']
    assert channel([[0, 1, 0]], [0, 0, 0], True)['zero_probability']
    assert channel([[0, 1], [0]], [0, 0, 0], True)['zero_probability']
    assert not channel([[0, 1], [2, 0]], [0, 0, 0], True)['zero_probability']
    save('CONTROLS.json', {'status': 'PASS', 'scope': 'Uniform, singleton, body-memory reset and globally persistent coverage controls'})
    save('EXECUTION.json', {'utc': datetime.now(timezone.utc).isoformat()})
    for name, expected in EXPECTED.items():
        assert sha(TRIAL / name) == expected, name
    spec = importlib.util.spec_from_file_location('published_eval', TRIAL / 'evaluate.py')
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    models = {lang: mod.load_context(TRIAL / (lang + '.ngram.json.gz')) for lang in ['en', 'fi']}
    fixtures = json.loads((TRIAL / 'SOLVER_INPUT.json').read_bytes())['cases']
    truths = json.loads((TRIAL / 'CONSTRUCTED_TRUTH.json').read_bytes())['cases']
    selections = json.loads((TRIAL / 'SELECTION.json').read_bytes())['cases']
    rows, summaries = [], []
    for case, truth, selected in zip(fixtures, truths, selections):
        case_id = case['case_id']
        assert case_id == truth['case_id'] == selected['case_id']
        bodies, target = case['ciphertext_bodies'], truth['key']
        candidates = [('known_true_key', target)] + [(m['method'], None if m['candidate'] is None else m['candidate']['map']) for m in selected['methods']]
        if case_id == 'case_03':
            baseline = next(m['candidate']['map'] for m in selected['methods'] if m['method'] == 'combined_legal')
            for subset in SUBSETS:
                key = baseline.copy()
                for label in subset:
                    key[label] = target[label]
                candidates.append(('known_answer_subset_' + ','.join(map(str, subset)), key))
        case_rows = []
        for name, key in candidates:
            row = {'case_id': case_id, 'candidate': name, 'map': key}
            if key is None:
                row['status'] = 'NO_MAP'
            else:
                v = mod.violations(bodies, key)
                text_score = models[truth['language']](bodies, key)
                uniform, coverage = channel(bodies, key), channel(bodies, key, True)
                assert uniform['zero_probability'] == (v > 0)
                if not uniform['zero_probability']:
                    assert abs(uniform['log_probability'] - closed_form(bodies, key)) < 1e-8
                row.update(status='DIAGNOSTIC', exact_key=(key == target), violations=v,
                    character_errors=sum(key[c] != target[c] for b in bodies for c in b),
                    context_score=text_score, uniform_channel=uniform, coverage_first_channel=coverage,
                    uniform_joint=None if uniform['zero_probability'] else text_score + uniform['log_probability'],
                    coverage_first_joint=None if coverage['zero_probability'] else text_score + coverage['log_probability'])
            case_rows.append(row)
        true = case_rows[0]
        assert not true['uniform_channel']['zero_probability'] and not true['coverage_first_channel']['zero_probability']
        summaries.append({'case_id': case_id,
            'known_true_context': true['context_score'],
            'known_true_uniform_joint': true['uniform_joint'],
            'known_true_coverage_joint': true['coverage_first_joint'],
            'strict_wrong_keys_above_truth_uniform': [r['candidate'] for r in case_rows if r.get('uniform_joint') is not None and not r['exact_key'] and r['uniform_joint'] > true['uniform_joint'] + 1e-8],
            'strict_wrong_keys_above_truth_coverage': [r['candidate'] for r in case_rows if r.get('coverage_first_joint') is not None and not r['exact_key'] and r['coverage_first_joint'] > true['coverage_first_joint'] + 1e-8],
            'coverage_zero_wrong_candidates': [r['candidate'] for r in case_rows if r.get('status') == 'DIAGNOSTIC' and not r['exact_key'] and r['coverage_first_channel']['zero_probability']]})
        rows.extend(case_rows)
    assert sha(TRIAL / 'SELECTION.json') == EXPECTED['SELECTION.json']
    save('RESULT.json', {'status': 'POST_ANSWER_DIAGNOSTIC_COMPLETE', 'rows': rows, 'summaries': summaries,
        'original_selections_unchanged': True, 'natural_text_recovery_gate': 'FAILED_UNCHANGED',
        'eye_input_access': False, 'eye_solution': False,
        'limits': 'Published known answers deliberately included. Reranking a small fixed pool is not key recovery or global optimality. Uniform selection and coverage-first are different additional encoder assumptions. Scores include failure outcomes for unencodable plaintext; no conditioning on coverage or successful length, key prior or fitted coefficient. Language-model error and incomplete candidate exploration remain possible.'})
    print(json.dumps({'status': 'COMPLETE', 'rows': len(rows), 'summaries': summaries}))


if __name__ == '__main__':
    main()
