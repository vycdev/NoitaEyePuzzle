"""Independent literal repeated-rank replay of the saved unknown-depth search."""
import hashlib
import json
from collections import Counter
from pathlib import Path

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
SOURCE = ROOT / 'results/insertion_unknown_depth_eye_v1'


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def save(name, obj):
    with (OUT / name).open('x', encoding='utf-8', newline='\n') as f:
        json.dump(obj, f, indent=2)
        f.write('\n')


def main():
    save('EYE_REPLAY_STARTED.json', {'verifier_sha256': sha(Path(__file__)),
        'representation_sha256': sha(SOURCE / 'REPRESENTATION.json'),
        'result_sha256': sha(SOURCE / 'RESULT.json'),
        'scope': 'Saved authorized first-eight representation only. No fresh actual input, ninth, private fixture, or search rerun.'})
    rep = json.loads((SOURCE / 'REPRESENTATION.json').read_bytes())
    result = json.loads((SOURCE / 'RESULT.json').read_bytes())
    for relative, expected in json.loads((SOURCE / 'STARTED.json').read_bytes())['pins'].items():
        assert sha(ROOT / relative) == expected, relative
    event_row = {}
    for index, row in enumerate(rep['vertices']):
        for name, t, label in row['events']:
            assert (name, t) not in event_row
            event_row[name, t] = (index, label)
    rows = []
    for case in result['cases']:
        m = case['inventory']
        selected_path = SOURCE / f'inventory_{m}.json'
        assert sha(selected_path) == case['selected_source_sha256']
        selected = json.loads(selected_path.read_bytes())
        bits = selected['side_bits']
        k = sum(bits)
        assert k == case['selected_depth']
        labels = rep['side_tag_labels']
        pivot = rep['body_rows'][0][1][0]
        post = [c for c, bit in zip(labels, bits) if bit] + [pivot] + [c for c, bit in zip(labels, bits) if not bit]
        assert sorted(post) == list(range(83)) and post[k] == pivot
        checked = 0
        for name, body in rep['body_rows']:
            deck, seen = post[:], {pivot}
            assert body[0] == pivot
            for t, label in enumerate(body[1:], 1):
                rank = deck.index(label)
                if label in seen:
                    index, expected_label = event_row[name, t]
                    assert label == expected_label and rank == case['ranks_by_vertex'][index]
                    checked += 1
                else:
                    assert (name, t) not in event_row
                seen.add(label)
                deck.pop(rank)
                deck.insert(k, label)
        counts = Counter(case['ranks_by_vertex'])
        assert len(counts) == case['support'] == selected['best_support']
        missed = sum(counts.values()) - sum(sorted(counts.values(), reverse=True)[:m])
        assert missed == case['uncovered_rows'] and missed > 0
        assert checked == result['repeated_event_count'] == len(event_row) == 419
        rows.append({'inventory': m, 'selected_depth': k, 'support': len(counts),
            'uncovered_rows': missed, 'literal_repeat_events': checked,
            'status': 'UNKNOWN_NO_WITNESS_FOUND'})
    save('EYE_REPLAY_VERIFICATION.json', {'status': 'PASS', 'cases': rows,
        'distinct_coefficient_rows': len(rep['vertices']),
        'total_literal_repeat_events': sum(r['literal_repeat_events'] for r in rows),
        'full_candidate': False, 'exclusions': 0,
        'limits': 'Finite heuristic exploration with unknown k. Failed selected fits do not exclude other sides, initial orders, inventories, or mechanisms.'})
    print(json.dumps({'status': 'PASS', 'cases': rows}))


if __name__ == '__main__':
    main()
