"""Fresh, bounded first-eight occurrence-set lower-bound audit."""
from datetime import datetime, timezone
import hashlib
import itertools
import json
from pathlib import Path
import re
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent / 'actual'
INPUT_REL = 'scratch/luna_first_eight_input_v1.json'
BRIEF_REL = 'scratch/luna_breadth_brief_v3.md'
N = 83
CAP = 55
WIDTHS = (3, 4)
EXPECTED_NAMES = ['east1', 'west1', 'east2', 'west2', 'east3', 'west3', 'east4', 'west4']
EXPECTED_LENGTHS = [98, 102, 117, 101, 136, 123, 118, 119]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def exclusive_json(path, value):
    with path.open('x', encoding='utf-8', newline='\n') as f:
        json.dump(value, f, indent=2)
        f.write('\n')


def extract_residuals(bodies):
    sets = [set() for _ in range(N)]
    for body in bodies:
        for position, label in enumerate(body):
            sets[label].add((-position) % N)
    return sets


def bound_with_witness(sets):
    start = time.monotonic()
    best, best_coords = N + 1, None
    count = 0
    full = (1 << N) - 1
    masks = []
    for values in sets:
        bits = sum(1 << value for value in values)
        masks.append([((bits << shift) | (bits >> (N-shift))) & full
                      for shift in range(N)])
    for tail in itertools.permutations(range(1, N), len(sets)-1):
        if count % 1024 == 0 and time.monotonic() - start > CAP:
            return {'status': 'UNKNOWN_TIME_CAP', 'settings': count,
                    'elapsed_seconds': time.monotonic()-start}
        coordinates = (0, *tail)
        union = 0
        for row, coordinate in zip(masks, coordinates):
            union |= row[coordinate]
        value = union.bit_count()
        if value < best:
            best, best_coords = value, coordinates
        count += 1
    return {'status': 'COMPLETE', 'lower_bound': best,
            'witness_coordinates': best_coords, 'settings': count,
            'elapsed_seconds': time.monotonic()-start}


def min_union_masks_for_coords(sets, coordinates):
    return len({(residue + coord) % N
                for values, coord in zip(sets, coordinates)
                for residue in values})


def main():
    assert sys.flags.optimize == 0
    OUT.mkdir(exist_ok=False)
    source_bytes = Path(__file__).read_bytes()
    controls_path = Path(__file__).with_name('peer_controls.py')
    controls_bytes = controls_path.read_bytes()
    controls_result_path = Path(__file__).with_name('controls') / 'result.json'
    controls_result_bytes = controls_result_path.read_bytes()
    controls_result = json.loads(controls_result_bytes)
    assert controls_result['status'] == 'PASS'
    assert controls_result['source_sha256'] == sha(controls_bytes)
    brief = (ROOT / BRIEF_REL).read_text(encoding='utf-8-sig')
    matches = re.findall(r'^SHA256:\s*([a-f0-9]{64})$', brief, re.M)
    assert len(matches) == 1
    expected_sha = matches[0]
    protocol = {
        'utc': datetime.now(timezone.utc).isoformat(),
        'mode': 'actual-derived bounded necessary-bound audit',
        'source': 'results/clocked_rotor_peer_v1/run_actual.py',
        'source_sha256': sha(source_bytes),
        'controls_source': 'results/clocked_rotor_peer_v1/peer_controls.py',
        'controls_source_sha256': sha(controls_bytes),
        'controls_result': 'results/clocked_rotor_peer_v1/controls/result.json',
        'controls_result_sha256': sha(controls_result_bytes),
        'brief': BRIEF_REL,
        'brief_parsed_expected_input_sha256': expected_sha,
        'input': INPUT_REL,
        'input_expected_sha256': expected_sha,
        'model': 'shared bijection x and codebook Q; c_i=x^-1(i+q(p_i)); every body resets phase zero',
        'selection': 'Top four labels by descending distinct residual-set cardinality, then ascending label; evaluate first3 and first4',
        'menu': {'widths': list(WIDTHS), 'distinct_nonzero_relative_shifts': True,
                 'settings_per_bound': [82*81, 82*81*80]},
        'cap_seconds_per_bound': CAP,
        'scope': 'first eight named bodies only, markers omitted; no ninth; fixed common nonzero step absorbed by coordinate rescaling; body-specific offsets excluded',
        'decision': 'Only a complete lower bound > K excludes codebook size <= K; a cap is UNKNOWN; no full-key claim',
    }
    exclusive_json(OUT/'STARTED.json', protocol)
    exclusive_json(OUT/'EXECUTION_STARTED.json', {
        'utc': datetime.now(timezone.utc).isoformat(),
        'source_sha256': protocol['source_sha256'],
        'controls_source_sha256': protocol['controls_source_sha256'],
        'input_sha256_expected': expected_sha,
    })

    # This is the first point at which the authorized first-eight input is read.
    raw = (ROOT / INPUT_REL).read_bytes()
    actual_sha = sha(raw)
    assert actual_sha == expected_sha
    payload = json.loads(raw)
    rows = payload['body_rows']
    assert [row[0] for row in rows] == EXPECTED_NAMES
    bodies = [row[1] for row in rows]
    assert [len(body) for body in bodies] == EXPECTED_LENGTHS
    assert set(itertools.chain.from_iterable(bodies)) == set(range(N))
    residuals = extract_residuals(bodies)
    labels = sorted(range(N), key=lambda a: (-len(residuals[a]), a))[:4]
    answers = []
    for width in WIDTHS:
        chosen = labels[:width]
        ans = bound_with_witness([residuals[a] for a in chosen])
        answers.append({'width': width, 'labels': chosen,
                        'residual_sets': [sorted(residuals[a]) for a in chosen],
                        **ans})
    result = {
        'status': 'COMPLETE' if all(a['status']=='COMPLETE' for a in answers) else 'UNKNOWN',
        'input_sha256': actual_sha,
        'body_names': EXPECTED_NAMES,
        'body_lengths': EXPECTED_LENGTHS,
        'event_count': sum(map(len, bodies)),
        'label_residual_cardinalities': list(map(len, residuals)),
        'selected_top_four_labels': labels,
        'bounds': answers,
        'strongest_complete_lower_bound': max((a['lower_bound'] for a in answers if a['status']=='COMPLETE'), default=None),
        'scope': protocol['scope'],
        'plaintext_or_full_key': False,
    }
    exclusive_json(OUT/'result.json', result)
    exclusive_json(OUT/'COMPLETION.json', {
        'utc': datetime.now(timezone.utc).isoformat(),
        'status': result['status'],
        'source_sha256': protocol['source_sha256'],
        'controls_source_sha256': protocol['controls_source_sha256'],
        'result_sha256': sha((OUT/'result.json').read_bytes()),
    })
    print(json.dumps(result))


if __name__ == '__main__':
    main()
