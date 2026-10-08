"""Independently replay the saved synthetic order/palette experiments."""
from collections import Counter
import hashlib
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
ANNEAL = ROOT / 'results/insertion_unknown_palette_order_v1/attempt07'
DFS = ROOT / 'results/insertion_first_order_v1/attempt_03'


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def save(name, obj):
    with (OUT / name).open('x', encoding='utf-8', newline='\n') as f:
        json.dump(obj, f, indent=2)
        f.write('\n')


def main():
    save('PALETTE_AUDIT_STARTED.json', {'verifier_sha256': sha(Path(__file__)),
        'scope': 'Saved synthetic controls only. Recompute literal ranks and objective, verify source/input pins; do not rerun capped searches.'})
    for folder in (ANNEAL, DFS):
        for relative, expected in json.loads((folder / 'STARTED.json').read_bytes())['pins'].items():
            assert sha(ROOT / relative) == expected, relative
    controls = json.loads((ROOT / 'results/insertion_fullcoverage_side_v1/CONTROLS.json').read_bytes())
    results = json.loads((ANNEAL / 'RESULT.json').read_bytes())['cases']
    witnesses = json.loads((ANNEAL / 'POSTSELECTION_WITNESSES.json').read_bytes())['cases']
    verified = []
    for control, result, witness in zip(controls, results, witnesses):
        post = witness['postfirst_deck']
        assert sorted(post) == list(range(83))
        counts = Counter()
        for body in control['ciphers']:
            assert post[41] == body[0]
            deck = post[:]
            for label in body[1:]:
                rank = deck.index(label)
                counts[rank] += 1
                deck.pop(rank)
                deck.insert(41, label)
        assert sum(counts.values()) == 906
        assert [counts[r] for r in range(83)] == witness['replayed_rank_histogram']
        assert len(counts) == result['occupied_rank_bins']
        score = 906 - sum(sorted(counts.values(), reverse=True)[:control['m']]) + .01 * len(counts)
        assert abs(score - result['objective_full906']) < 1e-8
        assert result['support_le_m'] == (len(counts) <= control['m'])
        verified.append({'index': control['index'], 'full_event_count': 906,
            'support': len(counts), 'inventory_cap': control['m'], 'objective': score})
    inputs = json.loads((DFS / 'INPUTS.json').read_bytes())
    outputs = json.loads((DFS / 'RESULT.json').read_bytes())['cases']
    dfs_rows = []
    for inp, result in zip(inputs, outputs):
        left = sorted(c for c, bit in zip(inp['sidebit_labels'], inp['selected_sidebits']) if bit)
        right = sorted(c for c, bit in zip(inp['sidebit_labels'], inp['selected_sidebits']) if not bit)
        pivot = inp['cipher_bodies'][0][0]
        post = left + [pivot] + right
        assert post[inp['k']] == pivot
        repeated = set()
        for body in inp['cipher_bodies']:
            deck, seen = post[:], {pivot}
            for label in body[1:]:
                rank = deck.index(label)
                if label in seen:
                    repeated.add(rank)
                seen.add(label)
                deck.pop(rank)
                deck.insert(inp['k'], label)
        if result['endpoints_forced']:
            assert len({c for b in inp['cipher_bodies'] for c in b}) == inp['n']
            repeated.update((0, inp['n'] - 1))
        assert sorted(repeated) == result['repeated_rank_set']
        if result['status'] == 'INVALID_SELECTED_SIDE_FOR_INVENTORY':
            assert len(repeated) > inp['inventory_m']
        else:
            assert result['status'] == 'UNKNOWN' and result['nodes'] == 200000
        dfs_rows.append({'index': inp['index'], 'status': result['status'],
            'mandatory_rank_support_including_forced_endpoints': len(repeated)})
    save('PALETTE_VERIFICATION.json', {'status': 'PASS', 'source_pins': 'PASS',
        'anneal': verified, 'dfs': dfs_rows, 'total_literal_anneal_events': 5436,
        'limits': 'No small-inventory recovery. A replay using a large anonymous alphabet is not a decoding result. Caps and invalid selected sides do not exclude the general model.'})
    print(json.dumps({'status': 'PASS', 'anneal_cases': 6, 'dfs_cases': 6, 'literal_anneal_events': 5436}))


if __name__ == '__main__':
    main()
