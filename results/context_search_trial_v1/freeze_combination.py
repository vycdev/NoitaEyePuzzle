"""Record the combined two-stage candidate menu before soft results or truth."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]


def main():
    assert not any(OUT.glob('soft_case_*.json'))
    assert not (OUT / 'EVALUATION_STARTED.json').exists()
    record = {
        'utc': datetime.now(timezone.utc).isoformat(),
        'source_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        'reason': 'The completed baseline-context path has no legal finalist for two of four ciphertext-only controls. The independently designed soft-search lane may supply legal starting maps.',
        'adaptive_status': 'This combination is specified after seeing context-only score/legality diagnostics but before soft results and before constructed truth is opened. It is not the original baseline-context experiment.',
        'cases': [f'case_{i:02d}' for i in range(1, 5)],
        'candidate_menu': 'All12baseline restart winners plus all per-restart best-pure-text and best-legal maps saved by the fixed soft annealer. Keep seed provenance; no selection by correctness. Omit only absent legal records.',
        'refinement': 'Unchanged scripts/context_rerank_v1.py, same twochannels, max5acceptedsteepest single-label replacements perseed/channel.',
        'selection': 'Highest context score among legal finalists; retain unconstrained winner separately; ties as frozen scorer.',
        'process_cap_seconds_per_case': 300,
        'acceptance': 'Exact914characters and all83observed key entries, no threshold changes. Every method and everycase reported even when nolegalcandidateexists.',
        'new_eye_input_access': False,
    }
    with (OUT / 'COMBINATION_PLAN.json').open('x', encoding='utf-8', newline='\n') as handle:
        json.dump(record, handle, indent=2)
        handle.write('\n')
    print('COMBINATION_FROZEN_BEFORE_SOFT_RESULTS_AND_TRUTH')


if __name__ == '__main__':
    main()
