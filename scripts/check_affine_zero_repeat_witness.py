#!/usr/bin/env python3
"""Interpret60's forced-zero certificates against observed noninitial actions."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/tier1_all_affine_tablets_20261016'


def main():
    proof_check = json.loads((OUT / 'ROOT_CHECK.json').read_text())
    assert proof_check['status'] == 'PASS' and proof_check['certificates'] == 1944
    sources = {r['id']: r['text'] for r in json.loads((OUT / 'generated/MODELS.json').read_text(encoding='utf-8'))}
    trials = json.loads((OUT / 'TRIALS.json').read_text())
    raw = (ROOT / 'data/derived/messages.json').read_bytes()
    assert hashlib.sha256(raw).hexdigest() == 'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
    wire = json.loads(raw)['messages']['east1']['values'][1:]
    witnesses = {}
    for case in trials:
        sid, letter = case['source'], case['certificate']['letter']
        k = next(i for i, ch in enumerate(sources[sid]) if i > 0 and ch == letter)
        assert wire[k] != wire[k - 1]
        witnesses[sid + ':' + letter] = {'source': sid, 'forced_zero_letter': letter,
                                        'noninitial_event_c': k + 1,
                                        'observed_previous_current': wire[k - 1:k + 1]}
    result = {'status': 'PASS', 'checked_new_cases': len(trials),
              'source_letter_witnesses': list(witnesses.values()),
              'zero_first_action_exception_can_rescue_any_new_case': False,
              'interpretation': 'Every forced-zero letter occurs after event0, where its zero action predicts an adjacent repeat contradicted by the wire. These new-case proofs therefore need neither a blanket nonzero-cut axiom nor cut injectivity. Arbitrary initial card order remains bijective.',
              'new_candidate_trials': 0}
    p = OUT / 'ZERO_REPEAT_CHECK.json'
    assert not p.exists()
    p.write_bytes((json.dumps(result, indent=2) + '\n').encode())
    print(json.dumps({'status': 'PASS', 'cases': len(trials), 'source_letter_witnesses': len(witnesses)}))


if __name__ == '__main__':
    main()
