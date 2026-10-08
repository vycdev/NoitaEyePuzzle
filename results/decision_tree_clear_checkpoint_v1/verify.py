"""Replay compact CLEAR certificates using saved reset positions, without raw input."""
from collections import defaultdict
from datetime import datetime, timezone
import hashlib
import itertools
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
INPUTS = [
    'results/lzw_clear_root_v1/RESULT.json',
    'results/lzw_clear_peer_v1/RESULT_v2.json',
    'results/lzw_clear_peer_v1/CERTIFICATE_AUDIT.json',
]
LENGTHS = dict(zip(['east1', 'west1', 'east2', 'west2', 'east3', 'west3', 'east4', 'west4'],
                   [98, 102, 117, 101, 136, 123, 118, 119]))


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def save(name, value):
    with (OUT / name).open('x', encoding='utf-8', newline='\n') as f:
        json.dump(value, f, indent=2)
        f.write('\n')


def stamp():
    return datetime.now(timezone.utc).isoformat()


def direct_split(codes, clear):
    seen, prev = set(), None
    for c in codes:
        if c == clear:
            seen, prev = set(), None
        else:
            if prev is not None:
                pair = (prev, c)
                if pair in seen:
                    return False
                seen.add(pair)
            prev = c
    return True


def main():
    pins = {p: sha(ROOT / p) for p in INPUTS}
    pins['source'] = sha(Path(__file__))
    save('VERIFY_STARTED.json', {'utc': stamp(), 'pins': pins,
        'method': 'Reconstruct every oriented position solely from saved reset occurrences; independently enumerate pair windows, verify all certificate sets and minimum cardinality, replay all 332 settings. No raw/scratch input.',
        'expected': 'All 83 labels excluded; outcome known. This is arithmetic reproduction, not a blind experiment.'})
    save('VERIFY_EXECUTION.json', {'utc': stamp(), 'pins': pins})
    root = json.loads((ROOT / INPUTS[0]).read_bytes())
    peer = json.loads((ROOT / INPUTS[1]).read_bytes())
    audit = json.loads((ROOT / INPUTS[2]).read_bytes())
    assert len(root['cases']) == 332
    cases = {(r['direction'], r['hidden_initial_codes'], r['clear_label']): r for r in root['cases']}
    assert len(cases) == 332
    verdicts, stats, forward = {}, {}, None
    for direction in ('forward', 'reverse'):
        arrays = {name: [None] * length for name, length in LENGTHS.items()}
        for clear in range(83):
            for name, pos in cases[direction, 0, clear]['reset_occurrences']:
                assert arrays[name][pos] is None
                arrays[name][pos] = clear
        assert all(all(c is not None for c in seq) for seq in arrays.values())
        if direction == 'forward':
            forward = arrays
        else:
            assert all(seq == forward[name][::-1] for name, seq in arrays.items())
        windows = []
        for name, seq in arrays.items():
            previous = {}
            for j in range(len(seq) - 1):
                pair = tuple(seq[j:j + 2])
                if pair in previous:
                    i = previous[pair]
                    windows.append({'body': name, 'pair': list(pair), 'first': i, 'repeat': j,
                                    'lo': i, 'hi': j + 1, 'labels': sorted(set(seq[i:j + 2])),
                                    'direction': direction})
                previous[pair] = j
        observed = peer['directions'][direction]
        assert windows == observed['window_records']
        sets = [set(w['labels']) for w in windows]
        common = set(range(83)).intersection(*sets)
        assert sorted(common) == observed['candidate_intersection'] == []
        certificate = observed['minimum_empty_intersection_certificate']
        remaining, counts = set(range(83)), [83]
        for w in certificate:
            assert w in windows
            remaining.intersection_update(w['labels'])
            counts.append(len(remaining))
        assert not remaining
        smallest = None
        checked = 0
        for k in range(len(windows) + 1):
            empty = []
            for indices in itertools.combinations(range(len(windows)), k):
                checked += 1
                if not set(range(83)).intersection(*(sets[i] for i in indices)):
                    empty.append(indices)
            if empty:
                smallest = k
                break
        assert smallest == len(certificate) == 4
        assert audit['directions'][direction]['brute_force_minimum']['cardinality'] == smallest
        for clear in range(83):
            compatible = all(direct_split(seq, clear) for seq in arrays.values())
            assert compatible == (clear in common)
            for h in (0, 1):
                case = cases[direction, h, clear]
                expected_resets = [[name, p] for name, seq in arrays.items()
                                   for p, label in enumerate(seq) if label == clear]
                assert case['reset_occurrences'] == expected_resets
                assert case['pair_status'] == ('COMPATIBLE' if compatible else 'EXCLUDED')
                assert case['duplicate_pair_witnesses']
                for witness in case['duplicate_pair_witnesses']:
                    seq = arrays[witness['body']]
                    i, j = witness['starts']
                    assert seq[i:i + 2] == seq[j:j + 2] == witness['pair']
                    assert clear not in seq[i:j + 2]
                verdicts[direction, h, clear] = not compatible
        stats[direction] = {'windows': len(windows), 'certificate_minimum': smallest,
                            'subsets_checked_through_minimum': checked, 'intersection_sizes': counts}
    assert all(verdicts.values())
    save('VERIFY_RESULT.json', {'status': 'PASS', 'pins': pins, 'settings_replayed': len(verdicts),
        'reconstructed_events_each_direction': sum(LENGTHS.values()), 'directions': stats,
        'scope': 'Independent arithmetic replay of saved results. First-eight data already reused; no raw input, ninth corpus, or private fixture accessed. All results conditional on the declared single-CLEAR greedy LZW model.'})
    print(json.dumps({'status': 'PASS', 'settings_replayed': len(verdicts), 'directions': stats}))


if __name__ == '__main__':
    main()
