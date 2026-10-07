"""Freeze the complete six-case output for independent post-run review."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
TRIAL = ROOT / 'results/eye_context_exploration_v1'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def get(path):
    return json.loads(path.read_bytes())


def save(name, value):
    with (OUT / name).open('x', encoding='utf-8', newline='\n') as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)
        stream.write('\n')


def main():
    brief = (ROOT / 'scratch/luna_breadth_brief_v3.md').read_text(encoding='utf-8-sig')
    digests = re.findall(r'^SHA256:\s*([a-f0-9]{64})$', brief, re.M)
    if len(digests) != 1:
        raise ValueError('Expected one literal isolated-input digest')
    save('COLLECT_STARTED.json', {
        'utc': datetime.now(timezone.utc).isoformat(), 'source_sha256': sha(Path(__file__)),
        'expected_actual_sha256': digests[0],
        'scope': 'Post-run preservation and selection checks only; no new search, raw or ninth input.',
        'menu': 'Export every reported finalist in all six fixed cases without pruning; verify source/model pins, stage completion, budgets, and frozen selection. Preserve null legal selections. Read complete actual outputs; no fragment-based selection.',
    })
    save('COLLECT_EXECUTION.json', {'utc': datetime.now(timezone.utc).isoformat()})
    started = get(TRIAL / 'STARTED.json')
    if started['expected_actual_sha256'] != digests[0]:
        raise ValueError('Source-input digest disagrees with brief')
    for relative, expected in started['pins'].items():
        if sha(ROOT / relative) != expected:
            raise ValueError('Changed producer dependency: ' + relative)
    pins, cases, summaries = {}, [], []
    for case_id in started['cases']:
        case_dir = TRIAL / case_id
        result_path = case_dir / 'RESULT.json'
        result = get(result_path)
        pins[result_path.relative_to(ROOT).as_posix()] = sha(result_path)
        if result['status'] != 'COMPLETE_EXPLORATORY':
            raise ValueError('Incomplete case: ' + case_id)
        candidates = result['candidates']
        selection = lambda row: (-row['score'], tuple(row['map']), row['id'])
        legal = [row for row in candidates if row['legal']]
        assert result['best_unconstrained'] == min(candidates, key=selection)
        assert result['best_legal'] == (min(legal, key=selection) if legal else None)
        assert len(candidates) == result['candidate_count']
        durations = {}
        for stage in ['baseline', 'soft', 'context', 'component']:
            record_path = case_dir / (stage + '.json')
            record = get(record_path)
            pins[record_path.relative_to(ROOT).as_posix()] = sha(record_path)
            assert record['status'] == 'COMPLETE' and record['returncode'] == 0
            durations[stage] = record['elapsed_seconds']
            if stage in ['baseline', 'soft']:
                assert record['candidate']['proposals_completed'] == 2400000
        cases.append({'case_id': case_id, 'language': result['language'],
                      'dataset': result['dataset'], 'candidates': candidates})
        summaries.append({'case_id': case_id, 'status': result['status'],
            'candidate_count': len(candidates), 'legal_candidate_count': len(legal),
            'best_unconstrained_id': result['best_unconstrained']['id'],
            'best_unconstrained_score': result['best_unconstrained']['score'],
            'best_legal_id': result['best_legal']['id'] if legal else None,
            'best_legal_score': result['best_legal']['score'] if legal else None,
            'stage_seconds': durations})
    save('CANDIDATES.json', {'cases': cases})
    for path in [TRIAL / 'STARTED.json', TRIAL / 'PREPARE_RESULT.json', TRIAL / 'DATASETS.json',
                 OUT / 'CANDIDATES.json', ROOT / 'results/eye_context_audit_v1/audit_candidates.py',
                 ROOT / 'results/context_search_trial_v1/en.ngram.json.gz',
                 ROOT / 'results/context_search_trial_v1/fi.ngram.json.gz']:
        pins[path.relative_to(ROOT).as_posix()] = sha(path)
    assert pins['results/eye_context_exploration_v1/DATASETS.json'] == get(TRIAL / 'PREPARE_RESULT.json')['datasets_sha256']
    save('OUTPUT_PINS.json', pins)
    save('SUMMARY_PRE_AUDIT.json', {'status': 'COMPLETE_PENDING_INDEPENDENT_AUDIT', 'cases': summaries,
        'all_producer_pins_match': True, 'selection_matches_frozen_rule': True,
        'candidate_count': sum(len(c['candidates']) for c in cases),
        'natural_text_exact_recovery_gate': 'FAILED_UNCHANGED', 'eye_solution': False,
        'scope': 'Reused first eight bodies without markers, two conditional within-body shuffles, two book-trained character models. Two shuffles are descriptive controls, not a calibrated significance test. No new raw/ninth input.'})
    print(json.dumps({'status': 'COLLECTED', 'cases': summaries, 'candidate_export_sha256': sha(OUT / 'CANDIDATES.json')}))


if __name__ == '__main__':
    main()
