"""Post-answer diagnosis only: prove or refute the surviving local barrier."""
from datetime import datetime, timezone
import hashlib
import importlib.util
import itertools
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
TRIAL = ROOT / 'results/context_search_trial_v1'


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def save(name, obj):
    with (OUT / name).open('x', encoding='utf-8', newline='\n') as handle:
        json.dump(obj, handle, indent=2)
        handle.write('\n')


def main():
    files = [Path(__file__), TRIAL / 'evaluate.py', TRIAL / 'SELECTION.json',
             TRIAL / 'CONSTRUCTED_TRUTH.json', TRIAL / 'SOLVER_INPUT.json', TRIAL / 'fi.ngram.json.gz']
    save('LANDSCAPE_STARTED.json', {
        'utc': datetime.now(timezone.utc).isoformat(),
        'pins': {p.relative_to(ROOT).as_posix(): sha(p.read_bytes()) for p in files},
        'case_id': 'case_03', 'method': 'combined_legal',
        'menu': 'All83*(29-1) single-label replacements from the fixed selected map; independently recompute complete context score and physical legality. Also inspect all subsets of known wrong labels repaired to their known true values.',
        'status': 'POST_ANSWER_DIAGNOSTIC_ONLY',
        'limits': 'Uses already opened constructed truth to explain failure. Supplies no new unknown-key recovery or blind calibration. Does not alter frozen selections.',
    })
    spec = importlib.util.spec_from_file_location('root_evaluator', TRIAL / 'evaluate.py')
    evaluator = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(evaluator)
    cases = json.loads((TRIAL / 'SOLVER_INPUT.json').read_bytes())['cases']
    answers = json.loads((TRIAL / 'CONSTRUCTED_TRUTH.json').read_bytes())['cases']
    selections = json.loads((TRIAL / 'SELECTION.json').read_bytes())['cases']
    case, answer, selected = cases[2], answers[2], selections[2]
    assert case['case_id'] == answer['case_id'] == selected['case_id'] == 'case_03'
    bodies = case['ciphertext_bodies']
    key = next(r['candidate']['map'] for r in selected['methods'] if r['method'] == 'combined_legal')
    truth = answer['key']
    score = evaluator.load_context(TRIAL / 'fi.ngram.json.gz')
    base_score = score(bodies, key)
    legal_neighbors, improving, best_delta, total = 0, 0, -float('inf'), 0
    best_change = None
    for label in range(83):
        for symbol in range(29):
            if symbol == key[label]:
                continue
            total += 1
            candidate = key.copy()
            candidate[label] = symbol
            if evaluator.violations(bodies, candidate):
                continue
            legal_neighbors += 1
            delta = score(bodies, candidate)-base_score
            improving += delta > 1e-8
            if delta > best_delta:
                best_delta, best_change = delta, [label, symbol]
    wrong = [i for i in range(83) if key[i] != truth[i]]
    subset_rows = []
    for count in range(len(wrong)+1):
        for subset in itertools.combinations(wrong, count):
            candidate = key.copy()
            for label in subset:
                candidate[label] = truth[label]
            subset_rows.append({'known_true_labels_restored': list(subset),
                                'violations': evaluator.violations(bodies, candidate),
                                'context_score_delta': score(bodies, candidate)-base_score})
    result = {'status': 'POST_ANSWER_DIAGNOSTIC_COMPLETE', 'case_id': 'case_03',
              'complete_single_label_menu': total, 'legal_neighbors': legal_neighbors,
              'strictly_improving_legal_neighbors_at_1e_8': improving,
              'best_legal_neighbor_delta': best_delta, 'best_legal_neighbor_change': best_change,
              'true_key_score_gain': score(bodies, truth)-base_score,
              'known_wrong_labels': wrong, 'known_answer_subsets': subset_rows,
              'single_label_local_optimum_with_tolerance': improving == 0,
              'recovery_claim': False, 'new_eye_input_access': False,
              'selection_unchanged': sha((TRIAL / 'SELECTION.json').read_bytes()) == 'f2c02df7226169900bfba4a514b7e7dc9aaadff5f9e1d8eebfd980af32bb5f50'}
    assert total == 2324 and result['selection_unchanged']
    save('LANDSCAPE_RESULT.json', result)
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
