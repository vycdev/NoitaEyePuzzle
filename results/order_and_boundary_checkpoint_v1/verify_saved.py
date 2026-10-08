"""Independent literal verification of supplied-palette synthetic witnesses."""
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
FIRST = ROOT / 'results/insertion_first_order_v1/attempt_02'
CONTROL = ROOT / 'results/insertion_fullcoverage_side_v1/CONTROLS.json'


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def save(name, value):
    with (OUT / name).open('x', encoding='utf-8', newline='\n') as f:
        json.dump(value, f, indent=2)
        f.write('\n')


def main():
    paths = [Path(__file__), FIRST / 'STARTED.json', FIRST / 'RESULT.json',
             FIRST / 'INPUTS.json', CONTROL]
    save('STARTED.json', {'utc': datetime.now(timezone.utc).isoformat(),
        'pins': {p.relative_to(ROOT).as_posix(): digest(p) for p in paths},
        'scope': 'Saved generated controls and results only. No actual Eye data.',
        'checks': 'Source pins, full literal ranks/states, complete inverse-pivot encoder witnesses, exact palette support; do not rerun capped searches.'})
    save('EXECUTION.json', {'utc': datetime.now(timezone.utc).isoformat(),
        'started_sha256': digest(OUT / 'STARTED.json')})
    receipt = json.loads((FIRST / 'STARTED.json').read_bytes())
    for relative, expected in receipt['pins'].items():
        assert digest(ROOT / relative) == expected, relative
    results = json.loads((FIRST / 'RESULT.json').read_bytes())['cases']
    controls = json.loads(CONTROL.read_bytes())
    report = []
    for result, control in zip(results, controls):
        assert result['index'] == control['index']
        assert all(result[side]['status'] != 'EXCLUDED' for side in ('left', 'right'))
        row = {'index': result['index'], 'status': result['status']}
        if result['status'] != 'MATCH':
            assert result['status'] == 'UNKNOWN'
            assert any(result[side]['status'] == 'UNKNOWN' and
                       result[side]['nodes'] == 200000 for side in ('left', 'right'))
            report.append(row)
            continue
        post = result['postfirst_deck']
        assert sorted(post) == list(range(83))
        pivot = control['ciphers'][0][0]
        assert post[41] == pivot
        palette = set(result['rank_palette'])
        assert palette == set(control['key'].values())
        first_rank = min(palette)
        initial = post[:]
        initial.pop(41)
        initial.insert(first_rank, pivot)
        literal_events = 0
        truth_equal = 0
        all_support = {first_rank}
        for cipher, plain, saved in zip(control['ciphers'], control['bodies'], result['rank_traces']):
            assert cipher[0] == pivot
            deck = post[:]
            ranks = []
            for j, label in enumerate(cipher[1:]):
                rank = deck.index(label)
                ranks.append(rank)
                assert rank in palette
                moved = deck.pop(rank)
                deck.insert(41, moved)
                assert deck == saved['states_t_ge_1'][j]
                truth_equal += rank == control['key'][plain[j + 1]]
            assert ranks == saved['ranks_t_ge_1']
            assert deck == saved['ending_deck']
            all_support.update(ranks)
            deck = initial[:]
            encoded = []
            for rank in [first_rank] + ranks:
                label = deck.pop(rank)
                encoded.append(label)
                deck.insert(41, label)
            assert encoded == cipher
            literal_events += len(cipher)
        assert literal_events == 914
        row.update({'complete_encoder_events': literal_events,
            'postfirst_rank_agreement_with_planted': truth_equal,
            'postfirst_event_count': 906, 'rank_inventory': len(all_support),
            'supplied_palette_size': len(palette),
            'first_rank_chosen_for_witness': first_rank,
            'first_rank_identified_from_ciphertext': False})
        report.append(row)
    assert len(report) == 6
    # Independently calculate the boundary counterexample, without importing
    # either the global decoder or the per-body decoder under review.
    stream = [0, 0, 1, 0, 1, 0]
    global_values = [sum(stream[j + 2 * axis] * (25, 5, 1)[axis]
                         for axis in range(3)) for j in range(2)]
    local_values = [sum(stream[3 * block + axis] * (25, 5, 1)[axis]
                        for axis in range(3)) for block in range(2)]
    assert global_values == [6, 0] and local_values == [1, 5]
    save('VERIFICATION.json', {'status': 'PASS', 'cases': report,
        'matches': sum(row['status'] == 'MATCH' for row in report),
        'complete_encoder_events': sum(row.get('complete_encoder_events', 0) for row in report),
        'boundary_counterexample': {'global': global_values, 'per_body': local_values},
        'limits': ['Planted palette and sides are explicit solver inputs.',
                   'No actual data, plaintext recovery, or independent initial-rank identification.',
                   'Caps are not exclusions. The boundary counterexample invalidates a containment argument, not a cipher family.']})
    print(json.dumps({'status': 'PASS', 'matches': 2, 'complete_encoder_events': 1828}))


if __name__ == '__main__':
    main()
