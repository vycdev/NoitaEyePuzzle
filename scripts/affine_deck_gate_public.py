"""Known-key public checks of the gate constructor and evaluator, not recovery."""
from __future__ import annotations

import copy
import hashlib
import json
from pathlib import Path
import random

import affine_deck_gate as gate


def main():
    rows = []
    for i, (_, q, k) in enumerate(gate.SPECS):
        training, truth = gate.construct_case(q, k, random.Random(170170 + i))
        streams = truth['streams']
        assert [len(s) for s in streams] == gate.LENGTHS
        assert len({tuple(s[:2]) for s in streams}) == 1
        assert len({tuple(s[:15]) for s in streams}) == 5
        for ids, length in [([0, 1, 2], 24), ([6, 7, 8], 20)]:
            assert len({tuple(streams[j][:length]) for j in ids}) == 1
            assert len({streams[j][length] for j in ids}) == 3
        assert all(a != b for s in streams for a, b in zip(s, s[1:]))
        x = truth['coordinates']
        assert (x[streams[0][1]] - x[streams[0][0]]) % q == 1
        assert len({r for s in truth['training_plaintext'] for r in s}) == truth['supported_actions']
        candidate = {'label_coordinates': x, 'actions': truth['actions'],
                     'anonymous_plaintext': truth['training_plaintext']}
        known = gate.compare_candidate(candidate, truth)
        assert known['exact_complete_key'] and known['exact_training_plaintext']
        assert known['exact_withheld_plaintext'] and known['materialized_full_replay']
        assert known['withheld_transition_correct'] == known['withheld_transition_total']
        assert known['passed'] == known['full_training_support']
        missing = copy.deepcopy(candidate); missing['label_coordinates'][0] = None
        assert not gate.compare_candidate(missing, truth)['passed']
        wrong = copy.deepcopy(candidate)
        wrong['actions'][0]['a'] = wrong['actions'][0]['a'] % (q - 1) + 1
        wrong['actions'][0]['b'] = -wrong['actions'][0]['a'] * wrong['actions'][0]['r'] % q
        assert not gate.compare_candidate(wrong, truth)['passed']
        rows.append({'q': q, 'k': k, 'known_key_judge_pass': known['passed'],
                     'training_support': known['full_training_support'],
                     'reserved_transitions_correct': known['withheld_transition_correct'],
                     'reserved_transitions_total': known['withheld_transition_total'],
                     'materialized_full_replay_events': known['materialized_full_replay_events'],
                     'partial_and_wrong_key_rejected': True})
    root = Path(__file__).resolve().parents[1]
    result = {'status': 'PASS', 'scope': 'Four public known-key constructor/evaluator checks, not blind recovery.',
              'cases': rows, 'fresh_recovery_credit': 0, 'actual_input_reads': 0,
              'source_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              'gate_source_sha256': hashlib.sha256(Path(gate.__file__).read_bytes()).hexdigest()}
    outpath = root / 'results/affine_track_a_20261017/PUBLIC_GATE_CONTROL.json'
    with outpath.open('x', encoding='utf-8', newline='\n') as out:
        json.dump(result, out, indent=2); out.write('\n')
    print(json.dumps(result))


if __name__ == '__main__':
    main()
