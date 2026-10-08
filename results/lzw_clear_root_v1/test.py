"""Finite one-CLEAR greedy-growing-LZW necessary screen, with generated controls."""
import hashlib
import itertools
import json
import random
import re
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def save(name, obj):
    with (OUT / name).open('x', encoding='utf-8', newline='\n') as f:
        json.dump(obj, f, indent=2)
        f.write('\n')


def inspect(bodies, clear, hidden_prefix=0):
    """Absolute-position pair witnesses and exact nested upper-bound matching."""
    earliest = {}
    occurrence = {}
    conflicts = []
    cuts = []
    for name, body in bodies:
        local = hidden_prefix
        segment = 0
        last = None
        pair_seen = {}
        for pos, label in enumerate(body):
            if label == clear:
                cuts.append([name, pos])
                segment += 1
                local = 0
                last = None
                pair_seen = {}
                continue
            if label not in earliest or local < earliest[label]:
                earliest[label] = local
                occurrence[label] = [name, pos, segment]
            if last is not None:
                pair = (last, label)
                if pair in pair_seen:
                    conflicts.append({'body': name, 'segment': segment, 'pair': list(pair),
                                      'starts': [pair_seen[pair], pos-1]})
                else:
                    pair_seen[pair] = pos-1
            last = label
            local += 1
    ordered = sorted(earliest, key=lambda c: (earliest[c], c))
    minimum = max([1] + [j+1-earliest[c] for j, c in enumerate(ordered)])
    witness = [{'label': c, 'earliest_position': earliest[c], 'assigned_index': j,
                'witness_occurrence': occurrence[c]} for j, c in enumerate(ordered)]
    assert all(x['assigned_index'] <= minimum + x['earliest_position'] - 1 for x in witness)
    return {'clear_label': clear, 'hidden_initial_codes': hidden_prefix,
            'pair_status': 'EXCLUDED' if conflicts else 'COMPATIBLE',
            'duplicate_pair_witnesses': conflicts, 'initial_inventory_minimum': minimum,
            'data_label_count': len(ordered), 'reset_occurrences': cuts, 'sorted_capacity_witness': witness}


def encode(text, m):
    # Independent string dictionary implementation; output only data indices.
    table = {chr(65+i): i for i in range(m)}
    if not text:
        return []
    word, output = '', []
    for ch in text:
        if word + ch in table:
            word += ch
        else:
            output.append(table[word])
            table[word + ch] = len(table)
            word = ch
    if word:
        output.append(table[word])
    return output


def decode(codes, m):
    table = [chr(65+i) for i in range(m)]
    previous, result = '', []
    for code in codes:
        if code < len(table):
            word = table[code]
        else:
            assert previous and code == len(table)
            word = previous + previous[0]
        result.append(word)
        if previous:
            table.append(previous + word[0])
        previous = word
    return ''.join(result)


def controls():
    source_sha = sha(Path(__file__).read_bytes())
    save('CONTROLS_STARTED.json', {'utc': datetime.now(timezone.utc).isoformat(), 'source_sha256': source_sha,
         'menu': 'All initial-position bound vectors with1..5 labels and each d=0..4, compared with every injective assignment in0..k-1 for m1..k. All ternary source strings of lengths0..8, with m3; cut at every position and insert one CLEAR between independently encoded chunks, both h0 and h1 where first retained code is omitted. Seed2026100780:16 random4-body plants, m2..5, three64-character chunks, random shared bijective label map; clear0,17,42,82. Fixed duplicate-pair and empty-segment negatives.'})
    save('CONTROLS_EXECUTION.json', {'source_sha256': source_sha})
    bound_cases = 0
    for size in range(1, 6):
        assignments = list(itertools.permutations(range(size)))
        for ds in itertools.product(range(5), repeat=size):
            minimum = max([1] + [j+1-d for j, d in enumerate(sorted(ds))])
            brute = next(m for m in range(1, size+1)
                         if any(all(a <= m+d-1 for a, d in zip(values, ds)) for values in assignments))
            assert minimum == brute
            bound_cases += 1
    string_cases = split_cases = 0
    for length in range(9):
        for chars in itertools.product('ABC', repeat=length):
            text = ''.join(chars)
            code = encode(text, 3)
            assert decode(code, 3) == text
            string_cases += 1
            for cut in range(length+1):
                a, b = encode(text[:cut], 3), encode(text[cut:], 3)
                for h in (0, 1):
                    retained = a[h:] + [999] + b
                    got = inspect([['toy', retained]], 999, h)
                    assert got['pair_status'] == 'COMPATIBLE' and got['initial_inventory_minimum'] <= 3
                    split_cases += 1
    rng = random.Random(2026100780)
    random_cases = 0
    for m in range(2, 6):
        for clear in (0, 17, 42, 82):
            texts = [[''.join(rng.choice('ABCDE'[:m]) for _ in range(64)) for _ in range(3)] for _ in range(4)]
            encoded = [[encode(t, m) for t in body] for body in texts]
            largest = max(max(c) for body in encoded for c in body)
            labels = [i for i in range(83) if i != clear]
            rng.shuffle(labels)
            assert largest < len(labels)
            bodies = []
            for bi, (words, codes) in enumerate(zip(texts, encoded)):
                events = [clear]
                for word, code in zip(words, codes):
                    assert decode(code, m) == word
                    events += [labels[c] for c in code] + [clear, clear]
                bodies.append([str(bi), events])
            got = inspect(bodies, clear)
            assert got['pair_status'] == 'COMPATIBLE' and got['initial_inventory_minimum'] <= m
            random_cases += 1
    assert inspect([['bad', [1,2,1,2]]], 0)['pair_status'] == 'EXCLUDED'
    assert inspect([['reset', [1,2,0,1,2]]], 0)['pair_status'] == 'COMPATIBLE'
    assert inspect([['two', [1,0,2]]], 0)['initial_inventory_minimum'] == 2
    save('CONTROLS_RESULT.json', {'status': 'PASS', 'source_sha256': source_sha,
         'abstract_bound_vectors': bound_cases, 'canonical_string_roundtrips': string_cases,
         'clear_and_hidden_prefix_cases': split_cases, 'random_bijective_plants': random_cases})
    print(json.dumps({'bound_vectors': bound_cases, 'strings': string_cases, 'split_cases': split_cases, 'plants': random_cases}))


