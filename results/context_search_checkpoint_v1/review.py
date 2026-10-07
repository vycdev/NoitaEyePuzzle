"""Verify frozen local trials and summarize evidence without broad exclusions."""
from datetime import datetime, timezone
import hashlib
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
    save('REVIEW_STARTED.json', {'utc': datetime.now(timezone.utc).isoformat(),
         'source_sha256': sha(Path(__file__).read_bytes()), 'scope': 'Review archived trial pins and post-selection metrics. No Eye or reference source reads.'})
    checked = 0
    for name in ['PREPARE_STARTED.json', 'BASELINE_STARTED.json', 'CONTEXT_STARTED.json',
                 'SOFT_STARTED.json', 'soft_attempt02/SOFT_STARTED.json', 'combined/STARTED.json', 'SELECTION.json']:
        marker = json.loads((TRIAL / name).read_bytes())
        for path, expected in marker['pins'].items():
            assert sha((ROOT / path).read_bytes()) == expected, (name, path)
            checked += 1
    evaluation = json.loads((TRIAL / 'EVALUATION_RESULT.json').read_bytes())
    start = json.loads((TRIAL / 'EVALUATION_STARTED.json').read_bytes())
    assert sha((TRIAL / 'SELECTION.json').read_bytes()) == start['selection_sha256']
    assert sha((TRIAL / 'evaluate.py').read_bytes()) == start['source_sha256']
    assert evaluation['threshold_unchanged'] and evaluation['selection_unchanged']
    assert evaluation['by_method']['combined_legal']['characters_correct'] == [909, 914, 902, 914]
    assert evaluation['by_method']['combined_legal']['exact_cases'] == 2
    assert evaluation['by_method']['baseline']['exact_cases'] == 0
    for i in range(1, 5):
        case = f'case_{i:02d}'
        baseline = json.loads((TRIAL / f'baseline_{case}.json').read_bytes())
        soft = json.loads((TRIAL / f'soft_attempt02/soft_{case}.json').read_bytes())
        combined = json.loads((TRIAL / f'combined/result_{case}.json').read_bytes())
        assert baseline['status'] == soft['status'] == combined['status'] == 'COMPLETE'
        assert baseline['stdin_sha256'] == soft['stdin_sha256']
        assert baseline['candidate']['proposals_completed'] == soft['candidate']['proposals_completed'] == 2400000
        assert sha((TRIAL / f'combined/candidate_{case}.json').read_bytes()) == combined['candidate_sha256']
        assert json.loads((TRIAL / f'soft_attempt02/raw_{case}.json').read_bytes()) == soft['candidate']
    combined_rows = [r for r in evaluation['rows'] if r['method'] == 'combined_legal']
    assert all(r['violations'] == 0 for r in combined_rows)
    assert combined_rows[0]['selected_minus_true_score'] > 7.4
    assert combined_rows[2]['selected_minus_true_score'] < -7.7
    summary = {
        'status': 'PASS_PROGRESS_UNSOLVED', 'previous_goal_turn': 'PROGRESS',
        'source_input_pin_checks': checked, 'selection_unchanged': True,
        'by_method': evaluation['by_method'],
        'combined_wrong_english_score_advantage': combined_rows[0]['selected_minus_true_score'],
        'combined_finnish_gap_to_true': -combined_rows[2]['selected_minus_true_score'],
        'exact_four_case_gate': 'FAILED', 'new_eye_input_access': False, 'eye_solution': False,
        'budget_comparison': 'Baseline and softsearch each use12x200000proposals percase. Combined path adds both searches and contextrefinement; not an equal-cost comparison with baseline.',
        'limits': 'Four fixed targets in disjoint regions of two books, with shared training sources and all8cipherbodies fitted. No population success-rate estimate, blind Eyeholdout or language/family exclusion.',
        'failed_attempts': 'Original softserializer output was malformed and rawstdout was not saved; candidate results are unavailable. Sources/binary/markers remain frozen. Separate attempt02 fixes serialization and saves rawoutput before parsing. Initial independent audit schema attempt is separately preserved.',
        'next': 'Preserve alternative key hypotheses around high-scoring legal maps; improve selection beyond the context model, and design coordinated search moves for the remaining local barrier. Freeze fresh controls before judging either change. More of the same score optimization cannot fix the English counterexample.',
        'rotor': json.loads((OUT / 'ROTOR_REVIEW_RESULT.json').read_bytes()),
        'goal_status': 'ACTIVE',
    }
    save('REVIEW_RESULT.json', summary)
    print(json.dumps({'status': summary['status'], 'pins': checked,
                      'combined_exact': 2, 'cases': 4, 'new_eye_input_access': False}))


if __name__ == '__main__':
    main()
