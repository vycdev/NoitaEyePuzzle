"""Verify saved fresh recovery selections and diagnose the remaining error."""
from collections import Counter
import hashlib
import importlib.util
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
TRIAL = ROOT / 'results/lexical_recovery_trial_v1'
ATTEMPT = TRIAL / 'attempt02'
SCORER = ROOT / 'results/lexical_selection_diagnostic_v1/run.py'


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def save(name, obj):
    with (OUT / name).open('x', encoding='utf-8', newline='\n') as f:
        json.dump(obj, f, ensure_ascii=False, indent=2, allow_nan=False)
        f.write('\n')


def channel(bodies, key):
    sizes = Counter(key)
    score = 0.0
    for body in bodies:
        last = {}
        for c in body:
            symbol = key[c]
            if last.get(symbol) == c:
                return None
            score -= math.log(sizes[symbol] - (symbol in last))
            last[symbol] = c
    return score


paths = [Path(__file__), SCORER, ATTEMPT / 'STARTED.json', ATTEMPT / 'SELECTION.json',
         TRIAL / 'SOLVER_INPUT.json', TRIAL / 'TRUTH_SEPARATE.json',
         ROOT / 'results/lexical_selection_diagnostic_v1/en_token_probabilities.json',
         ROOT / 'results/lexical_selection_diagnostic_v1/fi_token_probabilities.json']
save('FRESH_REVIEW_STARTED.json', {'pins': {p.relative_to(ROOT).as_posix(): sha(p) for p in paths},
    'menu': 'Verify every saved selection and native finalist score/legality on four generated cases. Compare frozen selected maps with separate truth only after verifying selection hashes. For any nonexact selection, compute true-key score and the full legal one-label neighborhood; this last step is a post-answer diagnostic, not new recovery.',
    'scope': 'Saved synthetic controls only. No Eye/private/ninth input or solver restart.'})
protocol = json.loads((ATTEMPT / 'STARTED.json').read_bytes())
for pin in protocol['pins']:
    assert sha(ROOT / pin['path']) == pin['sha256'], pin['path']
selection = json.loads((ATTEMPT / 'SELECTION.json').read_bytes())
assert selection['status'] == 'FROZEN_BEFORE_TRUTH_ACCESS' and not selection['truth_access']
for row in selection['cases']:
    for method in ['lexical', 'baseline', 'soft']:
        assert sha(ATTEMPT / f"{method}_{row['case_id']}.json") == row[method + '_record_sha256']
cases = {r['case_id']: r for r in json.loads((TRIAL / 'SOLVER_INPUT.json').read_bytes())['cases']}
truths = {r['case_id']: r for r in json.loads((TRIAL / 'TRUTH_SEPARATE.json').read_bytes())['cases']}
spec = importlib.util.spec_from_file_location('frozen_scorer', SCORER)
scorer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(scorer)
models = {lang: scorer.compile_model(json.loads((SCORER.parent / f'{lang}_token_probabilities.json').read_bytes())) for lang in ['en', 'fi']}
reviews = []
max_error = 0.0
finalist_count = 0
for row in selection['cases']:
    cid = row['case_id']
    case, truth = cases[cid], truths[cid]
    bodies, alphabet = case['ciphertext_bodies'], case['alphabet']
    key = row['selected_map']
    target = [alphabet.index(c) for c in truth['key_label_to_plain_character']]
    assert list(map(len, bodies)) == [98, 102, 117, 101, 136, 123, 118, 119]
    assert len({c for b in bodies for c in b}) == 83
    model = models[cid[:2].lower()]

    def evaluate(mapping):
        emission = channel(bodies, mapping)
        if emission is None:
            return None
        lexical = sum(scorer.score(''.join(alphabet[mapping[c]] for c in b), model) for b in bodies)
        return {'lexical': lexical, 'channel': emission, 'joint': lexical + emission}

    selected_scores = evaluate(key)
    true_scores = evaluate(target)
    assert selected_scores is not None and true_scores is not None
    finalists = json.loads((ATTEMPT / f'lexical_{cid}.json').read_bytes())['result']['finalists']
    assert sorted(finalists, key=lambda c: (-c['score'], c['map']))[0]['map'] == key
    for final in finalists:
        computed = evaluate(final['map'])
        assert computed is not None
        error = abs(computed['joint'] - final['score'])
        assert error < 1e-8
        max_error = max(error, max_error)
        finalist_count += 1
    correct = sum(key[c] == target[c] for b in bodies for c in b)
    wrong_labels = [c for c in range(83) if key[c] != target[c]]
    diagnostic = None
    if wrong_labels:
        best = {'score': selected_scores['joint'], 'label': None, 'replacement': None}
        legal_moves = 0
        for label in range(83):
            for replacement in range(len(alphabet)):
                if replacement == key[label]:
                    continue
                proposal = key.copy()
                proposal[label] = replacement
                computed = evaluate(proposal)
                if computed is not None:
                    legal_moves += 1
                    if computed['joint'] > best['score']:
                        best = {'score': computed['joint'], 'label': label, 'replacement': alphabet[replacement]}
        diagnostic = {'scope': 'Post-answer diagnosis only; original selection unchanged.',
            'truth_minus_selected': {k: true_scores[k] - selected_scores[k] for k in true_scores},
            'legal_one_label_moves': legal_moves, 'best_one_label_move': best,
            'wrong_labels': [{'label': c, 'selected': alphabet[key[c]], 'truth': alphabet[target[c]],
                              'occurrences': sum(b.count(c) for b in bodies)} for c in wrong_labels]}
    reviews.append({'case_id': cid, 'correct_characters': correct, 'correct_key_entries': 83 - len(wrong_labels),
        'exact': not wrong_labels, 'legal': True, 'selected_scores': selected_scores,
        'true_scores': true_scores, 'diagnostic': diagnostic})
save('FRESH_REVIEW_RESULT.json', {'status': 'PASS', 'cases': reviews,
    'finalists_verified': finalist_count, 'max_native_score_error': max_error,
    'exact_recoveries': sum(r['exact'] for r in reviews), 'case_count': len(reviews),
    'scope': 'Independent checks of saved selections, pins, all final objectives and legal moves. All eight bodies fitted in synthetic recovery; one book per language. Diagnostic neighborhood and truth score were read after selection and do not change recovery outcomes.',
    'all_case_recovery_gate': 'FAILED', 'eye_solution': False})
print(json.dumps({'status': 'PASS', 'exact_recoveries': sum(r['exact'] for r in reviews),
                  'max_native_error': max_error, 'diagnostics': [r['diagnostic'] for r in reviews if r['diagnostic']]}))
