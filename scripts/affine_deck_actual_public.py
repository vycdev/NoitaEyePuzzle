"""Public checks of prediction ambiguity, witness replay, and gate-before-read."""
from __future__ import annotations

import hashlib
import argparse
import itertools
import json
from pathlib import Path

import affine_deck_actual as actual


def enc(plain, actions, q):
    u, v, stream = 1, 0, []
    for j in plain:
        a, r = actions[j]; v = (v + u * r) % q; u = u * pow(a, -1, q) % q
        stream.append(v)
    return stream


def main():
    q, actions = 7, [(2, 1), (3, 1)]
    key = {'label_coordinates': list(range(q)),
           'actions': [{'a': a, 'r': r, 'b': -a * r % q} for a, r in actions] + [None]}
    plains = list(itertools.product(range(2), repeat=5))
    checked = 0
    for plain in plains:
        stream = enc(plain, actions, q)
        possibilities = [p for p in plains if enc(p, actions, q) == stream]
        expected = [sorted({p[t] for p in possibilities}) for t in range(5)]
        result = actual.analyze([stream], key, q)
        assert result['anonymous_action_sets'] == [expected]
        assert result['status'] == 'FULL_TRACE_FIT'
        assert result['materialized_witness_replay_events'] == 5
        assert result['active_actions'] == 2 and not result['unused_action_parameters_filled']
        assert not result['unique_anonymous_action_trace']  # Last colliding selector is ambiguous.
        checked += 1
    unique_actions = [(2, 1), (3, 2)]
    seq = [0, 1, 1, 0, 1] * 5
    unique_key = {'label_coordinates': list(range(7)),
                  'actions': [{'a': a, 'r': r, 'b': -a * r % 7} for a, r in unique_actions]}
    result = actual.analyze([enc(seq, unique_actions, 7)], unique_key, 7)
    assert result['unique_anonymous_action_trace'] and result['anonymous_action_sets'] == [[[j] for j in seq]]
    assert all(row['membership_passes'] == row['checked'] for row in result['predictions'])
    original_gate, original_wire = actual.gate, actual.WIRE
    calls = []
    class NoScientificRead:
        def read_bytes(self):
            calls.append('read'); raise AssertionError('scientific input touched before gate')
    def denied():
        raise RuntimeError('public denied gate')
    try:
        actual.gate, actual.WIRE = denied, NoScientificRead()
        try:
            actual.prepare(Path('unused-public-path'))
        except RuntimeError as error:
            assert str(error) == 'public denied gate'
        else:
            raise AssertionError('denied gate did not stop release')
        assert not calls
        actual.gate = lambda: {'worktree': str(Path('frozen-public-path').resolve())}
        try:
            actual.prepare(Path('different-public-path'))
        except RuntimeError as error:
            assert str(error) == 'export worktree differs from frozen worker checkout'
        else:
            raise AssertionError('mismatched export worktree was accepted')
        assert not calls
    finally:
        actual.gate, actual.WIRE = original_gate, original_wire
    root = Path(__file__).resolve().parents[1]
    receipt = {'status': 'PASS', 'exhaustive_plaintext_sets_checked': checked,
               'scope': 'All 32 length5 plaintexts for one public colliding-selector q7 bank; no generic key recovery.',
               'unique_selector_events': len(seq), 'gate_before_scientific_read': True,
               'worktree_match_before_scientific_read': True,
               'actual_input_reads': 0, 'fresh_gate_credit': 0,
               'source_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
               'actual_source_sha256': hashlib.sha256(Path(actual.__file__).read_bytes()).hexdigest()}
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, default=root / 'results/affine_track_a_20261017/PUBLIC_PREDICTION_CONTROL.json')
    dest = parser.parse_args().output
    with dest.open('x', encoding='utf-8', newline='\n') as out:
        json.dump(receipt, out, indent=2); out.write('\n')
    print(json.dumps(receipt))


if __name__ == '__main__':
    main()