def actual():
    # Fresh freeze before any actual-input access; CRLF is handled by splitlines.
    brief = (ROOT / 'scratch/luna_breadth_brief_v3.md').read_bytes()
    expected = [m.group(1) for line in brief.decode('utf-8').splitlines()
                if (m := re.fullmatch(r'SHA256:\s*([a-f0-9]{64})', line))]
    assert len(expected) == 1
    controls_result = json.loads((OUT / 'CONTROLS_RESULT.json').read_text(encoding='utf-8'))
    source_sha = sha(Path(__file__).read_bytes())
    assert controls_result['status'] == 'PASS' and source_sha == controls_result['source_sha256']
    save('STARTED.json', {'utc': datetime.now(timezone.utc).isoformat(), 'source_sha256': source_sha,
         'controls_result_sha256': sha((OUT / 'CONTROLS_RESULT.json').read_bytes()), 'expected_actual_sha256': expected[0],
         'brief_sha256': sha(brief),
         'hypothesis': 'One fixed observed CLEAR label resets an otherwise greedy always-growing LZWdictionary and emits no content. Other labels share one injective data-index map. Initial dictionary common to all bodies/segments. No freeze, eviction, other controls or internal hidden resets. Markers omitted; no retained EOF.',
         'menu': {'clear_labels': list(range(83)), 'uniform_body_directions': ['forward','reverse'],
                  'hidden_initial_data_codes': [0,1], 'hidden_prefix_scope': 'only initial body segment; every observedCLEAR resets to zero'},
         'decision': 'Any directed pair repeated within a reset-free segment rejects that CLEAR label independent of m. Otherwise COMPATIBLE only, with exact initial-inventory minimum for injective availability relaxation. No bound on m is assumed.',
         'scope': 'Only isolated first-eight snapshot, already reused. All eight complete bodies. No ninth, raw corpus or private fixture.'})
    save('EXECUTION.json', {'utc': datetime.now(timezone.utc).isoformat(), 'source_sha256': source_sha})
    raw = (ROOT / 'scratch/luna_first_eight_input_v1.json').read_bytes()
    assert sha(raw) == expected[0]
    body_rows = json.loads(raw)['body_rows']
    assert [n for n, _ in body_rows] == ['east1','west1','east2','west2','east3','west3','east4','west4']
    assert [len(b) for _, b in body_rows] == [98,102,117,101,136,123,118,119]
    assert {c for _, b in body_rows for c in b} == set(range(83))
    cases = []
    for direction in ('forward','reverse'):
        oriented = [[name, list(body if direction == 'forward' else reversed(body))] for name, body in body_rows]
        for h in (0,1):
            for clear in range(83):
                cases.append({'direction': direction, **inspect(oriented, clear, h)})
    summaries = []
    for direction in ('forward','reverse'):
        for h in (0,1):
            selected = [c for c in cases if c['direction']==direction and c['hidden_initial_codes']==h]
            survivors = [c for c in selected if c['pair_status']=='COMPATIBLE']
            summaries.append({'direction': direction, 'hidden_initial_codes': h,
                'counts': dict(Counter(c['pair_status'] for c in selected)),
                'survivors': [{'clear_label': c['clear_label'], 'inventory_minimum': c['initial_inventory_minimum']} for c in survivors]})
    save('RESULT.json', {'status': 'COMPLETE', 'goal': 'ACTIVE_UNSOLVED', 'actual_sha256': expected[0],
         'source_sha256': source_sha, 'cases': cases, 'summary': summaries,
         'limitations': 'Necessary conditions only. The declared code stream is not a claim of Go/GIF bit packing. Unknown dictionaries with large inventories, freezing, multiple controls, or changed framing remain outside any small-inventory exclusion.'})
    print(json.dumps(summaries))


if __name__ == '__main__':
    {'controls': controls, 'actual': actual}[sys.argv[1]]()
